"""Synthetic generators for the P0 calibration (PROTOCOL section 8).

Every parameter comes from experiments/p0_calibration_config.json; this module holds no
tunable constants of its own.
"""
import copy
import json
from dataclasses import dataclass

import numpy as np

from .data import FileData, Graph
from .stats import normal_mask


def load_config(path):
    with open(path, encoding="ascii") as fh:
        return json.load(fh)


def with_override(cfg, override):
    """Copy of cfg with dotted-key overrides, e.g. {"own_time.sigma_log": 0.4}."""
    out = copy.deepcopy(cfg)
    for key, val in override.items():
        if key == "name":
            continue
        *path, last = key.split(".")
        d = out
        for p in path:
            d = d[p]
        if last not in d:
            raise KeyError(f"override key {key} not in config")
        d[last] = val
    return out


# ---------------------------------------------------------------- run design
@dataclass(frozen=True)
class RunSpec:
    run_index: int
    truth: str
    lam: float
    cv: float
    rep: int
    cell_index: int
    rate_present: bool
    seed: tuple


def main_specs(cfg):
    g = cfg["design"]["grid"]
    nl, nc, nr = len(g["lambda"]), len(g["cv"]), g["reps"]
    per_truth = nl * nc * nr
    assert per_truth == cfg["design"]["runs_per_truth_type"]
    fam = tuple(cfg["design"].get("seed_family", [0]))
    specs = []
    for run_index in range(2 * per_truth):
        k, truth = divmod(run_index, 2)
        truth = "inclusive" if truth == 0 else "exclusive"
        cell, rep = divmod(k, nr)
        li, ci = divmod(cell, nc)
        specs.append(RunSpec(run_index, truth, g["lambda"][li], g["cv"][ci], rep, cell,
                             (cell + rep) % 2 == 0, fam + (run_index,)))
    assert len(specs) == cfg["design"]["n_runs"]
    return specs


def sensitivity_specs(cfg, sens_index):
    g = cfg["design"]["grid"]
    nc = len(g["cv"])
    n_cells = len(g["lambda"]) * nc
    specs = []
    for run_index in range(2 * n_cells):
        cell, truth = divmod(run_index, 2)
        truth = "inclusive" if truth == 0 else "exclusive"
        li, ci = divmod(cell, nc)
        specs.append(RunSpec(run_index, truth, g["lambda"][li], g["cv"][ci], 0, cell,
                             cell % 2 == 0, (1, sens_index, run_index)))
    return specs


# ---------------------------------------------------------------- graph and own times
def make_graph(rng, cfg):
    gc = cfg["graph"]
    lo, hi = gc["n_nodes"]
    for _ in range(gc["max_redraws"]):
        n = int(rng.integers(lo, hi + 1))
        depth, fan, parent = [0], [0], [-1]
        for i in range(1, n):
            ok = [j for j in range(i) if depth[j] < gc["max_depth"] and fan[j] < gc["max_fanout"]]
            p = ok[int(rng.integers(0, len(ok)))]
            parent.append(p)
            depth.append(depth[p] + 1)
            fan.append(0)
            fan[p] += 1
        if sum(f > 0 for f in fan) >= gc["min_non_leaf"]:
            names = [f"n{i:02d}" for i in range(n)]
            edges = [(names[parent[i]], names[i]) for i in range(1, n)]
            return Graph(names, edges), parent
    raise RuntimeError("graph redraw limit reached")


def expected_contributions(E, parent, modes, cfg):
    """Expected children contribution Cbar_n and inclusive time I_n (config definition)."""
    n = len(E)
    rep = 1.0 + cfg["composition"]["serial_repeat_visit_prob"]
    I = np.array(E, dtype=float)
    Cbar = np.zeros(n)
    kids = [[] for _ in range(n)]
    for i in range(1, n):
        kids[parent[i]].append(i)
    for i in range(n - 1, -1, -1):           # children always have larger indices
        if kids[i]:
            ci = [I[c] for c in kids[i]]
            Cbar[i] = rep * sum(ci) if modes[i] == "serial" else max(ci)
            I[i] = E[i] + Cbar[i]
    return Cbar, I, kids


def draw_own_times(rng, parent, modes, cfg):
    ot, fl = cfg["own_time"], cfg["inclusive_floor"]
    n = len(parent)
    for tries in range(1, fl["max_redraws"] + 1):
        E = ot["scale"] * np.exp(rng.normal(ot["mu_log"], ot["sigma_log"], size=n))
        Cbar, _, kids = expected_contributions(E, parent, modes, cfg)
        ratio = np.array([Cbar[i] / E[i] if kids[i] else np.inf for i in range(n)])
        if np.all(ratio >= fl["children_contribution_min_ratio"]):
            return E, Cbar, kids, tries
    raise RuntimeError("own-time redraw limit reached (inclusive floor)")


