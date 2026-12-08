"""Session 13 – Bloom filters for catalogue membership.
Module 3: Probabilistic Data Structures (CO3)

Implements:
  1. BloomFilter        : Optimal m, k sizing; standard insert / contains
  2. ScalableBloomFilter: Grows by adding tighter-FPR slices when capacity fills
  3. CountingBloomFilter: 4-bit/integer counters supporting safe deletion
  4. CuckooFilter       : 2-choice fingerprint table with eviction & safe deletion

Demonstrates why untracked deletion on an ordinary Bloom filter causes false negatives.
"""
from __future__ import annotations
import hashlib
import math
import random


def _hashes(item: str, k: int, m: int, seed: int = 0) -> list[int]:
    """Double hashing h_i(x) = (h1(x) + i * h2(x)) % m using SHA-256."""
    digest = hashlib.sha256(f"{seed}:{item}".encode("utf-8")).digest()
    h1 = int.from_bytes(digest[:8], "big")
    h2 = int.from_bytes(digest[8:16], "big") | 1  # ensure odd for good coverage
    return [(h1 + i * h2) % m for i in range(k)]


class BloomFilter:
    """Standard Bloom filter sized from expected items n and target FPR p."""

    def __init__(self, expected_items: int, false_positive_rate: float = 0.01, seed: int = 42):
        if expected_items < 1 or not (0 < false_positive_rate < 1):
            raise ValueError("Invalid BloomFilter parameters")
        self.n_expected = expected_items
        self.target_fpr = false_positive_rate
        self.seed = seed
        self.m = max(8, math.ceil(-(expected_items * math.log(false_positive_rate)) / (math.log(2) ** 2)))
        self.k = max(1, round((self.m / expected_items) * math.log(2)))
        self._bits = bytearray((self.m + 7) // 8)
        self.items_inserted = 0

    def _set_bit(self, pos: int) -> None:
        self._bits[pos >> 3] |= 1 << (pos & 7)

    def _get_bit(self, pos: int) -> int:
        return (self._bits[pos >> 3] >> (pos & 7)) & 1

    def add(self, item: str) -> None:
        for pos in _hashes(str(item), self.k, self.m, self.seed):
            self._set_bit(pos)
        self.items_inserted += 1

    def __contains__(self, item: str) -> bool:
        return all(self._get_bit(pos) for pos in _hashes(str(item), self.k, self.m, self.seed))

    def unsafe_delete(self, item: str) -> None:
        """Deliberately demonstrates why clearing bits in a standard Bloom filter is UNSAFE."""
        for pos in _hashes(str(item), self.k, self.m, self.seed):
            self._bits[pos >> 3] &= ~(1 << (pos & 7))

    def memory_bytes(self) -> int:
        return len(self._bits)

    def theoretical_fpr(self) -> float:
        return (1.0 - math.exp(-self.k * self.items_inserted / self.m)) ** self.k


class ScalableBloomFilter:
    """Scalable Bloom filter that adds slices with tightening error ratios."""

    def __init__(self, initial_capacity: int = 100, initial_fpr: float = 0.01,
                 growth_factor: int = 2, tightening_ratio: float = 0.5):
        self.growth_factor = growth_factor
        self.tightening_ratio = tightening_ratio
        self.slices: list[BloomFilter] = [BloomFilter(initial_capacity, initial_fpr, seed=101)]
        self.slice_counts: list[int] = [0]

    def add(self, item: str) -> None:
        if item in self:
            return
        idx = len(self.slices) - 1
        if self.slice_counts[idx] >= self.slices[idx].n_expected:
            new_cap = self.slices[idx].n_expected * self.growth_factor
            new_fpr = self.slices[idx].target_fpr * self.tightening_ratio
            self.slices.append(BloomFilter(new_cap, max(1e-6, new_fpr), seed=101 + len(self.slices)))
            self.slice_counts.append(0)
            idx += 1
        self.slices[idx].add(item)
        self.slice_counts[idx] += 1

    def __contains__(self, item: str) -> bool:
        return any(item in s for s in self.slices)

    def memory_bytes(self) -> int:
        return sum(s.memory_bytes() for s in self.slices)


class CountingBloomFilter:
    """Counting Bloom filter allowing safe additions and deletions."""

    def __init__(self, expected_items: int, false_positive_rate: float = 0.01, seed: int = 7):
        self.m = max(8, math.ceil(-(expected_items * math.log(false_positive_rate)) / (math.log(2) ** 2)))
        self.k = max(1, round((self.m / expected_items) * math.log(2)))
        self.seed = seed
        self._counts = [0] * self.m

    def add(self, item: str) -> None:
        for pos in _hashes(str(item), self.k, self.m, self.seed):
            self._counts[pos] += 1

    def delete(self, item: str) -> bool:
        if item not in self:
            return False
        for pos in _hashes(str(item), self.k, self.m, self.seed):
            if self._counts[pos] > 0:
                self._counts[pos] -= 1
        return True

    def __contains__(self, item: str) -> bool:
        return all(self._counts[pos] > 0 for pos in _hashes(str(item), self.k, self.m, self.seed))

    def memory_bytes(self) -> int:
        # 4-bit counter equivalent sizing for comparison
        return (self.m + 1) // 2


class CuckooFilter:
    """Compact Cuckoo Filter using 2 candidate buckets and fingerprint relocation."""

    def __init__(self, capacity: int = 1024, bucket_size: int = 4,
                 fp_bits: int = 12, max_kicks: int = 200, seed: int = 42):
        num_buckets = 1
        while num_buckets * bucket_size < capacity:
            num_buckets <<= 1
        self.num_buckets = max(4, num_buckets)
        self.bucket_size = bucket_size
        self.fp_bits = fp_bits
        self.fp_mask = (1 << fp_bits) - 1
        self.max_kicks = max_kicks
        self._rng = random.Random(seed)
        self._buckets: list[list[int]] = [[] for _ in range(self.num_buckets)]
        self.relocations = 0
        self.items_inserted = 0

    def _fingerprint(self, item: str) -> int:
        d = hashlib.sha256(f"fp:{item}".encode("utf-8")).digest()
        fp = int.from_bytes(d[:4], "big") & self.fp_mask
        return fp if fp != 0 else 1

    def _index_hash(self, item_or_fp: str | int) -> int:
        d = hashlib.sha256(f"idx:{item_or_fp}".encode("utf-8")).digest()
        return int.from_bytes(d[:8], "big") % self.num_buckets

    def _alt_index(self, i1: int, fp: int) -> int:
        return (i1 ^ self._index_hash(fp)) % self.num_buckets

    def add(self, item: str) -> bool:
        fp = self._fingerprint(str(item))
        i1 = self._index_hash(str(item))
        i2 = self._alt_index(i1, fp)
        for idx in (i1, i2):
            if len(self._buckets[idx]) < self.bucket_size:
                self._buckets[idx].append(fp)
                self.items_inserted += 1
                return True
        cur = self._rng.choice((i1, i2))
        for _ in range(self.max_kicks):
            slot = self._rng.randrange(len(self._buckets[cur]))
            fp, self._buckets[cur][slot] = self._buckets[cur][slot], fp
            self.relocations += 1
            cur = self._alt_index(cur, fp)
            if len(self._buckets[cur]) < self.bucket_size:
                self._buckets[cur].append(fp)
                self.items_inserted += 1
                return True
        return False

    def __contains__(self, item: str) -> bool:
        fp = self._fingerprint(str(item))
        i1 = self._index_hash(str(item))
        i2 = self._alt_index(i1, fp)
        return fp in self._buckets[i1] or fp in self._buckets[i2]

    def delete(self, item: str) -> bool:
        fp = self._fingerprint(str(item))
        i1 = self._index_hash(str(item))
        i2 = self._alt_index(i1, fp)
        for idx in (i1, i2):
            if fp in self._buckets[idx]:
                self._buckets[idx].remove(fp)
                self.items_inserted -= 1
                return True
        return False

    def memory_bytes(self) -> int:
        return math.ceil((self.num_buckets * self.bucket_size * self.fp_bits) / 8)


if __name__ == "__main__":
    bf = BloomFilter(1000, 0.01)
    for pid in range(1, 1001):
        bf.add(f"SKU-{pid}")
    assert all(f"SKU-{pid}" in bf for pid in range(1, 1001))
    fps = sum(1 for pid in range(10001, 12001) if f"SKU-{pid}" in bf)
    print(f"BloomFilter m={bf.m} bits, k={bf.k}, mem={bf.memory_bytes()} B | "
          f"observed FPR={fps/2000:.4f} vs theoretical={bf.theoretical_fpr():.4f}")

    # Demonstrate unsafe delete vs CountingBloomFilter vs CuckooFilter
    cbf = CountingBloomFilter(100, 0.01)
    cf = CuckooFilter(128)
    for x in ["SKU-A", "SKU-B", "SKU-C"]:
        cbf.add(x)
        cf.add(x)
    cbf.delete("SKU-B")
    cf.delete("SKU-B")
    print(f"After deleting SKU-B: in CountingBF={('SKU-B' in cbf)}, in Cuckoo={('SKU-B' in cf)}, "
          f"SKU-A still present={('SKU-A' in cbf and 'SKU-A' in cf)}")
