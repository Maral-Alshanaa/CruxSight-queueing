"""Input containers with hard validation: one data file, and the directed call graph."""
from dataclasses import dataclass
from typing import Optional

import numpy as np


@dataclass(frozen=True)
class FileData:
    """One data file: per-window latency and bottleneck labels for a fixed node order.

    t: window timestamps in seconds, strictly increasing, shape (T,).
    L: latency values, shape (T, N); column j belongs to nodes[j].
    labels: bottleneck labels, bool, shape (T, N); column j belongs to nodes[j].
    rate: optional request-rate column, shape (T,).
    """
    name: str
    nodes: tuple
    t: np.ndarray
    L: np.ndarray
    labels: np.ndarray
    rate: Optional[np.ndarray] = None

    def __post_init__(self):
        nodes = tuple(self.nodes)
        if len(set(nodes)) != len(nodes):
            raise ValueError(f"{self.name}: duplicate node names")
        if self.L.ndim != 2 or self.labels.ndim != 2 or self.t.ndim != 1:
            raise ValueError(f"{self.name}: L and labels must be 2-D, t must be 1-D")
        T, N = self.L.shape
        if N != len(nodes):
            raise ValueError(f"{self.name}: L has {N} columns but {len(nodes)} nodes")
        if self.labels.shape != (T, N):
            raise ValueError(f"{self.name}: labels shape {self.labels.shape} != L shape {(T, N)}")
        if self.labels.dtype != bool:
            raise ValueError(f"{self.name}: labels must be bool")
        if self.t.shape[0] != T:
            raise ValueError(f"{self.name}: t has {self.t.shape[0]} rows, L has {T}")
        if not np.all(np.isfinite(self.t)) or np.any(np.diff(self.t) <= 0):
            raise ValueError(f"{self.name}: t must be finite and strictly increasing")
        if not np.all(np.isfinite(self.L)):
            raise ValueError(f"{self.name}: non-finite latency value")
        if np.any(self.L < 0):
            raise ValueError(f"{self.name}: negative latency value")
        if self.rate is not None:
            if self.rate.shape != (T,):
                raise ValueError(f"{self.name}: rate shape {self.rate.shape} != {(T,)}")
            if not np.all(np.isfinite(self.rate)):
                raise ValueError(f"{self.name}: non-finite rate value")
        object.__setattr__(self, "nodes", nodes)


class Graph:
    """Directed call graph (caller -> callee). Must be acyclic."""

    def __init__(self, nodes, edges):
        self.nodes = tuple(nodes)
        if len(set(self.nodes)) != len(self.nodes):
            raise ValueError("duplicate node names in graph")
        self.index = {n: i for i, n in enumerate(self.nodes)}
        self.children = {n: [] for n in self.nodes}
        self.parents = {n: [] for n in self.nodes}
        for p, c in edges:
            if p not in self.index or c not in self.index:
                raise ValueError(f"edge {p}->{c} uses an unknown node")
            if p == c:
                raise ValueError(f"self-loop on {p}")
            if c in self.children[p]:
                raise ValueError(f"duplicate edge {p}->{c}")
            self.children[p].append(c)
            self.parents[c].append(p)
        self._desc = {n: self._walk(n, self.children) for n in self.nodes}
        self._anc = {n: self._walk(n, self.parents) for n in self.nodes}
        for n in self.nodes:
            if n in self._desc[n]:
                raise ValueError(f"cycle through {n}")
        self.non_leaf = [n for n in self.nodes if self.children[n]]
        self.leaves = [n for n in self.nodes if not self.children[n]]

    @staticmethod
    def _walk(start, nxt):
        seen, stack = set(), list(nxt[start])
        while stack:
            n = stack.pop()
            if n in seen:
                continue
            seen.add(n)
            stack.extend(nxt[n])
        return seen

    def descendants(self, n):
        return self._desc[n]

    def ancestors(self, n):
        return self._anc[n]

    def check_aligned(self, files):
        """Raise unless every file has exactly the graph's node order."""
        for f in files:
            if f.nodes != self.nodes:
                raise ValueError(f"{f.name}: node/column order does not match the graph")
