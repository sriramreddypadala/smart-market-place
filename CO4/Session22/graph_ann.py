"""Session 22 – Graph indexes and disk-based ANN.
Module 4: Vector Search and High-Dimensional Similarity (CO4)

Implements:
  - Guided HNSW (Hierarchical Navigable Small World) index in pure Python
  - Simulated DiskANN block-read model for large-scale disk-backed graph search
"""
from __future__ import annotations
import heapq
import math
import random


def _dist(a: list[float], b: list[float]) -> float:
    return math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b)))


class HNSWIndex:
    """Simplified pure-Python HNSW index with multi-layer greedy routing."""

    def __init__(self, M: int = 8, ef_construction: int = 32, seed: int = 42):
        self.M = M
        self.M_max0 = M * 2
        self.ef_construction = ef_construction
        self.mL = 1.0 / math.log(max(2, M))
        self.rng = random.Random(seed)
        self.vectors: dict[int, list[float]] = {}
        self.levels: dict[int, int] = {}
        self.graph: list[dict[int, list[int]]] = []
        self.entry_point: int | None = None
        self.max_level = -1

    def _random_level(self) -> int:
        r = max(1e-9, self.rng.random())
        return int(-math.log(r) * self.mL)

    def _search_layer(self, query: list[float], ep: int, ef: int, layer: int) -> list[tuple[float, int]]:
        visited = {ep}
        d0 = _dist(query, self.vectors[ep])
        cands = [(d0, ep)]       # min-heap
        results = [(-d0, ep)]    # max-heap

        while cands:
            dc, cur = heapq.heappop(cands)
            worst_d = -results[0][0]
            if dc > worst_d and len(results) >= ef:
                break
            for nb in self.graph[layer].get(cur, ()):
                if nb in visited:
                    continue
                visited.add(nb)
                dn = _dist(query, self.vectors[nb])
                if len(results) < ef or dn < -results[0][0]:
                    heapq.heappush(cands, (dn, nb))
                    heapq.heappush(results, (-dn, nb))
                    if len(results) > ef:
                        heapq.heappop(results)

        return sorted((-neg_d, nid) for neg_d, nid in results)

    def add(self, pid: int, vec: list[float]) -> None:
        self.vectors[pid] = vec
        lvl = self._random_level()
        self.levels[pid] = lvl
        while len(self.graph) <= lvl:
            self.graph.append({})
        for l in range(lvl + 1):
            self.graph[l][pid] = []

        if self.entry_point is None:
            self.entry_point = pid
            self.max_level = lvl
            return

        ep = self.entry_point
        for l in range(self.max_level, lvl, -1):
            res = self._search_layer(vec, ep, ef=1, layer=l)
            ep = res[0][1]

        for l in range(min(lvl, self.max_level), -1, -1):
            res = self._search_layer(vec, ep, ef=self.ef_construction, layer=l)
            max_conn = self.M_max0 if l == 0 else self.M
            neighbors = [nid for _, nid in res[:max_conn]]
            self.graph[l][pid] = neighbors
            for nb in neighbors:
                nb_list = self.graph[l][nb]
                nb_list.append(pid)
                if len(nb_list) > max_conn:
                    nb_vec = self.vectors[nb]
                    nb_list.sort(key=lambda x: _dist(nb_vec, self.vectors[x]))
                    del nb_list[max_conn:]
            if res:
                ep = res[0][1]

        if lvl > self.max_level:
            self.max_level = lvl
            self.entry_point = pid

    def search(self, query: list[float], k: int = 10, ef_search: int = 24) -> list[tuple[int, float]]:
        if self.entry_point is None:
            return []
        ep = self.entry_point
        for l in range(self.max_level, 0, -1):
            ep = self._search_layer(query, ep, ef=1, layer=l)[0][1]
        res = self._search_layer(query, ep, ef=max(k, ef_search), layer=0)
        return [(pid, d) for d, pid in res[:k]]

    def simulate_diskann_io(self, query: list[float], k: int = 10, ef_search: int = 24,
                            nodes_per_page: int = 4) -> tuple[list[tuple[int, float]], int]:
        """SIMULATED: count distinct 4KB-style disk page reads if layer-0 adjacency sits on disk."""
        if self.entry_point is None:
            return [], 0
        ep = self.entry_point
        for l in range(self.max_level, 0, -1):
            ep = self._search_layer(query, ep, ef=1, layer=l)[0][1]

        visited = {ep}
        pages_read = {ep // nodes_per_page}
        d0 = _dist(query, self.vectors[ep])
        cands = [(d0, ep)]
        results = [(-d0, ep)]
        ef = max(k, ef_search)
        while cands:
            dc, cur = heapq.heappop(cands)
            if dc > -results[0][0] and len(results) >= ef:
                break
            pages_read.add(cur // nodes_per_page)
            for nb in self.graph[0].get(cur, ()):
                if nb in visited:
                    continue
                visited.add(nb)
                pages_read.add(nb // nodes_per_page)
                dn = _dist(query, self.vectors[nb])
                if len(results) < ef or dn < -results[0][0]:
                    heapq.heappush(cands, (dn, nb))
                    heapq.heappush(results, (-dn, nb))
                    if len(results) > ef:
                        heapq.heappop(results)
        res = sorted((-nd, nid) for nd, nid in results)[:k]
        return [(pid, d) for d, pid in res], len(pages_read)


if __name__ == "__main__":
    rng = random.Random(42)
    pts = [(i, [rng.gauss(0, 1) for _ in range(32)]) for i in range(300)]
    idx = HNSWIndex(M=8, ef_construction=32)
    for pid, v in pts:
        idx.add(pid, v)
    q = [rng.gauss(0, 1) for _ in range(32)]
    exact = {pid for pid, _ in sorted(((i, _dist(q, v)) for i, v in pts), key=lambda x: x[1])[:10]}
    for ef in [10, 24, 48]:
        got, pages = idx.simulate_diskann_io(q, k=10, ef_search=ef)
        rec = len({pid for pid, _ in got} & exact) / 10.0
        print(f"ef={ef:>2} | Recall@10={rec:.2f} | simulated disk pages={pages}")
