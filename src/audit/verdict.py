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


# ---------------------------------------------------------------- Amendment 3
DATASET_MIN_K = 3
DATASET_INCL_S = "0.8"
DATASET_EXCL_S = "0.2"


def dataset_verdict(node_verdicts, min_k=DATASET_MIN_K, incl_s=DATASET_INCL_S,
                    excl_s=DATASET_EXCL_S):
    """Dataset-level verdict (PROTOCOL Amendment 3) from section 7 per-node verdicts.

    node_verdicts: iterable of per-node verdicts of non-leaf nodes ("inclusive",
    "exclusive", "inconclusive"). Comparisons use exact fractions, so s = 0.8 and
    s = 0.2 are on the decisive side.
    """
    from fractions import Fraction
    vs = list(node_verdicts)
    bad = [v for v in vs if v not in ("inclusive", "exclusive", "inconclusive")]
    if bad:
        raise ValueError(f"unexpected node verdicts {sorted(set(bad))}")
    n_inc = sum(v == "inclusive" for v in vs)
    n_exc = sum(v == "exclusive" for v in vs)
    k = n_inc + n_exc
    s = Fraction(n_inc, k) if k else None
    if k >= min_k and s >= Fraction(incl_s):
        verdict = "inclusive"
    elif k >= min_k and s <= Fraction(excl_s):
        verdict = "exclusive"
    else:
        verdict = "inconclusive"
    return {"k": k, "n_inclusive": n_inc, "n_exclusive": n_exc,
            "s": None if s is None else float(s), "verdict": verdict}
