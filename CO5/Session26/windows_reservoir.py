"""Session 26 – Sliding windows and reservoir sampling.
Module 5: Streaming and Online Algorithms (CO5)

Implements:
  - SlidingWindowCounter : Event-time sliding window [t - W + 1, t] with boundary & late-event policy
  - ReservoirSampler     : Vitter's Algorithm R unbiased fixed-size sample over stream prefix
"""
from __future__ import annotations
import random
from collections import Counter, deque


class SlidingWindowCounter:
    """Event-time sliding window of width W seconds (inclusive [now - W + 1, now]).
    Late events older than (watermark - window_size) are dropped under explicit late policy.
    """

    def __init__(self, window_size: int = 60):
        self.window_size = window_size
        self.events: deque[tuple[int, str]] = deque()
        self.counts: Counter[str] = Counter()
        self.max_ts = 0
        self.dropped_late = 0

    def add(self, ts: int, key: str) -> bool:
        if ts < self.max_ts - self.window_size + 1:
            self.dropped_late += 1
            return False
        if ts > self.max_ts:
            self.max_ts = ts
        self.events.append((ts, key))
        self.counts[key] += 1
        self._evict()
        return True

    def _evict(self) -> None:
        cutoff = self.max_ts - self.window_size + 1
        while self.events and self.events[0][0] < cutoff:
            _, old_key = self.events.popleft()
            self.counts[old_key] -= 1
            if self.counts[old_key] == 0:
                del self.counts[old_key]

    def query(self, key: str) -> int:
        self._evict()
        return self.counts.get(key, 0)

    def top(self, k: int = 5) -> list[tuple[str, int]]:
        self._evict()
        return self.counts.most_common(k)


class ReservoirSampler:
    """Algorithm R: maintains an unbiased uniform sample of size k over the entire stream seen so far."""

    def __init__(self, k: int = 20, seed: int = 42):
        self.k = k
        self.rng = random.Random(seed)
        self.reservoir: list = []
        self.seen = 0

    def add(self, item) -> None:
        self.seen += 1
        if len(self.reservoir) < self.k:
            self.reservoir.append(item)
        else:
            j = self.rng.randrange(self.seen)
            if j < self.k:
                self.reservoir[j] = item


if __name__ == "__main__":
    sw = SlidingWindowCounter(window_size=10)
    # Boundary test: ts=1..10 kept; at ts=11, ts=1 expires while ts=2 remains
    for ts in range(1, 12):
        sw.add(ts, "laptop")
    print(f"Window [2..11] count for 'laptop': {sw.query('laptop')} (expected 10)")
    assert sw.query("laptop") == 10

    # Uniformity check for ReservoirSampler
    freq = Counter()
    trials = 2000
    for s in range(trials):
        rs = ReservoirSampler(k=5, seed=s)
        for item in range(20):
            rs.add(item)
        for item in rs.reservoir:
            freq[item] += 1
    expected = trials * 5 / 20
    print(f"Reservoir inclusion avg={sum(freq.values())/20:.1f} (expected {expected:.1f}), "
          f"min={min(freq.values())}, max={max(freq.values())}")
