"""Session 23 – Inverted files (IVF) and Product Quantization (PQ / Residual).
Module 4: Vector Search and High-Dimensional Similarity (CO4)

Implements:
  - Coarse k-means clustering for IVF inverted lists (nlist / nprobe)
  - Product Quantization (PQ) across M subspaces with K centroids per subspace
  - Residual Quantization (RQ) encoding remaining error after coarse quantizer
"""
from __future__ import annotations
import math
import random


def _sq_dist(a: list[float], b: list[float]) -> float:
    return sum((x - y) ** 2 for x, y in zip(a, b))


def _kmeans(vectors: list[list[float]], k: int, iters: int = 8, seed: int = 42) -> list[list[float]]:
    rng = random.Random(seed)
    k = min(k, len(vectors))
    centroids = [list(v) for v in rng.sample(vectors, k)]
    dim = len(vectors[0])
    for _ in range(iters):
        clusters: list[list[list[float]]] = [[] for _ in range(k)]
        for v in vectors:
            best = min(range(k), key=lambda c: _sq_dist(v, centroids[c]))
            clusters[best].append(v)
        for c in range(k):
            if clusters[c]:
                centroids[c] = [
                    sum(v[d] for v in clusters[c]) / len(clusters[c])
                    for d in range(dim)
                ]
    return centroids


class IVFPQIndex:
    """Coarse IVF + Product Quantization + optional Residual encoding."""

    def __init__(self, dim: int, nlist: int = 8, pq_m: int = 4, pq_k: int = 8, seed: int = 42):
        if dim % pq_m != 0:
            raise ValueError("dim must be divisible by pq_m")
        self.dim = dim
        self.nlist = nlist
        self.pq_m = pq_m
        self.sub_dim = dim // pq_m
        self.pq_k = pq_k
        self.seed = seed
        self.coarse_centroids: list[list[float]] = []
        self.pq_codebooks: list[list[list[float]]] = []
        self.lists: dict[int, list[tuple[int, tuple[int, ...]]]] = {}
        self.raw_vectors: dict[int, list[float]] = {}

    def train(self, train_vecs: list[list[float]]) -> None:
        self.coarse_centroids = _kmeans(train_vecs, self.nlist, iters=8, seed=self.seed)
        # Compute residuals relative to coarse centroid (IVF-PQ residual coding)
        residuals = []
        for v in train_vecs:
            c = min(range(len(self.coarse_centroids)), key=lambda i: _sq_dist(v, self.coarse_centroids[i]))
            residuals.append([a - b for a, b in zip(v, self.coarse_centroids[c])])

        self.pq_codebooks = []
        for m in range(self.pq_m):
            s = m * self.sub_dim
            subvecs = [r[s:s + self.sub_dim] for r in residuals]
            self.pq_codebooks.append(_kmeans(subvecs, self.pq_k, iters=8, seed=self.seed + m))

    def _encode_residual(self, res: list[float]) -> tuple[int, ...]:
        codes = []
        for m in range(self.pq_m):
            s = m * self.sub_dim
            sub = res[s:s + self.sub_dim]
            cb = self.pq_codebooks[m]
            best = min(range(len(cb)), key=lambda c: _sq_dist(sub, cb[c]))
            codes.append(best)
        return tuple(codes)

    def reconstruct(self, cid: int, codes: tuple[int, ...]) -> list[float]:
        vec = list(self.coarse_centroids[cid])
        for m, code in enumerate(codes):
            s = m * self.sub_dim
            cb_vec = self.pq_codebooks[m][code]
            for j in range(self.sub_dim):
                vec[s + j] += cb_vec[j]
        return vec

    def add(self, pid: int, vec: list[float]) -> float:
        """Add vector and return its reconstruction squared error."""
        self.raw_vectors[pid] = vec
        cid = min(range(len(self.coarse_centroids)), key=lambda i: _sq_dist(vec, self.coarse_centroids[i]))
        res = [a - b for a, b in zip(vec, self.coarse_centroids[cid])]
        codes = self._encode_residual(res)
        self.lists.setdefault(cid, []).append((pid, codes))
        rec = self.reconstruct(cid, codes)
        return _sq_dist(vec, rec)

    def search(self, query: list[float], k: int = 10, nprobe: int = 2) -> list[tuple[int, float]]:
        coarse_dists = sorted((_sq_dist(query, c), i) for i, c in enumerate(self.coarse_centroids))
        cands = []
        for _, cid in coarse_dists[:nprobe]:
            for pid, codes in self.lists.get(cid, ()):
                rec = self.reconstruct(cid, codes)
                cands.append((pid, math.sqrt(_sq_dist(query, rec))))
        cands.sort(key=lambda x: (x[1], x[0]))
        return cands[:k]

    def compressed_memory_bytes(self) -> int:
        # 1 byte per subspace code per vector
        total_vecs = sum(len(v) for v in self.lists.values())
        return total_vecs * self.pq_m


if __name__ == "__main__":
    rng = random.Random(42)
    dim = 16
    train = [[rng.gauss(0, 1) for _ in range(dim)] for _ in range(150)]
    eval_pts = [(i, [rng.gauss(0, 1) for _ in range(dim)]) for i in range(250)]
    idx = IVFPQIndex(dim=dim, nlist=8, pq_m=4, pq_k=8)
    idx.train(train)
    errs = [idx.add(pid, v) for pid, v in eval_pts]
    q = [rng.gauss(0, 1) for _ in range(dim)]
    exact = {pid for pid, _ in sorted(((i, math.sqrt(_sq_dist(q, v))) for i, v in eval_pts), key=lambda x: x[1])[:10]}
    for np in [1, 2, 4, 8]:
        got = {pid for pid, _ in idx.search(q, k=10, nprobe=np)}
        print(f"nprobe={np} | Recall@10={len(got & exact)/10:.2f} | mean_recon_MSE={sum(errs)/len(errs):.3f}")
