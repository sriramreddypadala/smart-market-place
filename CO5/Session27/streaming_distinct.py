"""Session 27 – Distinct counting in continuous streams.
Module 5: Streaming and Online Algorithms (CO5)

Implements:
  - FlajoletMartin       : Classic single-register / multi-hash max-trailing-zero estimator
  - WindowedBucketedHLL  : Time-bucketed HyperLogLog sketches supporting valid window expiry
                           and partition merging without invalid HLL subtraction.
"""
from __future__ import annotations
import hashlib
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "CO3" / "Session14"))
from hyperloglog import HyperLogLog


class FlajoletMartin:
    """Flajolet-Martin estimator averaged across groups of independent hash functions."""

    def __init__(self, num_hashes: int = 32, seed: int = 42):
        self.num_hashes = num_hashes
        self.seed = seed
        self.max_zeros = [0] * num_hashes

    def add(self, item: str) -> None:
        for i in range(self.num_hashes):
            d = hashlib.sha256(f"{self.seed}:{i}:{item}".encode("utf-8")).digest()
            h = int.from_bytes(d[:4], "big")
            tz = (h & -h).bit_length() - 1 if h != 0 else 32
            if tz > self.max_zeros[i]:
                self.max_zeros[i] = tz

    def count(self) -> float:
        # Median of group means (standard FM+ boosting)
        group_size = 4
        means = []
        for g in range(0, self.num_hashes, group_size):
            grp = self.max_zeros[g:g + group_size]
            avg_r = sum(grp) / len(grp)
            means.append((2.0 ** avg_r) / 0.77351)
        means.sort()
        return means[len(means) // 2]


class WindowedBucketedHLL:
    """Time-bucketed HLL for sliding-window distinct visitor counts without invalid subtraction."""

    def __init__(self, window_sec: int = 60, bucket_sec: int = 10, p: int = 9, seed: int = 42):
        self.window_sec = window_sec
        self.bucket_sec = bucket_sec
        self.p = p
        self.seed = seed
        self.buckets: dict[int, HyperLogLog] = {}
        self.max_ts = 0

    def add(self, ts: int, visitor_id: str) -> None:
        if ts > self.max_ts:
            self.max_ts = ts
        b_id = ts // self.bucket_sec
        if b_id not in self.buckets:
            self.buckets[b_id] = HyperLogLog(p=self.p, seed=self.seed)
        self.buckets[b_id].add(visitor_id)
        self._expire()

    def _expire(self) -> None:
        min_bucket = (self.max_ts - self.window_sec + 1) // self.bucket_sec
        expired = [b for b in self.buckets if b < min_bucket]
        for b in expired:
            del self.buckets[b]

    def count_recent(self) -> float:
        self._expire()
        if not self.buckets:
            return 0.0
        merged = HyperLogLog(p=self.p, seed=self.seed)
        for hll in self.buckets.values():
            merged = merged.merge(hll)
        return merged.count()


if __name__ == "__main__":
    whll = WindowedBucketedHLL(window_sec=60, bucket_sec=10, p=10)
    exact_window = set()
    for ts in range(1, 121):
        uid = f"u-{ts % 45}"
        whll.add(ts, uid)
        if ts >= 61:
            exact_window.add(uid)
    print(f"Window [61..120] exact={len(exact_window)}, bucketed_HLL={whll.count_recent():.1f}")
