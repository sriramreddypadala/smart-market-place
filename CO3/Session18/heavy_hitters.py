"""Session 18 – Heavy hitters and M3 approximation review.
Module 3: Probabilistic Data Structures (CO3)

Implements:
  - MisraGries  : Deterministic bounded-memory frequent items (k-1 counters)
  - SpaceSaving : Bounded-memory heavy hitters with error tracking per counter
"""
from __future__ import annotations
from collections import Counter


class MisraGries:
    """Misra-Gries summary with at most (k - 1) counters.
    Guarantee (deterministic): any item with freq > N / k is guaranteed to be retained.
    Estimated frequency satisfies: true_freq - N/k <= est <= true_freq.
    """

    def __init__(self, k: int = 10):
        if k < 2:
            raise ValueError("k must be >= 2")
        self.k = k
        self.counters: dict[str, int] = {}
        self.n = 0

    def update(self, item: str, count: int = 1) -> None:
        for _ in range(count):
            self.n += 1
            if item in self.counters:
                self.counters[item] += 1
            elif len(self.counters) < self.k - 1:
                self.counters[item] = 1
            else:
                to_del = []
                for key in self.counters:
                    self.counters[key] -= 1
                    if self.counters[key] == 0:
                        to_del.append(key)
                for key in to_del:
                    del self.counters[key]

    def top(self, m: int | None = None) -> list[tuple[str, int]]:
        ranked = sorted(self.counters.items(), key=lambda x: (-x[1], x[0]))
        return ranked[:m] if m else ranked

    def memory_slots(self) -> int:
        return self.k - 1


class SpaceSaving:
    """Space-Saving heavy-hitters summary with k bounded counters + overestimation bounds.
    Guarantee (deterministic): true_freq <= est_count <= true_freq + N/k;
    every item with freq > N/k is retained.
    """

    def __init__(self, k: int = 10):
        if k < 2:
            raise ValueError("k must be >= 2")
        self.k = k
        self.counts: dict[str, int] = {}
        self.errors: dict[str, int] = {}
        self.n = 0

    def update(self, item: str, count: int = 1) -> None:
        self.n += count
        if item in self.counts:
            self.counts[item] += count
        elif len(self.counts) < self.k:
            self.counts[item] = count
            self.errors[item] = 0
        else:
            min_item = min(self.counts, key=lambda x: self.counts[x])
            min_val = self.counts.pop(min_item)
            self.errors.pop(min_item)
            self.counts[item] = min_val + count
            self.errors[item] = min_val

    def top(self, m: int | None = None) -> list[tuple[str, int, int]]:
        ranked = sorted(
            ((k, c, self.errors[k]) for k, c in self.counts.items()),
            key=lambda x: (-x[1], x[0]),
        )
        return ranked[:m] if m else ranked

    def memory_slots(self) -> int:
        return self.k


if __name__ == "__main__":
    stream = ["Laptop-1"] * 400 + ["Laptop-4"] * 250 + ["Phone-2"] * 120 + [f"Tail-{i}" for i in range(230)]
    exact = Counter(stream)
    mg = MisraGries(k=6)
    ss = SpaceSaving(k=6)
    for x in stream:
        mg.update(x)
        ss.update(x)
    print("Exact top 3:", exact.most_common(3))
    print("Misra-Gries:", mg.top(3))
    print("Space-Saving:", ss.top(3))