# ---------------------------------------------------------------- files
def _place_events(rng, T, cfg):
    fc = cfg["faults"]
    k = int(rng.integers(fc["events_per_file"][0], fc["events_per_file"][1] + 1))
    spans = []
    for _ in range(k):
        length = int(rng.integers(fc["event_windows"][0], fc["event_windows"][1] + 1))
        for _ in range(fc["max_redraws"]):
            s = int(rng.integers(0, T - length + 1))
            e = s + length + fc["tail_windows"]          # end of event + tail (exclusive)
            if all(s >= e2 + 1 or e + 1 <= s2 for s2, e2, _ in spans):
                spans.append((s, e, length))
                break
        else:
            return None
    return spans


def gen_file(rng, name, graph, parent, kids, E, modes, spec, cfg):
    """Returns (FileData, X, n_floored, n_values, file_redraws)."""
    mc, fc, fi = cfg["multiplier"], cfg["faults"], cfg["files"]
    n = len(E)
    var = spec.cv ** 2
    a = mc["ar1_coef"]
    for redraw in range(fc["max_redraws"]):
        T = int(rng.integers(fi["windows_per_file"][0], fi["windows_per_file"][1] + 1))
        t = np.arange(T) * fi["window_s"]
        S = np.zeros(T)
        lv = spec.lam * var
        if lv > 0:
            S[0] = rng.normal(0.0, np.sqrt(lv))
            eps = rng.normal(0.0, np.sqrt(lv * (1 - a * a)), size=T)
            for i in range(1, T):
                S[i] = a * S[i - 1] + eps[i]
        nv = (1 - spec.lam) * var
        e = rng.normal(0.0, np.sqrt(nv), size=(T, n)) if nv > 0 else np.zeros((T, n))
        raw = 1.0 + S[:, None] + e
        M = np.maximum(mc["floor"], raw)
        n_floor = int(np.sum(raw < mc["floor"]))
        spans = _place_events(rng, T, cfg)
        if spans is None:
            continue
        F = np.ones((T, n))
        lab = np.zeros((T, n), dtype=bool)
        for s, _, length in spans:
            phi = float(rng.uniform(fc["phi"][0], fc["phi"][1]))
            x = int(rng.integers(0, n))
            F[s:s + length, x] *= phi
            lab[s:s + length, x] = True
            for k in range(1, fc["tail_windows"] + 1):
                j = s + length - 1 + k
                if j < T:
                    F[j, x] *= 1.0 + (phi - 1.0) * 0.5 ** k
        X = E[None, :] * M * F
        L = X.copy()
        if spec.truth == "inclusive":
            pv = cfg["composition"]["serial_repeat_visit_prob"]
            for i in range(n - 1, -1, -1):
                if kids[i]:
                    if modes[i] == "serial":
                        v = 1.0 + (rng.random((T, len(kids[i]))) < pv)
                        C = np.sum(v * L[:, kids[i]], axis=1)
                    else:
                        C = np.max(L[:, kids[i]], axis=1)
                    L[:, i] = X[:, i] + C
        rate = None
        if spec.rate_present:
            rc = cfg["rate_column"]
            eR = rng.normal(0.0, np.sqrt(nv), size=T) if nv > 0 else np.zeros(T)
            rate = rc["base_rate"] * (1.0 + S + eR)
        m = normal_mask(t, lab, cfg["audit"]["G_s"])
        if m.mean() < fc["min_normal_fraction_after_guard"]:
            continue
        f = FileData(name, graph.nodes, t, L, lab, rate)
        return f, X, n_floor, T * n, redraw
    raise RuntimeError("file redraw limit reached")


def generate_run(spec, cfg):
    rng = np.random.default_rng(list(spec.seed))
    graph, parent = make_graph(rng, cfg)
    n = len(parent)
    has_kids = [bool(graph.children[nm]) for nm in graph.nodes]
    modes = [("serial" if rng.random() < cfg["composition"]["p_serial"] else "parallel")
             if has_kids[i] else None for i in range(n)]
    E, Cbar, kids, e_tries = draw_own_times(rng, parent, modes, cfg)
    lo, hi = cfg["files"]["per_run"]
    n_files = int(rng.integers(lo, hi + 1))
    files, n_floor, n_vals, f_redraws = [], 0, 0, 0
    for k in range(n_files):
        f, _, nf, nv, rd = gen_file(rng, f"file{k:03d}", graph, parent, kids, E, modes, spec, cfg)
        files.append(f)
        n_floor += nf
        n_vals += nv
        f_redraws += rd
    node_meta = {}
    for i, nm in enumerate(graph.nodes):
        if kids[i]:
            node_meta[nm] = {"mode": modes[i],
                             "children_contribution_ratio": float(Cbar[i] / E[i]),
                             "parent_children_time_ratio": float(E[i] / sum(E[c] for c in kids[i]))}
    meta = {"n_nodes": n, "n_non_leaf": len(graph.non_leaf), "n_files": n_files,
            "own_time_redraws": e_tries, "file_redraws": f_redraws,
            "floored_fraction": n_floor / n_vals, "node_meta": node_meta}
    return files, graph, meta
