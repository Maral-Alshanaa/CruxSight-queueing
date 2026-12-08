"""Hand-computed checks of src/audit against docs/PROTOCOL.md sections 1.2-7."""
import math

import numpy as np
import pytest

from audit import EXCLUSIVE, INCLUSIVE, INCONCLUSIVE, INSUFFICIENT, LEAF, UNTESTABLE
from audit import p0tests as pt
from audit.data import FileData, Graph
from audit.stats import boot_mean, index_matrix, normal_mask
from audit.verdict import node_verdict, run_audit


def mk(name, nodes, L, labels=None, t=None, rate=None):
    L = np.asarray(L, dtype=float)
    T = L.shape[0]
    if labels is None:
        labels = np.zeros_like(L, dtype=bool)
    if t is None:
        t = np.arange(T) * 5.0
    return FileData(name, tuple(nodes), np.asarray(t, float), L, np.asarray(labels, bool),
                    None if rate is None else np.asarray(rate, float))


# ------------------------------------------------------------------ validation
def test_misaligned_columns_raise():
    with pytest.raises(ValueError):
        mk("f", ["p", "c"], np.ones((3, 3)))
    with pytest.raises(ValueError):
        FileData("f", ("p", "c"), np.arange(3.0), np.ones((3, 2)), np.zeros((3, 3), bool))


def test_graph_order_mismatch_and_cycle_raise():
    g = Graph(["p", "c"], [("p", "c")])
    f = mk("f", ["c", "p"], np.ones((3, 2)))
    with pytest.raises(ValueError):
        g.check_aligned([f])
    with pytest.raises(ValueError):
        Graph(["a", "b"], [("a", "b"), ("b", "a")])


def test_negative_or_nan_latency_raise():
    with pytest.raises(ValueError):
        mk("f", ["p"], [[-1.0], [1.0]])
    with pytest.raises(ValueError):
        mk("f", ["p"], [[np.nan], [1.0]])


# ------------------------------------------------------------------ guard and bootstrap
def test_post_fault_guard():
    t = np.arange(20) * 5.0
    lab = np.zeros((20, 1), bool)
    lab[2, 0] = True                      # t = 10 s labelled
    m = normal_mask(t, lab, G=10.0)
    assert not m[2]                       # labelled window
    assert not m[3] and not m[4]          # t = 15, 20 within 10 s after
    assert m[5] and m[1] and m[0]         # t = 25 and windows before the label
    assert normal_mask(t, lab, G=0.0).sum() == 19


def test_bootstrap_deterministic_and_percentile():
    a = index_matrix(7)
    b = index_matrix(7)
    assert a.shape == (2000, 7) and np.array_equal(a, b)
    stat, (lo, hi) = boot_mean([0.4, 0.4, 0.4])
    assert stat == pytest.approx(0.4) and lo == pytest.approx(0.4) and hi == pytest.approx(0.4)


# ------------------------------------------------------------------ test (a)
def test_a_hand_example():
    g = Graph(["p", "c"], [("p", "c")])
    f1 = mk("f1", ["p", "c"], [[2, 1], [2, 1], [2, 1], [0, 1]])   # 3/4 windows L_p >= L_c
    f2 = mk("f2", ["p", "c"], [[2, 1]] * 4)                       # 4/4
    r = pt.test_a([f1, f2], g)
    assert r["nodes"]["c"]["decision"] == LEAF
    assert r["nodes"]["p"]["statistic"] == pytest.approx(0.875)
    lo, hi = r["nodes"]["p"]["ci"]
    assert lo == pytest.approx(0.75) and hi == pytest.approx(1.0)
    assert r["nodes"]["p"]["decision"] == INCONCLUSIVE


def test_a_decisions():
    g = Graph(["p", "c1", "c2"], [("p", "c1"), ("p", "c2")])
    inc = [mk(f"f{i}", ["p", "c1", "c2"], [[3, 1, 1]] * 4) for i in range(3)]
    assert pt.test_a(inc, g)["nodes"]["p"]["decision"] == INCLUSIVE
    # p >= c1 always, p >= c2 never: D = 0.5 in every file
    exc = [mk(f"f{i}", ["p", "c1", "c2"], [[2, 1, 3]] * 4) for i in range(3)]
    r = pt.test_a(exc, g)["nodes"]["p"]
    assert r["statistic"] == pytest.approx(0.5) and r["decision"] == EXCLUSIVE


# ------------------------------------------------------------------ test (b)
S2 = math.sqrt(2.0)


