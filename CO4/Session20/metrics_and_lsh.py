"""Session 20 – Distance metrics and projection hashing.
Module 4: Vector Search and High-Dimensional Similarity (CO4)

Implements:
  - 5 distance/similarity measures: Euclidean, Cosine, Dot Product, Manhattan, Hamming
  - Random-Hyperplane LSH (for Cosine similarity)
  - p-Stable LSH (for Euclidean L2 distance)
"""
from __future__ import annotations
import math
import random


def euclidean(a: list[float], b: list[float]) -> float:
    return math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b)))


def manhattan(a: list[float], b: list[float]) -> float:
    return sum(abs(x - y) for x, y in zip(a, b))


def dot_product(a: list[float], b: list[float]) -> float:
    return sum(x * y for x, y in zip(a, b))


def cosine_sim(a: list[float], b: list[float]) -> float:
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    return dot_product(a, b) / (na * nb) if (na > 0 and nb > 0) else 0.0


def hamming_bits(a: list[int], b: list[int]) -> int:
    return sum(1 for x, y in zip(a, b) if x != y)


class RandomHyperplaneLSH:
    """Sign-random-projection LSH for Cosine similarity across L tables of K bits."""

    def __init__(self, dim: int, num_tables: int = 8, num_bits: int = 6, seed: int = 42):
        self.dim = dim
        self.num_tables = num_tables
        self.num_bits = num_bits
        rng = random.Random(seed)
        self.planes = [
            [[rng.gauss(0, 1) for _ in range(dim)] for _ in range(num_bits)]
            for _ in range(num_tables)
        ]
        self.tables: list[dict[int, list[int]]] = [{} for _ in range(num_tables)]
        self.vectors: dict[int, list[float]] = {}

    def _sig(self, vec: list[float], t: int) -> int:
        code = 0
        for b, plane in enumerate(self.planes[t]):
            if dot_product(vec, plane) >= 0:
                code |= (1 << b)
        return code

    def add(self, doc_id: int, vec: list[float]) -> None:
        self.vectors[doc_id] = vec
        for t in range(self.num_tables):
            key = self._sig(vec, t)
            self.tables[t].setdefault(key, []).append(doc_id)

    def query(self, vec: list[float], k: int = 10) -> tuple[list[tuple[int, float]], int]:
        cands = set()
        for t in range(self.num_tables):
            key = self._sig(vec, t)
            cands.update(self.tables[t].get(key, []))
        scored = [(cid, cosine_sim(vec, self.vectors[cid])) for cid in cands]
        scored.sort(key=lambda x: (-x[1], x[0]))
        return scored[:k], len(cands)


class PStableLSH:
    """p-Stable (Gaussian) LSH for Euclidean L2 distance: floor((a . v + b) / w)."""

    def __init__(self, dim: int, num_tables: int = 8, num_hashes: int = 4,
                 bucket_width: float = 1.5, seed: int = 99):
        self.bucket_width = bucket_width
        rng = random.Random(seed)
        self.projs = [
            [([rng.gauss(0, 1) for _ in range(dim)], rng.uniform(0, bucket_width))
             for _ in range(num_hashes)]
            for _ in range(num_tables)
        ]
        self.tables: list[dict[tuple[int, ...], list[int]]] = [{} for _ in range(num_tables)]
        self.vectors: dict[int, list[float]] = {}

    def _sig(self, vec: list[float], t: int) -> tuple[int, ...]:
        return tuple(
            math.floor((dot_product(vec, a) + b) / self.bucket_width)
            for a, b in self.projs[t]
        )

    def add(self, doc_id: int, vec: list[float]) -> None:
        self.vectors[doc_id] = vec
        for t in range(len(self.tables)):
            key = self._sig(vec, t)
            self.tables[t].setdefault(key, []).append(doc_id)

    def query(self, vec: list[float], k: int = 10) -> tuple[list[tuple[int, float]], int]:
        cands = set()
        for t in range(len(self.tables)):
            cands.update(self.tables[t].get(self._sig(vec, t), []))
        scored = [(cid, euclidean(vec, self.vectors[cid])) for cid in cands]
        scored.sort(key=lambda x: (x[1], x[0]))
        return scored[:k], len(cands)


if __name__ == "__main__":
    a = [1.0, 2.0, 3.0]
    b = [2.0, 4.0, 6.0]  # rescaled copy of a
    print(f"Unnormalised: cos={cosine_sim(a,b):.4f}, dot={dot_product(a,b):.1f}, "
          f"L2={euclidean(a,b):.3f}, L1={manhattan(a,b):.1f}")
    na = [x / math.sqrt(14) for x in a]
    nb = [x / math.sqrt(56) for x in b]
    print(f"Normalised  : cos={cosine_sim(na,nb):.4f}, dot={dot_product(na,nb):.4f}")
