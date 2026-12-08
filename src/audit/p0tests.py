"""Tests (a)-(d) of docs/PROTOCOL.md sections 3, 4, 4.1, 5 and 6.

All bootstraps resample FILES with replacement (B = 2000, seed = 0, percentile 95% CI).
"""
import numpy as np

from . import EXCLUSIVE, INCLUSIVE, INCONCLUSIVE, INSUFFICIENT, LEAF, UNTESTABLE
from .stats import B_DEFAULT, G_DEFAULT, SEED_DEFAULT, boot_mean, boot_ratio, index_matrix, \
    normal_mask, percentile_ci

A_INCL_LO = 0.90
A_EXCL_HI = 0.75
B_INCL_POINT = 1.0
B_MARGIN = 0.5
B_MIN_UNITS = 5
B_MIN_FILES = 3
C_SUMBETA_LO = 0.6
C_DR2 = 0.2
D_KEYWORDS = ("rate", "throughput", "rps", "qps", "request", "count")


# ---------------------------------------------------------------- test (a), section 3
def test_a(files, graph, G=G_DEFAULT, B=B_DEFAULT, seed=SEED_DEFAULT):
    graph.check_aligned(files)
    ix = graph.index
    D = {p: [] for p in graph.non_leaf}
    skipped = []
    for f in files:
        m = normal_mask(f.t, f.labels, G)
        if not m.any():
            skipped.append(f.name)
            continue
        Lm = f.L[m]
        for p in graph.non_leaf:
            fr = [np.mean(Lm[:, ix[p]] >= Lm[:, ix[c]]) for c in graph.children[p]]
            D[p].append(float(np.mean(fr)))
    out = {"files_without_normal_windows": skipped, "nodes": {}}
    for n in graph.nodes:
        if n not in D:
            out["nodes"][n] = {"decision": LEAF}
            continue
        if not D[n]:
            raise ValueError(f"test (a): no file with normal windows for {n}")
        stat, (lo, hi) = boot_mean(D[n], B, seed)
        if lo >= A_INCL_LO:
            dec = INCLUSIVE
        elif hi <= A_EXCL_HI:
            dec = EXCLUSIVE
        else:
            dec = INCONCLUSIVE
        out["nodes"][n] = {"statistic": stat, "ci": [lo, hi], "n_files": len(D[n]),
                           "decision": dec}
    return out


# ---------------------------------------------------------------- test (b), section 4
def unit_d(z_p, z_nonanc):
    """d(p; f, x) for one unit. Raises on any non-finite z (after exclusions)."""
    z_p = np.asarray(z_p, dtype=float)
    z_nonanc = np.asarray(z_nonanc, dtype=float)
    if z_p.size == 0:
        raise ValueError("unit without event windows")
    if z_nonanc.size == 0:
        raise ValueError("empty non-ancestor set: unit is not usable")
    if not (np.all(np.isfinite(z_p)) and np.all(np.isfinite(z_nonanc))):
        raise FloatingPointError("NaN or infinite z after exclusion")
    return float(z_p.mean() - z_nonanc.mean())


