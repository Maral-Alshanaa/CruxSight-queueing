"""Post-fault guard (PROTOCOL 1.3) and file-level percentile bootstrap (PROTOCOL 1.2)."""
from functools import lru_cache

import numpy as np

B_DEFAULT = 2000
SEED_DEFAULT = 0
G_DEFAULT = 60.0


def normal_mask(t, labels, G=G_DEFAULT):
    """Normal windows after the post-fault guard.

    A window is normal if no node is labelled in it and no labelled window lies in
    [t - G, t), i.e. it is not within G seconds after any bottleneck-labelled window.
    G = 0 disables the guard (exploratory sensitivity only).
    """
    if G < 0:
        raise ValueError("G must be >= 0")
    any_lab = labels.any(axis=1)
    lab_t = t[any_lab]
    if lab_t.size == 0 or G == 0:
        return ~any_lab
    i = np.searchsorted(lab_t, t - G, side="left")
    j = np.minimum(i, lab_t.size - 1)
    guarded = (i < lab_t.size) & (lab_t[j] < t)
    return ~any_lab & ~guarded


@lru_cache(maxsize=64)
def _index_matrix(n, B, seed):
    rng = np.random.default_rng(seed)
    m = rng.integers(0, n, size=(B, n))
    m.setflags(write=False)
    return m


def index_matrix(n, B=B_DEFAULT, seed=SEED_DEFAULT):
    """(B, n) indices of files drawn with replacement; a fresh generator per call."""
    if n < 1:
        raise ValueError("bootstrap needs at least one file")
    return _index_matrix(int(n), int(B), int(seed))


def percentile_ci(samples, level=0.95):
    samples = np.asarray(samples, dtype=float)
    if not np.all(np.isfinite(samples)):
        raise ValueError("non-finite bootstrap statistic")
    a = (1.0 - level) / 2.0 * 100.0
    lo, hi = np.percentile(samples, [a, 100.0 - a])
    return float(lo), float(hi)


def boot_mean(values, B=B_DEFAULT, seed=SEED_DEFAULT):
    """Mean over files and its percentile CI, resampling files."""
    v = np.asarray(values, dtype=float)
    idx = index_matrix(v.size, B, seed)
    return float(v.mean()), percentile_ci(v[idx].mean(axis=1))


def boot_ratio(sums, counts, B=B_DEFAULT, seed=SEED_DEFAULT):
    """sum(sums)/sum(counts) with files (clusters) resampled together."""
    s = np.asarray(sums, dtype=float)
    c = np.asarray(counts, dtype=float)
    idx = index_matrix(s.size, B, seed)
    return float(s.sum() / c.sum()), percentile_ci(s[idx].sum(axis=1) / c[idx].sum(axis=1))
