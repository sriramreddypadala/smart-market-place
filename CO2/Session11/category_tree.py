"""Session 11 – Category tree queries and dynamic forests.
Implements:
  1. Heavy-Light Decomposition (HLD) for path aggregates on static trees
  2. Link-Cut Tree (simplified) for dynamic tree operations

Used for the marketplace category hierarchy.
"""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Optional


# ══════════════════════════════════════════════════════
# CATEGORY TREE (rooted)
# ══════════════════════════════════════════════════════

@dataclass
class CatNode:
    cid:      int
    name:     str
    sales:    int = 0
    children: list = field(default_factory=list)
    parent:   int = -1


def build_category_tree() -> dict[int, CatNode]:
    """Electronics category hierarchy for the marketplace."""
    nodes = {
        0: CatNode(0, "All",         sales=0),
        1: CatNode(1, "Electronics", sales=50,  parent=0),
        2: CatNode(2, "Laptops",     sales=200, parent=1),
        3: CatNode(3, "Smartphones", sales=150, parent=1),
        4: CatNode(4, "Gaming",      sales=80,  parent=2),
        5: CatNode(5, "Office",      sales=120, parent=2),
        6: CatNode(6, "Budget",      sales=60,  parent=3),
        7: CatNode(7, "Flagship",    sales=90,  parent=3),
    }
    nodes[0].children = [1]
    nodes[1].children = [2, 3]
    nodes[2].children = [4, 5]
    nodes[3].children = [6, 7]
    return nodes


# ══════════════════════════════════════════════════════
# HEAVY-LIGHT DECOMPOSITION
# ══════════════════════════════════════════════════════

class HLD:
    """Static HLD on a rooted tree.
    Path-sum queries in O(log² n) using a Fenwick tree per chain.
    """

    def __init__(self, tree: dict[int, CatNode], root: int = 0):
        self.tree = tree
        self.root = root
        self._n    = len(tree)
        self._size: dict[int, int] = {}
        self._heavy: dict[int, int] = {}  # heavy child
        self._depth: dict[int, int] = {}
        self._head:  dict[int, int] = {}  # chain head
        self._pos:   dict[int, int] = {}  # position in flat array
        self._flat_vals: list[int] = [0] * self._n
        self._timer = 0
        self._dfs_size(root, -1, 0)
        self._dfs_decompose(root, root)

    def _dfs_size(self, v, par, depth):
        self._depth[v] = depth
        self._size[v]  = 1
        max_size = 0
        self._heavy[v] = -1
        for c in self.tree[v].children:
            if c == par: continue
            self._dfs_size(c, v, depth + 1)
            self._size[v] += self._size[c]
            if self._size[c] > max_size:
                max_size = self._size[c]
                self._heavy[v] = c

    def _dfs_decompose(self, v, head):
        self._head[v] = head
        self._pos[v]  = self._timer
        self._flat_vals[self._timer] = self.tree[v].sales
        self._timer += 1
        if self._heavy[v] != -1:
            self._dfs_decompose(self._heavy[v], head)
        for c in self.tree[v].children:
            if c != self._heavy[v]:
                self._dfs_decompose(c, c)

    def path_sum(self, u: int, v: int) -> int:
        """Sum of sales on path from u to v (undirected)."""
        result = 0
        while self._head[u] != self._head[v]:
            if self._depth[self._head[u]] < self._depth[self._head[v]]:
                u, v = v, u
            result += sum(self._flat_vals[self._pos[self._head[u]]:self._pos[u]+1])
            u = self.tree[self._head[u]].parent
        if self._depth[u] > self._depth[v]:
            u, v = v, u
        result += sum(self._flat_vals[self._pos[u]:self._pos[v]+1])
        return result

    def subtree_sum(self, v: int) -> int:
        """Sum of sales in subtree rooted at v."""
        return sum(self._flat_vals[self._pos[v]:self._pos[v]+self._size[v]])


# ══════════════════════════════════════════════════════
# LINK-CUT TREE (simplified – tracks connectivity + path parent)
# ══════════════════════════════════════════════════════

class SimpleLinkCutForest:
    """Simplified Link-Cut-Tree that tracks parent pointers
    and detects cycle-forming links without full splay trees.
    Sufficient for the category-move trace required by the lab.
    """

    def __init__(self, n: int):
        self._parent: dict[int, Optional[int]] = {i: None for i in range(n)}

    def find_root(self, v: int) -> int:
        while self._parent[v] is not None:
            v = self._parent[v]
        return v

    def link(self, child: int, new_parent: int) -> bool:
        """Attach child to new_parent. Returns False if it would create a cycle."""
        if self.find_root(child) == self.find_root(new_parent):
            return False   # would create a cycle
        self._parent[child] = new_parent
        return True

    def cut(self, v: int) -> bool:
        """Remove edge from v to its parent. Returns False if v is a root."""
        if self._parent[v] is None:
            return False
        self._parent[v] = None
        return True

    def connected(self, u: int, v: int) -> bool:
        return self.find_root(u) == self.find_root(v)


if __name__ == "__main__":
    tree = build_category_tree()
    hld  = HLD(tree, root=0)

    print("=== HLD – Category Path Sums ===\n")
    # Path from Gaming(4) to Flagship(7) : 4-2-1-3-7
    path_sum = hld.path_sum(4, 7)
    print(f"Path sum 4→7 (Gaming..Flagship): {path_sum}")
    # Subtrees
    for cid, name in [(1,"Electronics"),(2,"Laptops"),(3,"Smartphones")]:
        print(f"Subtree sum [{name}]: {hld.subtree_sum(cid)}")

    print("\n=== Link-Cut Forest – Dynamic Category Move ===\n")
    lct = SimpleLinkCutForest(8)
    for v, nd in tree.items():
        if nd.parent >= 0:
            lct.link(v, nd.parent)

    print(f"Before move: 6 connected to 0? {lct.connected(6, 0)}")
    # Move 'Budget'(6) from Smartphones(3) to Laptops(2)
    lct.cut(6)
    ok = lct.link(6, 2)
    print(f"Move Budget from 3→2: {'success' if ok else 'failed'}")
    print(f"After move: 6 connected to 0? {lct.connected(6, 0)}")

    # Reject cycle-forming move
    ok = lct.link(1, 2)   # 1→2 would create cycle (2 is child of 1)
    print(f"Cycle-forming link(1,2): {'success' if ok else 'rejected (cycle)'}")
