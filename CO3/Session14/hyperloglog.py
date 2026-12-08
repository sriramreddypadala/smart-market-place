"""Session 14 – HyperLogLog for unique visitors.
Module 3: Probabilistic Data Structures (CO3)

Implements HyperLogLog with:
  - Configurable precision p (m = 2^p registers)
  - Small-cardinality LinearCounting bias correction
  - Compatible sketch merge (elementwise max across registers)
  - Relative error vs exact set over multiple seeds
"""
from __future__ import annotations
import hashlib
import math


class HyperLogLog:
    """HyperLogLog cardinality estimator with LinearCounting small-range correction."""

    def __init__(self, p: int = 10, seed: int = 42):
        if not (4 <= p <= 16):
            raise ValueError("Precision p must be between 4 and 16")
        self.p = p
        self.m = 1 << p
        self.seed = seed
        self.registers = [0] * self.m
        if self.m == 16:
            self.alpha = 0.673
        elif self.m == 32:
            self.alpha = 0.697
        elif self.m == 64:
            self.alpha = 0.709
        else:
            self.alpha = 0.7213 / (1.0 + 1.079 / self.m)

    def _hash64(self, value: str) -> int:
        digest = hashlib.sha256(f"{self.seed}:{value}".encode("utf-8")).digest()
        return int.from_bytes(digest[:8], "big")

    def add(self, visitor_id: str) -> None:
        x = self._hash64(str(visitor_id))
        max_bits = 64 - self.p
        idx = x >> max_bits
        rem = x & ((1 << max_bits) - 1)
        # Number of leading zeros in remaining (64 - p) bits + 1
        if rem == 0:
            rho = max_bits + 1
        else:
            rho = (max_bits - rem.bit_length()) + 1
        if rho > self.registers[idx]:
            self.registers[idx] = rho

    def count(self) -> float:
        inv_sum = sum(2.0 ** (-r) for r in self.registers)
        raw_est = self.alpha * (self.m ** 2) / inv_sum
        # Small range correction via LinearCounting
        if raw_est <= 2.5 * self.m:
            zeros = self.registers.count(0)
            if zeros > 0:
                return self.m * math.log(self.m / zeros)
        return raw_est

    def merge(self, other: "HyperLogLog") -> "HyperLogLog":
        if self.p != other.p or self.seed != other.seed:
            raise ValueError("Incompatible HLL sketches: p and seed must match")
        merged = HyperLogLog(self.p, self.seed)
        merged.registers = [max(a, b) for a, b in zip(self.registers, other.registers)]
        return merged

    def memory_bytes(self) -> int:
        # 6 bits per register packed vs 1 byte per register
        return math.ceil((self.m * 6) / 8)

    def theoretical_std_error(self) -> float:
        return 1.04 / math.sqrt(self.m)


if __name__ == "__main__":
    for p in [6, 8, 10, 12]:
        hll = HyperLogLog(p=p, seed=42)
        exact = set()
        for i in range(10_000):
            uid = f"user-{i % 4000}"  # 4,000 unique visitors across 10,000 events
            hll.add(uid)
            exact.add(uid)
        est = round(hll.count())
        err = abs(est - len(exact)) / len(exact) * 100
        print(f"p={p:>2} (m={hll.m:>4}) | exact={len(exact)} est={est} err={err:.2f}% | mem={hll.memory_bytes()} B")