def test_b(files, graph, G=G_DEFAULT, B=B_DEFAULT, seed=SEED_DEFAULT, vm_of=None):
    """vm_of: optional dict node -> VM id. If None, VM placement is recorded as unknown."""
    graph.check_aligned(files)
    ix = graph.index
    nodes = graph.nodes
    units = {p: [] for p in graph.non_leaf}          # (file index, x, d)
    not_usable = {p: [] for p in graph.non_leaf}     # (file, x, reason)
    excluded_pairs = []
    single_fault_nodes = set()
    for fi, f in enumerate(files):
        m = normal_mask(f.t, f.labels, G)
        base = f.L[m]
        if base.shape[0] >= 2:
            mu = base.mean(axis=0)
            sd = base.std(axis=0, ddof=1)
        else:
            mu = np.full(len(nodes), np.nan)
            sd = np.full(len(nodes), np.nan)
        valid = np.isfinite(sd) & (sd > 0)
        for j in np.flatnonzero(~valid):
            excluded_pairs.append([f.name, nodes[j]])
        z = np.full(f.L.shape, np.nan)
        z[:, valid] = (f.L[:, valid] - mu[valid]) / sd[valid]
        only = f.labels.sum(axis=1) == 1
        for x in nodes:
            ev = only & f.labels[:, ix[x]]
            if not ev.any():
                continue
            single_fault_nodes.add(x)
            anc_x, desc_x = graph.ancestors(x), graph.descendants(x)
            nonanc = [n for n in nodes
                      if n != x and n not in anc_x and n not in desc_x and valid[ix[n]]
                      and (vm_of is None or vm_of[n] != vm_of[x])]
            for p in anc_x:
                if not valid[ix[p]]:
                    not_usable[p].append([f.name, x, "p excluded (baseline SD zero or undefined)"])
                    continue
                if not nonanc:
                    not_usable[p].append([f.name, x, "empty non-ancestor set"])
                    continue
                zev = z[ev]
                d = unit_d(zev[:, ix[p]], zev[:, [ix[n] for n in nonanc]])
                units[p].append((fi, x, d))
    out = {"vm_placement": "unknown" if vm_of is None else "known",
           "excluded_file_node_pairs": excluded_pairs,
           "n_excluded_file_node_pairs": len(excluded_pairs),
           "event_counts": {}, "nodes": {}}
    for n in nodes:
        if n not in units:
            out["nodes"][n] = {"decision": LEAF}
            continue
        u = units[n]
        fset = sorted({fi for fi, _, _ in u})
        out["event_counts"][n] = {"usable_units": len(u), "distinct_files": len(fset)}
        rec = {"usable_units": len(u), "distinct_files": len(fset),
               "not_usable": not_usable[n]}
        if not (graph.descendants(n) & single_fault_nodes):
            rec["decision"] = UNTESTABLE
        elif len(u) < B_MIN_UNITS or len(fset) < B_MIN_FILES:
            rec["decision"] = INSUFFICIENT
        else:
            pos = {fi: k for k, fi in enumerate(fset)}
            sums = np.zeros(len(fset))
            cnts = np.zeros(len(fset))
            for fi, _, d in u:
                sums[pos[fi]] += d
                cnts[pos[fi]] += 1
            stat, (lo, hi) = boot_ratio(sums, cnts, B, seed)
            if stat >= B_INCL_POINT and lo > B_MARGIN:
                dec = INCLUSIVE
            elif hi < B_MARGIN:
                dec = EXCLUSIVE
            else:
                dec = INCONCLUSIVE
            rec.update({"statistic": stat, "ci": [lo, hi], "decision": dec})
        out["nodes"][n] = rec
    return out


def b_testable(decision):
    return decision in (INCLUSIVE, EXCLUSIVE, INCONCLUSIVE)


# ---------------------------------------------------------------- test (c), section 5
def _ols_from_moments(M, k, r):
    """M: moment matrix of [X (k children), R (r rate cols), y]. Returns
    (sum beta_children, R2_full, R2_reduced) for full = X+R, reduced = R (or nothing)."""
    yy = M[..., -1, -1]
    if np.any(yy <= 0):
        raise ValueError("test (c): zero variance of the parent after demeaning")
    q = k + r
    beta = np.linalg.solve(M[..., :q, :q], M[..., :q, -1:])[..., 0]
    sse = yy - np.einsum("...i,...i->...", beta, M[..., :q, -1])
    r2_full = 1.0 - sse / yy
    if r:
        g = np.linalg.solve(M[..., k:q, k:q], M[..., k:q, -1:])[..., 0]
        r2_red = 1.0 - (yy - np.einsum("...i,...i->...", g, M[..., k:q, -1])) / yy
    else:
        r2_red = np.zeros_like(yy)
    return beta[..., :k].sum(axis=-1), r2_full, r2_red, beta[..., :k]


