"""Session 15 – Count-Min Sketch for query frequency.
Module 3: Probabilistic Data Structures (CO3)

Implements Count-Min Sketch with:
  - Sizing from (epsilon, delta): w = ceil(e / epsilon), d = ceil(ln(1 / delta))
  - Non-negative updates and point queries (one-sided error: est >= exact)
  - Inner-product helper (reused in Session 28)
"""
from __future__ import annotations
import hashlib
import math


class CountMinSketch:
    """Count-Min Sketch for non-negative frequency estimation."""

    def __init__(self, width: int | None = None, depth: int | None = None,
                 epsilon: float = 0.005, delta: float = 0.01, seed: int = 42):
        if width is None:
            width = math.ceil(math.e / epsilon)
        if depth is None:
            depth = math.ceil(math.log(1.0 / delta))
        self.width = max(8, width)
        self.depth = max(2, depth)
        self.epsilon = math.e / self.width
        self.delta = math.exp(-self.depth)
        self.seed = seed
        self.table = [[0] * self.width for _ in range(self.depth)]
        self.total_count = 0

    @classmethod
    def from_error_bounds(cls, epsilon: float, delta: float, seed: int = 42) -> "CountMinSketch":
        return cls(epsilon=epsilon, delta=delta, seed=seed)

    def _hash_row(self, key: str, row: int) -> int:
        digest = hashlib.sha256(f"{self.seed}:{row}:{key}".encode("utf-8")).digest()
        return int.from_bytes(digest[:8], "big") % self.width

    def update(self, key: str, count: int = 1) -> None:
        if count < 0:
            raise ValueError("Count-Min Sketch requires non-negative updates")
        for r in range(self.depth):
            col = self._hash_row(str(key), r)
            self.table[r][col] += count
        self.total_count += count

    def query(self, key: str) -> int:
        return min(self.table[r][self._hash_row(str(key), r)] for r in range(self.depth))

    def inner_product(self, other: "CountMinSketch") -> int:
        if self.width != other.width or self.depth != other.depth or self.seed != other.seed:
            raise ValueError("Incompatible Count-Min Sketches for inner product")
        return min(
            sum(a * b for a, b in zip(self.table[r], other.table[r]))
            for r in range(self.depth)
        )

    def memory_bytes(self) -> int:
        return self.width * self.depth * 8


if __name__ == "__main__":
    cms = CountMinSketch.from_error_bounds(epsilon=0.01, delta=0.01)
    exact = {}
    queries = ["laptop"] * 500 + ["lightweight laptop"] * 250 + ["phone"] * 120 + ["rare_sku_99"] * 1
    for q in queries:
        cms.update(q)
        exact[q] = exact.get(q, 0) + 1
    print(f"CMS w={cms.width}, d={cms.depth}, total={cms.total_count}, mem={cms.memory_bytes()} B")
    for q in ["laptop", "lightweight laptop", "phone", "rare_sku_99"]:
        est = cms.query(q)
        assert est >= exact[q]
        print(f"  '{q}': exact={exact[q]}, cms_est={est}, overest={est - exact[q]}")
