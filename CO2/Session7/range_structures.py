"""Session 7 – Range queries and lazy updates.
Implements:
  1. Fenwick (Binary Indexed) Tree – point update / prefix-range sum
  2. Lazy Segment Tree – range add / range sum

Both used for daily-sales analytics on the marketplace.

COUNTED: operations (exact).
"""

# ══════════════════════════════════════════════════════
# 1. FENWICK TREE (Binary Indexed Tree)
# ══════════════════════════════════════════════════════

class FenwickTree:
    """1-indexed BIT supporting point update and prefix sum.

    Time: O(log n) per update and query.
    Space: O(n).
    """

    def __init__(self, n: int):
        self.n = n
        self._tree = [0] * (n + 1)
        self.update_ops = 0
        self.query_ops  = 0

    def update(self, i: int, delta: int) -> None:
        """Add delta to position i (1-indexed)."""
        while i <= self.n:
            self._tree[i] += delta
            self.update_ops += 1
            i += i & (-i)

    def prefix_sum(self, i: int) -> int:
        """Sum of positions 1..i."""
        s = 0
        while i > 0:
            s += self._tree[i]
            self.query_ops += 1
            i -= i & (-i)
        return s

    def range_sum(self, l: int, r: int) -> int:
        """Sum of positions l..r (1-indexed, inclusive)."""
        if l > r:
            return 0
        return self.prefix_sum(r) - self.prefix_sum(l - 1)

    def build(self, arr: list) -> None:
        """Build from a 0-indexed array in O(n log n)."""
        for i, v in enumerate(arr, 1):
            self.update(i, v)


# ══════════════════════════════════════════════════════
# 2. LAZY SEGMENT TREE
# ══════════════════════════════════════════════════════

class LazySegTree:
    """Segment tree with lazy propagation.
    Supports: range-add and range-sum queries.

    Time: O(log n) per operation.
    Space: O(n).
    """

    def __init__(self, arr: list):
        self.n = len(arr)
        self._tree = [0] * (4 * self.n)
        self._lazy = [0] * (4 * self.n)
        self.update_ops = 0
        self.query_ops  = 0
        if arr:
            self._build(arr, 1, 0, self.n - 1)

    def _build(self, arr, node, start, end):
        if start == end:
            self._tree[node] = arr[start]
        else:
            mid = (start + end) // 2
            self._build(arr, 2*node,   start,   mid)
            self._build(arr, 2*node+1, mid+1,   end)
            self._tree[node] = self._tree[2*node] + self._tree[2*node+1]

    def _push_down(self, node, start, end):
        if self._lazy[node]:
            mid = (start + end) // 2
            left, right = 2*node, 2*node+1
            self._tree[left]  += self._lazy[node] * (mid - start + 1)
            self._tree[right] += self._lazy[node] * (end - mid)
            self._lazy[left]  += self._lazy[node]
            self._lazy[right] += self._lazy[node]
            self._lazy[node]   = 0

    def range_add(self, l: int, r: int, val: int,
                  node=1, start=None, end=None) -> None:
        """Add val to every element in [l, r] (0-indexed)."""
        if start is None: start, end = 0, self.n - 1
        self.update_ops += 1
        if r < start or end < l:
            return
        if l <= start and end <= r:
            self._tree[node] += val * (end - start + 1)
            self._lazy[node] += val
            return
        self._push_down(node, start, end)
        mid = (start + end) // 2
        self.range_add(l, r, val, 2*node,   start,   mid)
        self.range_add(l, r, val, 2*node+1, mid+1,   end)
        self._tree[node] = self._tree[2*node] + self._tree[2*node+1]

    def range_sum(self, l: int, r: int,
                  node=1, start=None, end=None) -> int:
        """Sum of elements in [l, r] (0-indexed)."""
        if start is None: start, end = 0, self.n - 1
        self.query_ops += 1
        if r < start or end < l:
            return 0
        if l <= start and end <= r:
            return self._tree[node]
        self._push_down(node, start, end)
        mid = (start + end) // 2
        return (self.range_sum(l, r, 2*node,   start, mid) +
                self.range_sum(l, r, 2*node+1, mid+1, end))


if __name__ == "__main__":
    # Daily sales totals (10 days)
    sales = [5, 3, 7, 2, 6, 4, 8, 1, 9, 2]
    print("=== Fenwick Tree – Daily Sales ===")
    fw = FenwickTree(len(sales))
    fw.build(sales)
    print(f"Sales day 3–9: {fw.range_sum(3, 9)}")
    print(f"Sales day 1–5: {fw.range_sum(1, 5)}")
    fw.update(4, 10)   # day 4 restocked: +10 sales
    print(f"After +10 on day 4, day 3–9: {fw.range_sum(3, 9)}")
    print(f"Ops → updates: {fw.update_ops}, queries: {fw.query_ops}\n")

    print("=== Lazy Segment Tree – Inventory Batch Update ===")
    stock = [10, 20, 15, 30, 25, 18, 12, 22, 8, 16]
    lst = LazySegTree(stock)
    print(f"Total stock [0,9]: {lst.range_sum(0, 9)}")
    lst.range_add(2, 5, -3)   # reduce stock items 2–5 by 3
    print(f"After -3 on [2,5], total: {lst.range_sum(0, 9)}")
    print(f"Stock in [2,5]: {lst.range_sum(2, 5)}")
    print(f"Ops → updates: {lst.update_ops}, queries: {lst.query_ops}")
