"""P0 Step 5: map each rpc_map row onto a per-request-type call tree built from code edges.

usage: python experiments/p0_step5_graphs.py <dir with {compose,home,user}_ms_rpc_map.csv>

Writes docs/p0_graphs.json. Code edges come from docs/p0_dsb_edges.json (Amendment 2).
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from audit import provenance  # noqa: E402

STORES = ("-redis", "-mongodb", "-memcached")
DIR_ALIAS = {"PostStorageSerivce": "post-storage-service"}   # directory name typo in DSB src
ASSUMPTIONS = {
    "A0": "Rows 0..m whose node is the root node and which form a non-branching chain are "
          "merged into latency_0; later rows map to latency_1.. in file order (dataset "
          "description, Kaggle page of gagansomashekar/microservices-bottleneck-detection-"
          "dataset, as read 2026-12-07).",
    "A1": "Breadth-first row order: rows are listed level by level, and children appear "
          "grouped in the order of their parents (not documented; inferred).",
    "A2": "A parent instance has at most one child row with the same (operation, node) "
          "(not documented; inferred).",
}


def kebab(name):
    if name in DIR_ALIAS:
        return DIR_ALIAS[name]
    if name.endswith("Client"):
        name = name[:-len("Client")]
    return re.sub(r"(?<!^)(?=[A-Z])", "-", name).lower()


def parse_rpc_map(path):
    rows = []
    for i, line in enumerate(path.read_text(encoding="ascii").split("\n")):
        if not line.strip():
            continue
        span, rest = line.split(",", 1)
        m = re.match(r"\s*([a-z0-9-]+)\s*(\((.*)\))?\s*$", rest)
        if not m:
            raise ValueError(f"{path.name} row {i}: cannot parse {line!r}")
        node, note = m.group(1), m.group(3)
        svc, op = span.strip().split("_", 1)
        rows.append({"row": i, "span": span.strip(), "span_service": svc, "operation": op,
                     "node": node, "note": note})
    return rows


def code_index(edges_doc):
    ref = edges_doc["reference"]
    rpc = {}       # (callee service, method) -> set of caller services, with sites
    for e in ref["edges"]:
        if e["callee"].endswith("ServiceClient"):
            key = (kebab(e["callee"]), e["method"])
            rpc.setdefault(key, {})[kebab(e["caller"])] = "socialNetwork/src/" + e["site"]
    hosts = {}     # (caller service, host key) -> site
    for h in ref["datastore_queue_host_keys"]:
        hosts[(kebab(h["service_dir"]), h["host_key"])] = "socialNetwork/src/" + h["site"]
    entry = {}     # (callee service, method) -> nginx site
    for e in edges_doc["nginx_entry_edges"]:
        entry[(e["service"], e["method"])] = e["site"]
    pub = [e for e in ref["edges"] if e["callee"] == "RabbitmqClient"]
    return rpc, hosts, entry, pub


def caller_candidates(r, rpc, hosts, entry, pub):
    """(caller service, evidence) pairs for one row, from code only."""
    node, op, svc = r["node"], r["operation"], r["span_service"]
    if node.endswith(STORES):
        if (svc, node) in hosts:
            return [(svc, {"kind": "datastore host key", "site": hosts[(svc, node)]})]
        return []
    if svc != node:
        return []
    out = [(c, {"kind": "thrift call", "method": op, "site": s})
           for c, s in rpc.get((node, op), {}).items()]
    if (node, op) in entry:
        out.append(("nginx-thrift", {"kind": "nginx entry", "method": op,
                                     "site": entry[(node, op)]}))
    if not out and node == "user-service" and op == "UploadUserWithUserId":
        e = entry.get(("user-service", "UploadCreatorWithUserId"))
        if e:
            out.append(("nginx-thrift", {"kind": "nginx entry, METHOD NAME MISMATCH",
                                         "method": "UploadCreatorWithUserId", "site": e}))
    if not out and node == "write-home-timeline-service":
        for p in pub:
            if (kebab(p["caller"]), "write-home-timeline-rabbitmq") in hosts and \
                    ("write-home-timeline-service", "write-home-timeline-rabbitmq") in hosts:
                out.append((kebab(p["caller"]), {
                    "kind": "RabbitMQ publish/consume (asynchronous)",
                    "publish_site": "socialNetwork/src/" + p["site"],
                    "queue_host_key": "write-home-timeline-rabbitmq"}))
                break
    return out


def map_request_type(rows, idx):
    root = rows[0]["node"]
    m = 0
    while m + 1 < len(rows) and rows[m + 1]["node"] == root:
        m += 1
    merged = list(range(0, m + 1))
    pos = {r["row"]: (0 if r["row"] <= m else r["row"] - m) for r in rows}
    depth = {0: 0}
    parent = {}
    last_parent_at = {}        # child depth -> last parent latency index used
    child_keys = {0: set()}
    mapped, unmapped = [], []
    for r in rows[m + 1:]:
        li = pos[r["row"]]
        cands = caller_candidates(r, *idx)
        options = []
        for csvc, ev in cands:
            for prow in rows[:rows.index(r)]:
                pli = pos[prow["row"]]
                if prow["node"] != csvc or pli not in depth:
                    continue
                if prow["row"] <= m and pli != 0:
                    continue
                options.append((pli, ev))
        options = sorted({o[0]: o for o in options}.values())
        a1 = [o for o in options if o[0] >= last_parent_at.get(depth[o[0]] + 1, -1)]
        key = (r["operation"], r["node"])
        a12 = [o for o in a1 if key not in child_keys.get(o[0], set())]
        if not a12:
            unmapped.append({"row": r["row"], "latency_index": li, "span": r["span"],
                             "node": r["node"],
                             "reason": "no caller row consistent with code edges and A1/A2"
                                       if options else "no code edge for this span"})
            continue
        pli, ev = a12[0]
        used = ["A1"] if len(options) > 1 else []
        if len(a1) > 1:
            used.append("A2")
        parent[li] = pli
        depth[li] = depth[pli] + 1
        last_parent_at[depth[li]] = pli
        child_keys.setdefault(pli, set()).add(key)
        child_keys.setdefault(li, set())
        mapped.append({"row": r["row"], "latency_index": li, "span": r["span"],
                       "node": r["node"], "note": r["note"], "parent_latency_index": pli,
                       "depth": depth[li], "evidence": ev,
                       "candidate_parents": [o[0] for o in options],
                       "assumptions_used": used})
    order_ok = all(depth[mapped[i]["latency_index"]] <= depth[mapped[i + 1]["latency_index"]]
                   for i in range(len(mapped) - 1))
    nodes = [{"latency_index": 0, "node": root, "rows": merged, "spans":
              [rows[i]["span"] for i in merged]}]
    nodes += [{"latency_index": x["latency_index"], "node": x["node"], "rows": [x["row"]],
               "spans": [x["span"]]} for x in mapped]
    return {
        "n_rows": len(rows), "merged_root_rows": merged, "n_nodes": len(nodes),
        "nodes": nodes,
        "edges": [{"parent": x["parent_latency_index"], "child": x["latency_index"]}
                  for x in mapped],
        "row_mapping": mapped, "unmapped_rows": unmapped,
        "depth_non_decreasing_in_row_order": order_ok,
        "notes_in_rows": [{"row": r["row"], "note": r["note"]} for r in rows if r["note"]],
    }


def main(rpc_dir):
    rpc_dir = Path(rpc_dir)
    edges_path = ROOT / "docs" / "p0_dsb_edges.json"
    idx = code_index(json.loads(edges_path.read_text(encoding="ascii")))
    out_types, fp = {}, {"docs/p0_dsb_edges.json": provenance.sha256_file(edges_path)}
    for rt in ("compose", "home", "user"):
        p = rpc_dir / f"{rt}_ms_rpc_map.csv"
        fp[p.name] = provenance.sha256_file(p)
        out_types[rt] = map_request_type(parse_rpc_map(p), idx)
    doc = {
        "provenance": provenance.provenance(
            {"script": "experiments/p0_step5_graphs.py", "assumptions": ASSUMPTIONS},
            None, {"sha256": fp, "rpc_map_source": "Kaggle gagansomashekar/microservices-"
                   "bottleneck-detection-dataset, meta-data/meta-data/<type>_ms_rpc_map.csv, "
                   "downloaded 2026-12-08 to a scratch folder outside the repository"},
            {"protocol_tag": "p0-protocol-v1-amend3",
             "script_sha256": provenance.sha256_file(Path(__file__)),
             "git_dirty_note": "dirty because this script and its output were not yet "
                               "committed; both are committed together"}),
        "assumptions": ASSUMPTIONS,
        "edge_direction": "parent -> child = caller -> callee, from code call sites "
                          "(docs/p0_dsb_edges.json); provenance 'source-code-derived; version "
                          "identity with the dataset unconfirmed'",
        "request_types": out_types,
        "compose_node_count": {"reached": out_types["compose"]["n_nodes"], "paper": 28,
                               "explanation": "not found"},
        "column_check": "latency column indices recorded in docs/p0_schema_inspection.json: "
                        "compose 0-29, home 0-6, user 0-8 (one file each)",
    }
    out = ROOT / "docs" / "p0_graphs.json"
    with open(out, "w", encoding="ascii", newline="\n") as fh:
        json.dump(doc, fh, indent=1)
        fh.write("\n")
    for rt, v in out_types.items():
        print(rt, "rows", v["n_rows"], "nodes", v["n_nodes"], "unmapped", len(v["unmapped_rows"]),
              "bfs_order_ok", v["depth_non_decreasing_in_row_order"])


if __name__ == "__main__":
    main(sys.argv[1])
