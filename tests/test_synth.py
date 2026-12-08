"""Checks of the synthetic generators against experiments/p0_calibration_config.json."""
from pathlib import Path

import numpy as np
import pytest

from audit import synth
from audit.stats import normal_mask

CFG = synth.load_config(Path(__file__).resolve().parents[1]
                        / "experiments" / "p0_calibration_config.json")


def small_cfg():
    """Same generator, fewer files, so tests stay fast."""
    return synth.with_override(CFG, {"files.per_run": [3, 4]})


def test_main_design():
    specs = synth.main_specs(CFG)
    assert len(specs) == 200
    assert specs[0].truth == "inclusive" and specs[1].truth == "exclusive"
    for truth in ("inclusive", "exclusive"):
        s = [x for x in specs if x.truth == truth]
        assert len(s) == 100
        assert sum(x.rate_present for x in s) == 50
        cells = {(x.lam, x.cv) for x in s}
        assert len(cells) == 20
    assert specs[0].seed == (0, 0) and specs[199].seed == (0, 199)
    assert len(synth.sensitivity_specs(CFG, 0)) == 40


def test_override_rejects_unknown_key():
    with pytest.raises(KeyError):
        synth.with_override(CFG, {"own_time.nope": 1})
    c = synth.with_override(CFG, {"own_time.sigma_log": 0.4})
    assert c["own_time"]["sigma_log"] == 0.4 and CFG["own_time"]["sigma_log"] == 0.7


@pytest.mark.parametrize("idx", [0, 1, 2, 3])
def test_graph_constraints(idx):
    rng = np.random.default_rng([9, idx])
    g, parent = synth.make_graph(rng, CFG)
    assert 7 <= len(g.nodes) <= 30
    assert len(g.non_leaf) >= 4
    assert max(len(g.children[n]) for n in g.nodes) <= 6
    depth = [0]
    for i in range(1, len(parent)):
        depth.append(depth[parent[i]] + 1)
    assert max(depth) <= 4


def test_floor_and_events_and_truths():
    cfg = small_cfg()
    for spec in synth.main_specs(cfg)[:4]:
        files, graph, meta = synth.generate_run(spec, cfg)
        for nm, m in meta["node_meta"].items():
            assert m["children_contribution_ratio"] >= 0.3
        for f in files:
            assert 120 <= len(f.t) <= 300
            assert normal_mask(f.t, f.labels, 60.0).mean() >= 0.4
            # labels: only one node per window, runs of 6-20 windows
            assert f.labels.sum(axis=1).max() <= 1
            assert (f.rate is not None) == spec.rate_present


def test_exclusive_and_inclusive_composition():
    cfg = small_cfg()
    spec_inc, spec_exc = synth.main_specs(cfg)[0], synth.main_specs(cfg)[1]
    for spec in (spec_inc, spec_exc):
        rng = np.random.default_rng(list(spec.seed))
        graph, parent = synth.make_graph(rng, cfg)
        n = len(parent)
        modes = [("serial" if rng.random() < 0.5 else "parallel") if graph.children[nm] else None
                 for nm in graph.nodes]
        E, Cbar, kids, _ = synth.draw_own_times(rng, parent, modes, cfg)
        f, X, *_ = synth.gen_file(rng, "f", graph, parent, kids, E, modes, spec, cfg)
        if spec.truth == "exclusive":
            assert np.array_equal(f.L, X)
        else:
            for i in range(n):
                if not kids[i]:
                    assert np.array_equal(f.L[:, i], X[:, i])
                elif modes[i] == "parallel":
                    assert np.allclose(f.L[:, i] - X[:, i], f.L[:, kids[i]].max(axis=1))
                else:
                    C = f.L[:, i] - X[:, i]
                    s = f.L[:, kids[i]].sum(axis=1)
                    assert np.all(C >= s - 1e-9) and np.all(C <= 2 * s + 1e-9)


def test_deterministic():
    cfg = small_cfg()
    spec = synth.main_specs(cfg)[3]
    a, _, _ = synth.generate_run(spec, cfg)
    b, _, _ = synth.generate_run(spec, cfg)
    assert all(np.array_equal(x.L, y.L) and np.array_equal(x.labels, y.labels)
               for x, y in zip(a, b))


def test_recalibration_seed_family():
    rcfg = synth.load_config(Path(__file__).resolve().parents[1]
                             / "experiments" / "p0_recalibration_config.json")
    specs = synth.main_specs(rcfg)
    assert specs[0].seed == (1, 0) and specs[199].seed == (1, 199)
    old = synth.main_specs(CFG)
    assert [(s.truth, s.lam, s.cv, s.rep, s.rate_present) for s in specs] == \
        [(s.truth, s.lam, s.cv, s.rep, s.rate_present) for s in old]
    gen_keys = [k for k in CFG if k not in ("name", "purpose", "protocol_tag", "pass_criterion")]
    for k in gen_keys:
        if k == "design":
            a = {x: y for x, y in CFG[k].items() if x != "seed_scheme"}
            b = {x: y for x, y in rcfg[k].items() if x not in ("seed_scheme", "seed_family")}
            assert a == b
        else:
            assert CFG[k] == rcfg[k], k
