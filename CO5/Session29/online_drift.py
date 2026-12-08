"""Session 29 – Online decisions and concept drift.
Module 5: Streaming and Online Algorithms (CO5)

Implements:
  - LRUCache       : Online paging / query cache with hit/miss/fault tracking
  - offline_opt    : Belady's MIN offline optimal paging oracle (competitive analysis)
  - DriftDetector  : Windowed relative-shift detector reporting detection delay & false alarms
"""
from __future__ import annotations
from collections import OrderedDict, deque


class LRUCache:
    def __init__(self, capacity: int):
        self.capacity = capacity
        self.cache: OrderedDict[str, object] = OrderedDict()
        self.hits = 0
        self.faults = 0

    def access(self, key: str) -> bool:
        if key in self.cache:
            self.cache.move_to_end(key)
            self.hits += 1
            return True
        self.faults += 1
        if len(self.cache) >= self.capacity:
            self.cache.popitem(last=False)
        self.cache[key] = True
        return False


def offline_opt_faults(sequence: list[str], capacity: int) -> int:
    """Belady's MIN offline optimal paging algorithm (evicts page used farthest in future)."""
    cache: set[str] = set()
    faults = 0
    for idx, key in enumerate(sequence):
        if key in cache:
            continue
        faults += 1
        if len(cache) < capacity:
            cache.add(key)
        else:
            # Find cached key whose next occurrence is farthest (or never)
            farthest_key = None
            farthest_pos = -1
            for ck in cache:
                try:
                    pos = sequence.index(ck, idx + 1)
                except ValueError:
                    farthest_key = ck
                    break
                if pos > farthest_pos:
                    farthest_pos = pos
                    farthest_key = ck
            cache.remove(farthest_key)
            cache.add(key)
    return faults


class DriftDetector:
    """Compares recent window share of a baseline category against an alarm threshold."""

    def __init__(self, target_label: str = "Laptop", window: int = 50, threshold_drop: float = 0.25):
        self.target_label = target_label
        self.window = window
        self.threshold_drop = threshold_drop
        self.buf: deque[str] = deque(maxlen=window)
        self.baseline_share: float | None = None
        self.alarms: list[int] = []

    def update(self, step: int, label: str) -> bool:
        self.buf.append(label)
        if len(self.buf) < self.window:
            return False
        share = sum(1 for x in self.buf if x == self.target_label) / self.window
        if self.baseline_share is None:
            self.baseline_share = share
            return False
        if self.baseline_share - share >= self.threshold_drop:
            self.alarms.append(step)
            return True
        return False


if __name__ == "__main__":
    seq = ["A", "B", "C", "D", "A", "B", "E", "A", "B", "C", "D", "E"]
    lru = LRUCache(capacity=3)
    for k in seq:
        lru.access(k)
    opt = offline_opt_faults(seq, capacity=3)
    print(f"Paging trace (cap=3): LRU faults={lru.faults}, OPT faults={opt}, "
          f"competitive ratio={lru.faults/opt:.2f} <= k=3")