def test_c(files, graph, use_rate, G=G_DEFAULT, B=B_DEFAULT, seed=SEED_DEFAULT):
    """use_rate: True if test (d) found a rate column (adjusted model is then primary)."""
    graph.check_aligned(files)
    ix = graph.index
    if use_rate and any(f.rate is None for f in files):
        raise ValueError("test (c): use_rate set but a file has no rate column")
    masks = [normal_mask(f.t, f.labels, G) for f in files]
    out = {"primary_model": "adjusted" if use_rate else "unadjusted",
           "label": None if use_rate else "unadjusted for load", "nodes": {}}
    for n in graph.nodes:
        if not graph.children[n]:
            out["nodes"][n] = {"decision": LEAF}
            continue
        cols = [ix[c] for c in graph.children[n]]
        k = len(cols)
        mom_u, mom_a, used = [], [], []
        for f, m in zip(files, masks):
            if m.sum() < 2:
                continue
            X = f.L[m][:, cols]
            y = f.L[m, ix[n]][:, None]
            X = X - X.mean(axis=0)
            y = y - y.mean(axis=0)
            Zu = np.hstack([X, y])
            mom_u.append(Zu.T @ Zu)
            if use_rate:
                R = f.rate[m][:, None]
                R = R - R.mean(axis=0)
                Za = np.hstack([X, R, y])
                mom_a.append(Za.T @ Za)
            used.append(f.name)
        if not used:
            raise ValueError(f"test (c): no file with normal windows for {n}")
        idx = index_matrix(len(used), B, seed)
        res = {}
        for name, mom, r in (("unadjusted", mom_u, 0), ("adjusted", mom_a, 1)):
            if r and not use_rate:
                continue
            M = np.array(mom)
            sb, r2f, r2r, beta = _ols_from_moments(M.sum(axis=0), k, r)
            sbb, r2fb, r2rb, _ = _ols_from_moments(M[idx].sum(axis=1), k, r)
            res[name] = {"sum_beta": float(sb), "sum_beta_ci": list(percentile_ci(sbb)),
                         "beta": {c: float(b) for c, b in zip(graph.children[n], beta)},
                         "delta_r2": float(r2f - r2r),
                         "delta_r2_ci": list(percentile_ci(r2fb - r2rb)),
                         "decision": _c_decision(percentile_ci(sbb)[0], r2f - r2r,
                                                 percentile_ci(r2fb - r2rb)[1])}
        primary = res["adjusted" if use_rate else "unadjusted"]
        rec = dict(primary)
        rec["n_files"] = len(used)
        if use_rate:
            rec["sensitivity_unadjusted"] = res["unadjusted"]
            rec["adjusted_unadjusted_disagree"] = (res["adjusted"]["decision"]
                                                   != res["unadjusted"]["decision"])
        out["nodes"][n] = rec
    return out


def _c_decision(sumbeta_lo, dr2_point, dr2_hi):
    inc = sumbeta_lo >= C_SUMBETA_LO and dr2_point >= C_DR2
    exc = dr2_hi <= C_DR2
    if inc and not exc:
        return INCLUSIVE
    if exc and not inc:
        return EXCLUSIVE
    return INCONCLUSIVE


# ---------------------------------------------------------------- test (d), section 6
def test_d_candidates(columns, metadata=()):
    """All column names / metadata strings matching the keywords (case-insensitive).
    A name match alone is not evidence of meaning: the verdict needs manual review."""
    hits = []
    for src, items in (("column", columns), ("metadata", metadata)):
        for s in items:
            kw = [k for k in D_KEYWORDS if k in str(s).lower()]
            if kw:
                hits.append({"source": src, "name": str(s), "keywords": kw})
    return hits


def test_d_verdict(verdict, evidence):
    if verdict not in ("yes", "no", "derivable from trace counts"):
        raise ValueError(f"invalid test (d) verdict {verdict!r}")
    if not evidence:
        raise ValueError("test (d) verdict needs evidence")
    return {"verdict": verdict, "evidence": evidence}


# keep pytest from collecting these library functions when a test module imports them
for _f in (test_a, test_b, test_c, test_d_candidates, test_d_verdict):
    _f.__test__ = False
