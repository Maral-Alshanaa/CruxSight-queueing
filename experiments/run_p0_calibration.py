"""P0 synthetic calibration runner (PROTOCOL section 8).

usage: python experiments/run_p0_calibration.py smoke     (4 runs, assertions and times only)
       python experiments/run_p0_calibration.py full      (200 runs + exploratory sensitivities)
"""
import json
import os
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import numpy as np  # noqa: E402

from audit import EXCLUSIVE, INCLUSIVE, INCONCLUSIVE, INSUFFICIENT, UNTESTABLE  # noqa: E402
from audit import provenance, synth  # noqa: E402
from audit.p0tests import b_testable  # noqa: E402
from audit.verdict import run_audit  # noqa: E402

CONFIG = ROOT / "experiments" / "p0_calibration_config.json"
CONFIG_COMMIT = "616392f4220c22e3b7a162c7b0a5cea86b5f4122"
OUT_DIR = ROOT / "results" / "p0_calibration"
DECISIONS = {INCLUSIVE, EXCLUSIVE, INCONCLUSIVE, INSUFFICIENT, UNTESTABLE}


def run_one(job):
    cfg, spec, label = job
    t0 = time.perf_counter()
    files, graph, meta = synth.generate_run(spec, cfg)
    t1 = time.perf_counter()
    a = cfg["audit"]
    r = run_audit(files, graph, use_rate=spec.rate_present, G=a["G_s"], B=a["bootstrap_B"],
                  seed=a["bootstrap_seed"])
    t2 = time.perf_counter()
    nodes = []
    for n in graph.non_leaf:
        rec = r["nodes"][n]
        for k in ("a", "b", "c"):
            assert rec[k] in DECISIONS, (label, n, k, rec[k])
        nm = meta["node_meta"][n]
        nodes.append({"node": n, "a": rec["a"], "b": rec["b"], "c": rec["c"],
                      "verdict": rec["verdict"], "correct": rec["verdict"] == spec.truth,
                      **nm})
    m = {k: v for k, v in meta.items() if k != "node_meta"}
    return {"set": label, "run_index": spec.run_index, "truth": spec.truth, "lambda": spec.lam,
            "cv": spec.cv, "rep": spec.rep, "cell_index": spec.cell_index,
            "rate_present": spec.rate_present, "seed": list(spec.seed), **m,
            "stop_rule_checks": r["stop_rule_checks"], "nodes": nodes,
            "generate_s": round(t1 - t0, 3), "audit_s": round(t2 - t1, 3)}


def _rate(xs):
    return {"n": len(xs), "rate": (sum(xs) / len(xs)) if xs else None}


def summarize(runs, cfg):
    bd = cfg["breakdowns_exploratory"]
    cc_bins = [float(x) for x in bd["children_contribution_ratio_bins"]]
    pc_bins = [float(x) for x in bd["parent_children_time_ratio_bins"]]

    def bin_label(v, edges):
        i = int(np.searchsorted(edges, v, side="right")) - 1
        return f"[{edges[i]}, {edges[i + 1]})"

    rows = []
    for r in runs:
        for nd in r["nodes"]:
            rows.append({**nd, "truth": r["truth"], "lambda": r["lambda"], "cv": r["cv"],
                         "rate_present": r["rate_present"],
                         "children_contribution_bin": bin_label(
                             nd["children_contribution_ratio"], cc_bins),
                         "parent_children_ratio_bin": bin_label(
                             nd["parent_children_time_ratio"], pc_bins)})
    out = {"correct_verdict_rate": {}, "per_test_correct_rate": {}, "decision_counts": {},
           "b_testability_rate": {}, "breakdowns_exploratory": {}}
    for truth, want in (("inclusive", INCLUSIVE), ("exclusive", EXCLUSIVE)):
        rs = [x for x in rows if x["truth"] == truth]
        out["correct_verdict_rate"][truth] = _rate([x["correct"] for x in rs])
        out["per_test_correct_rate"][truth] = {
            k: _rate([x[k] == want for x in rs]) for k in ("a", "b", "c")}
        out["decision_counts"][truth] = {
            k: {d: sum(x[k] == d for x in rs) for d in sorted(DECISIONS)} for k in ("a", "b", "c")}
        out["decision_counts"][truth]["verdict"] = {
            v: sum(x["verdict"] == v for x in rs) for v in ("inclusive", "exclusive", "inconclusive")}
        out["b_testability_rate"][truth] = _rate([b_testable(x["b"]) for x in rs])
    out["b_testability_rate"]["all"] = _rate([b_testable(x["b"]) for x in rows])
    out["c_labels_known_exclusive_inclusive_rate"] = _rate(
        [x["c"] == INCLUSIVE for x in rows if x["truth"] == "exclusive"])
    for key in ("lambda", "cv", "rate_present", "mode", "children_contribution_bin",
                "parent_children_ratio_bin"):
        g = {}
        for x in rows:
            g.setdefault(str(x[key]), {}).setdefault(x["truth"], []).append(x["correct"])
        out["breakdowns_exploratory"][key] = {
            k: {t: _rate(v) for t, v in sorted(d.items())} for k, d in sorted(g.items())}
    out["stop_rule_triggered_fraction_of_runs"] = {
        "b_testable_below_50pct": _rate([r["stop_rule_checks"]["b_stop_rule"] for r in runs]),
        "inconclusive_above_50pct": _rate([r["stop_rule_checks"]["verdict_stop_rule"]
                                           for r in runs])}
    out["n_runs"] = len(runs)
    out["n_node_runs"] = len(rows)
    return out