def b_file(name, zp, nodes=("p", "x", "q"), q_normal=(1.0, 3.0)):
    """Two normal windows with values (1, 3) -> mean 2, SD sqrt(2); then one event
    window where x is the only labelled node and z_p = zp, z_q = 0."""
    ix = {n: i for i, n in enumerate(nodes)}
    L = np.zeros((3, len(nodes)))
    for n in nodes:
        L[0, ix[n]], L[1, ix[n]] = 1.0, 3.0
    if "q" in ix:
        L[0, ix["q"]], L[1, ix["q"]] = q_normal
        L[2, ix["q"]] = 2.0
    L[2, ix["p"]] = 2.0 + zp * S2
    L[2, ix["x"]] = 10.0
    lab = np.zeros_like(L, dtype=bool)
    lab[2, ix["x"]] = True
    return mk(name, nodes, L, lab)


G3 = Graph(["p", "x", "q"], [("p", "x")])


def test_b_inclusive_exclusive():
    r = pt.test_b([b_file(f"f{i}", 2.0) for i in range(5)], G3)
    p = r["nodes"]["p"]
    assert p["usable_units"] == 5 and p["distinct_files"] == 5
    assert p["statistic"] == pytest.approx(2.0)
    assert p["ci"] == pytest.approx([2.0, 2.0])
    assert p["decision"] == INCLUSIVE
    assert r["nodes"]["x"]["decision"] == LEAF and r["vm_placement"] == "unknown"
    r0 = pt.test_b([b_file(f"f{i}", 0.0) for i in range(5)], G3)
    assert r0["nodes"]["p"]["decision"] == EXCLUSIVE


def test_b_mean_of_units():
    files = [b_file(f"f{i}", zp) for i, zp in enumerate([1.0, 3.0, 2.0, 2.0, 2.0])]
    p = pt.test_b(files, G3)["nodes"]["p"]
    assert p["statistic"] == pytest.approx(2.0)


def test_b_low_n_guard():
    r = pt.test_b([b_file(f"f{i}", 2.0) for i in range(4)], G3)
    assert r["nodes"]["p"]["decision"] == INSUFFICIENT
    assert r["event_counts"]["p"] == {"usable_units": 4, "distinct_files": 4}


def test_b_empty_non_ancestor_set_not_usable():
    g = Graph(["p", "x"], [("p", "x")])
    files = [b_file(f"f{i}", 2.0, nodes=("p", "x")) for i in range(5)]
    r = pt.test_b(files, g)["nodes"]["p"]
    assert r["usable_units"] == 0 and r["decision"] == INSUFFICIENT
    assert r["not_usable"][0][2] == "empty non-ancestor set"


def test_b_zero_sd_excluded():
    files = [b_file(f"f{i}", 2.0, q_normal=(2.0, 2.0)) for i in range(5)]
    r = pt.test_b(files, G3)
    assert r["n_excluded_file_node_pairs"] == 5
    assert ["f0", "q"] in r["excluded_file_node_pairs"]
    assert r["nodes"]["p"]["usable_units"] == 0


def test_b_untestable_and_nan_raise():
    g = Graph(["p", "x", "q", "r"], [("p", "x"), ("q", "r")])
    files = []
    for i in range(5):
        f = b_file(f"f{i}", 2.0)
        L = np.hstack([f.L, f.L[:, [1]] * 0 + np.array([[1.0], [3.0], [2.0]])])
        files.append(mk(f.name, ["p", "x", "q", "r"], L,
                        np.hstack([f.labels, np.zeros((3, 1), bool)])))
    r = pt.test_b(files, g)
    assert r["nodes"]["q"]["decision"] == UNTESTABLE
    with pytest.raises(FloatingPointError):
        pt.unit_d([1.0, np.nan], [0.0])
    with pytest.raises(FloatingPointError):
        pt.unit_d([1.0], [np.inf])
    with pytest.raises(ValueError):
        pt.unit_d([1.0], [])


# ------------------------------------------------------------------ test (c)
X1 = [1.0, -1.0, 1.0, -1.0]
X2 = [1.0, 1.0, -1.0, -1.0]
Y0 = [1.0, -1.0, -1.0, 1.0]       # orthogonal to X1 and X2


def c_files(y, rate=None, n=3):
    L = np.column_stack([np.asarray(y) + 10, np.asarray(X1) + 10, np.asarray(X2) + 10])
    return [mk(f"f{i}", ["p", "c1", "c2"], L, rate=rate) for i in range(n)]


G_C = Graph(["p", "c1", "c2"], [("p", "c1"), ("p", "c2")])


