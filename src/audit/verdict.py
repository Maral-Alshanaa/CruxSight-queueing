"""Per-node verdict (PROTOCOL section 7) and the STOP RULE checks of sections 4.1 and 7."""
from . import EXCLUSIVE, INCLUSIVE, LEAF
from .p0tests import b_testable, test_a, test_b, test_c
from .stats import B_DEFAULT, G_DEFAULT, SEED_DEFAULT


def node_verdict(a, b, c):
    """a, b, c: decisions of tests (a), (b), (c). Inconclusive/untestable count as neither."""
    ds = (a, b, c)
    inc = sum(d == INCLUSIVE for d in ds)
    exc = sum(d == EXCLUSIVE for d in ds)
    if inc >= 2 and exc == 0:
        return "inclusive"
    if exc >= 2 and inc == 0:
        return "exclusive"
    return "inconclusive"


def run_audit(files, graph, use_rate, G=G_DEFAULT, B=B_DEFAULT, seed=SEED_DEFAULT, vm_of=None):
    ra = test_a(files, graph, G, B, seed)
    rb = test_b(files, graph, G, B, seed, vm_of)
    rc = test_c(files, graph, use_rate, G, B, seed)
    nodes = {}
    for n in graph.nodes:
        if n not in graph.non_leaf:
            nodes[n] = {"verdict": LEAF}
            continue
        a, b, c = (ra["nodes"][n]["decision"], rb["nodes"][n]["decision"],
                   rc["nodes"][n]["decision"])
        nodes[n] = {"a": a, "b": b, "c": c, "verdict": node_verdict(a, b, c)}
    nl = graph.non_leaf
    b_test = [n for n in nl if b_testable(nodes[n]["b"])]
    inconc = [n for n in nl if nodes[n]["verdict"] == "inconclusive"]
    checks = {
        "n_non_leaf": len(nl),
        "b_testable_fraction": len(b_test) / len(nl),
        "b_stop_rule": len(b_test) / len(nl) < 0.5,
        "inconclusive_fraction": len(inconc) / len(nl),
        "verdict_stop_rule": len(inconc) / len(nl) > 0.5,
    }
    return {"nodes": nodes, "stop_rule_checks": checks, "test_a": ra, "test_b": rb, "test_c": rc}