def check_config_frozen():
    diff = subprocess.run(["git", "-C", str(ROOT), "diff", "--quiet", CONFIG_COMMIT, "--",
                           str(CONFIG.relative_to(ROOT))])
    if diff.returncode != 0:
        raise SystemExit("config differs from the frozen config commit")


def main(mode):
    check_config_frozen()
    cfg = synth.load_config(CONFIG)
    jobs = []
    if mode == "smoke":
        jobs = [(cfg, s, "main") for s in synth.main_specs(cfg)[:4]]
    elif mode == "full":
        jobs = [(cfg, s, "main") for s in synth.main_specs(cfg)]
        for i, sens in enumerate(cfg["sensitivities_exploratory"]["list"]):
            scfg = synth.with_override(cfg, sens)
            jobs += [(scfg, s, sens["name"]) for s in synth.sensitivity_specs(cfg, i)]
    else:
        raise SystemExit(__doc__)
    t0 = time.perf_counter()
    workers = max(1, (os.cpu_count() or 2) - 1)
    with ProcessPoolExecutor(max_workers=workers) as ex:
        runs = list(ex.map(run_one, jobs, chunksize=1))
    wall = time.perf_counter() - t0
    if mode == "smoke":
        ok = (len(runs) == 4 and all(r["nodes"] for r in runs)
              and all(0 <= r["floored_fraction"] < 1 for r in runs))
        print("assertions (decision sets, generator constraints, hard checks): PASS" if ok
              else "assertions: FAIL")
        for r in runs:
            print(f"run {r['run_index']}: files={r['n_files']} nodes={r['n_nodes']} "
                  f"generate_s={r['generate_s']} audit_s={r['audit_s']}")
        print(f"wall_s={wall:.1f} workers={workers}")
        return
    main_runs = [r for r in runs if r["set"] == "main"]
    summ = summarize(main_runs, cfg)
    inc = summ["correct_verdict_rate"]["inclusive"]["rate"]
    exc = summ["correct_verdict_rate"]["exclusive"]["rate"]
    sens = {}
    for s in cfg["sensitivities_exploratory"]["list"]:
        rs = [r for r in runs if r["set"] == s["name"]]
        sens[s["name"]] = {"label": "exploratory", "override": s, **summarize(rs, cfg)}
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    result = {
        "provenance": provenance.provenance(
            cfg, "numpy default_rng([0, run_index]); sensitivities default_rng([1, i, run_index]);"
                 " bootstrap seed 0",
            {"type": "synthetic", "config_path": "experiments/p0_calibration_config.json",
             "config_sha256": provenance.sha256_file(CONFIG)},
            {"config_commit": CONFIG_COMMIT,
             "src_audit_sha256": provenance.sha256_tree(ROOT / "src" / "audit"),
             "wall_s": round(wall, 1), "workers": workers}),
        "pass_criterion": cfg["pass_criterion"],
        "passed": bool(inc >= 0.95 and exc >= 0.95),
        "main": summ,
        "sensitivities_exploratory": sens,
    }
    with open(OUT_DIR / "calibration.json", "w", encoding="ascii", newline="\n") as fh:
        json.dump(result, fh, indent=1)
        fh.write("\n")
    with open(OUT_DIR / "runs.json", "w", encoding="ascii", newline="\n") as fh:
        json.dump({"provenance": result["provenance"], "runs": runs}, fh, indent=None)
        fh.write("\n")
    print(f"written {OUT_DIR / 'calibration.json'} wall_s={wall:.1f}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "")