def test_c_inclusive_exact_sum():
    y = np.add(X1, X2)
    r = pt.test_c(c_files(y), G_C, use_rate=False)
    p = r["nodes"]["p"]
    assert p["sum_beta"] == pytest.approx(2.0) and p["delta_r2"] == pytest.approx(1.0)
    assert p["sum_beta_ci"] == pytest.approx([2.0, 2.0])
    assert p["decision"] == INCLUSIVE and r["label"] == "unadjusted for load"


def test_c_exclusive_orthogonal():
    p = pt.test_c(c_files(Y0), G_C, use_rate=False)["nodes"]["p"]
    assert p["delta_r2"] == pytest.approx(0.0, abs=1e-12)
    assert p["delta_r2_ci"][1] == pytest.approx(0.0, abs=1e-12)
    assert p["decision"] == EXCLUSIVE


def test_c_adjusted_model():
    g = Graph(["p", "c1"], [("p", "c1")])
    y = np.add(X1, X2)        # rate = X2 explains half of y, child X1 the other half
    L = np.column_stack([y + 10, np.asarray(X1) + 10])
    files = [mk(f"f{i}", ["p", "c1"], L, rate=np.asarray(X2) + 5) for i in range(3)]
    p = pt.test_c(files, g, use_rate=True)["nodes"]["p"]
    assert p["sum_beta"] == pytest.approx(1.0)
    assert p["delta_r2"] == pytest.approx(0.5)
    assert p["decision"] == INCLUSIVE
    assert p["sensitivity_unadjusted"]["delta_r2"] == pytest.approx(0.5)
    with pytest.raises(ValueError):
        pt.test_c(c_files(Y0), G_C, use_rate=True)


# ------------------------------------------------------------------ test (d)
def test_d_candidates_and_verdict():
    hits = pt.test_d_candidates(["latency_0", "request_rate", "RPS_total", "label_3"])
    assert [h["name"] for h in hits] == ["request_rate", "RPS_total"]
    assert pt.test_d_verdict("no", ["no candidate column"])["verdict"] == "no"
    with pytest.raises(ValueError):
        pt.test_d_verdict("maybe", ["x"])


# ------------------------------------------------------------------ section 7
def test_section7_rule():
    assert node_verdict(INCLUSIVE, EXCLUSIVE, EXCLUSIVE) == "inconclusive"
    assert node_verdict(INCLUSIVE, INCLUSIVE, INCONCLUSIVE) == "inclusive"
    assert node_verdict(EXCLUSIVE, INSUFFICIENT, EXCLUSIVE) == "exclusive"
    assert node_verdict(INCLUSIVE, INCLUSIVE, EXCLUSIVE) == "inconclusive"
    assert node_verdict(INCLUSIVE, UNTESTABLE, INCONCLUSIVE) == "inconclusive"
    assert node_verdict(EXCLUSIVE, EXCLUSIVE, EXCLUSIVE) == "exclusive"


def test_run_audit_end_to_end():
    r = run_audit([b_file(f"f{i}", 2.0) for i in range(5)], G3, use_rate=False)
    assert r["nodes"]["x"]["verdict"] == LEAF
    assert set(r["nodes"]["p"]) == {"a", "b", "c", "verdict"}
    assert r["stop_rule_checks"]["n_non_leaf"] == 1


# ------------------------------------------------------------------ Amendment 3
def test_dataset_verdict_rule():
    from audit.verdict import dataset_verdict
    # k < 3: two decisive nodes, both inclusive -> inconclusive
    r = dataset_verdict(["inclusive", "inclusive", "inconclusive"])
    assert (r["k"], r["verdict"]) == (2, "inconclusive")
    # s exactly 0.8 (4 of 5) -> inclusive
    r = dataset_verdict(["inclusive"] * 4 + ["exclusive"] + ["inconclusive"] * 3)
    assert r["k"] == 5 and r["s"] == pytest.approx(0.8) and r["verdict"] == "inclusive"
    # s exactly 0.2 (1 of 5) -> exclusive
    r = dataset_verdict(["inclusive"] + ["exclusive"] * 4)
    assert r["s"] == pytest.approx(0.2) and r["verdict"] == "exclusive"
    # mixed, s = 0.6 -> inconclusive
    r = dataset_verdict(["inclusive"] * 3 + ["exclusive"] * 2)
    assert r["verdict"] == "inconclusive"
    # s just below 0.8 (7 of 9 = 0.777...) -> inconclusive
    assert dataset_verdict(["inclusive"] * 7 + ["exclusive"] * 2)["verdict"] == "inconclusive"
    # no decisive node
    r = dataset_verdict(["inconclusive"] * 4)
    assert r["k"] == 0 and r["s"] is None and r["verdict"] == "inconclusive"
    with pytest.raises(ValueError):
        dataset_verdict(["not testable (leaf)"])
