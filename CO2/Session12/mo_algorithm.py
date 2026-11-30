"""Session 12 – Offline query processing: Mo's algorithm + Block decomposition.
Used for range-distinct product-ID queries on the event log.

Mo's algorithm: O((n + q) * sqrt(n)) offline.
Block decomposition: O(n * sqrt(n)) preprocessing, O(sqrt(n)) per query.
"""
from __future__ import annotations
import math
from collections import defaultdict


# ══════════════════════════════════════════════════════
# MO'S ALGORITHM
# ══════════════════════════════════════════════════════

def mo_distinct(arr: list[int], queries: list[tuple[int, int]]) -> list[int]:
    """Count distinct elements in arr[l..r] for each (l,r) query.

    Returns answers in the same order as queries.
    Time: O((n + q) * sqrt(n)).
    """
    n = len(arr)
    block = max(1, int(math.isqrt(n)))
    q = len(queries)

    # Tag each query with its original index
    indexed = [(l, r, i) for i, (l, r) in enumerate(queries)]
    # Mo's ordering: sort by (block of l, r if even block else -r)
    indexed.sort(key=lambda x: (x[0]//block, x[1] if (x[0]//block)%2==0 else -x[1]))

    freq   = defaultdict(int)
    cur_distinct = 0
    cur_l, cur_r = 0, -1
    answers = [0] * q
    mo_moves = 0

    def add(pos):
        nonlocal cur_distinct
        freq[arr[pos]] += 1
        if freq[arr[pos]] == 1:
            cur_distinct += 1

    def remove(pos):
        nonlocal cur_distinct
        freq[arr[pos]] -= 1
        if freq[arr[pos]] == 0:
            cur_distinct -= 1

    for l, r, qi in indexed:
        while cur_r < r: cur_r += 1; add(cur_r);    mo_moves += 1
        while cur_l > l: cur_l -= 1; add(cur_l);    mo_moves += 1
        while cur_r > r: remove(cur_r); cur_r -= 1; mo_moves += 1
        while cur_l < l: remove(cur_l); cur_l += 1; mo_moves += 1
        answers[qi] = cur_distinct

    return answers, mo_moves


# ══════════════════════════════════════════════════════
# NAIVE (reference oracle)
# ══════════════════════════════════════════════════════

def naive_distinct(arr: list[int], queries: list[tuple[int, int]]) -> list[int]:
    """O(n) per query naive reference."""
    return [len(set(arr[l:r+1])) for l, r in queries], 0


# ══════════════════════════════════════════════════════
# BLOCK DECOMPOSITION (sorted blocks)
# ══════════════════════════════════════════════════════

class BlockDecomposition:
    """Pre-sort each block; answer range-distinct in O(block + blocks) per query."""

    def __init__(self, arr: list[int]):
        self.arr = arr
        self.n   = len(arr)
        self.B   = max(1, int(math.isqrt(self.n)))
        num_blocks = math.ceil(self.n / self.B)
        self.sorted_blocks = [
            sorted(arr[b*self.B : min((b+1)*self.B, self.n)])
            for b in range(num_blocks)
        ]

    def count_distinct(self, l: int, r: int) -> int:
        seen = set()
        bl, br = l // self.B, r // self.B
        if bl == br:
            for i in range(l, r+1): seen.add(self.arr[i])
        else:
            for i in range(l, (bl+1)*self.B):   seen.add(self.arr[i])
            for b in range(bl+1, br):
                for v in self.sorted_blocks[b]: seen.add(v)
            for i in range(br*self.B, r+1):     seen.add(self.arr[i])
        return len(seen)


if __name__ == "__main__":
    import random
    rng = random.Random(42)

    # Simulate a view-event log: product IDs
    n = 50
    event_log = [rng.randint(1, 10) for _ in range(n)]   # 10 distinct products

    queries = [(rng.randint(0, n-10), 0) for _ in range(10)]
    queries = [(l, l + rng.randint(5, 15)) for l, _ in queries]
    queries = [(l, min(r, n-1)) for l, r in queries]

    print("=== Mo's Algorithm – Range Distinct Queries ===\n")
    mo_ans, mo_moves  = mo_distinct(event_log, queries)
    nv_ans, _         = naive_distinct(event_log, queries)
    bd                = BlockDecomposition(event_log)
    bd_ans            = [bd.count_distinct(l,r) for l,r in queries]

    print(f"{'Query':<15} {'Naive':>6} {'Mo':>6} {'Block':>6} {'Match'}")
    for i, (l, r) in enumerate(queries):
        match = "✓" if mo_ans[i]==nv_ans[i]==bd_ans[i] else "✗"
        print(f"[{l:>2},{r:>2}]        {nv_ans[i]:>6} {mo_ans[i]:>6} {bd_ans[i]:>6}   {match}")
    print(f"\nMo moves: {mo_moves}  (naive would do ≈ {sum(r-l+1 for l,r in queries)} element accesses)")
