"""Session 8 – Persistent catalogue snapshots.
Implements path-copying persistent BST so historical versions
of the catalogue can be queried without mutation.

Supports: insert, search, and version-history queries.
"""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Optional


@dataclass(frozen=True)
class _Node:
    key:   int
    value: object
    left:  Optional["_Node"] = field(default=None, repr=False)
    right: Optional["_Node"] = field(default=None, repr=False)


class PersistentBST:
    """Path-copying persistent BST.

    Every insert/update returns a *new root* pointing to new nodes
    only along the modified path; unchanged subtrees are shared.
    """

    def __init__(self):
        self._roots: list[Optional[_Node]] = [None]  # roots[0] = empty V0
        self.node_count = 0   # total nodes created (shared + new)

    # ── version access ────────────────────────────────────────────────────────

    @property
    def version(self) -> int:
        return len(self._roots) - 1

    def root_at(self, v: int) -> Optional[_Node]:
        if v < 0 or v > self.version:
            raise IndexError(f"version {v} does not exist (latest={self.version})")
        return self._roots[v]

    # ── insert / update ───────────────────────────────────────────────────────

    def insert(self, key: int, value: object) -> int:
        """Insert or update key→value; returns new version number."""
        new_root = self._insert(self._roots[-1], key, value)
        self._roots.append(new_root)
        return self.version

    def _insert(self, node: Optional[_Node], key: int, value: object) -> _Node:
        self.node_count += 1
        if node is None:
            return _Node(key, value)
        if key < node.key:
            return _Node(node.key, node.value,
                         left=self._insert(node.left, key, value),
                         right=node.right)
        if key > node.key:
            return _Node(node.key, node.value,
                         left=node.left,
                         right=self._insert(node.right, key, value))
        # key == node.key → update value only (new node, same children)
        return _Node(key, value, left=node.left, right=node.right)

    # ── query ─────────────────────────────────────────────────────────────────

    def search(self, key: int, version: int = -1) -> Optional[object]:
        """Search for key in a specific version (-1 = latest)."""
        v = self.version if version < 0 else version
        node = self.root_at(v)
        while node:
            if key == node.key:   return node.value
            if key < node.key:    node = node.left
            else:                 node = node.right
        return None

    def to_sorted_list(self, version: int = -1) -> list:
        """In-order traversal of a version → sorted key-value pairs."""
        v = self.version if version < 0 else version
        result = []
        self._inorder(self.root_at(v), result)
        return result

    def _inorder(self, node, result):
        if node is None: return
        self._inorder(node.left,  result)
        result.append((node.key, node.value))
        self._inorder(node.right, result)

    # ── memory analysis ───────────────────────────────────────────────────────

    def memory_report(self) -> dict:
        """Count unique nodes actually reachable from each version."""
        def collect(node, seen):
            if node is None or id(node) in seen: return
            seen.add(id(node))
            collect(node.left, seen); collect(node.right, seen)

        total_seen = set()
        per_version = []
        for v, root in enumerate(self._roots):
            vs = set(); collect(root, vs)
            per_version.append(len(vs))
            total_seen |= vs
        full_copy_nodes = sum(per_version)
        return {
            "versions": self.version + 1,
            "unique_nodes": len(total_seen),
            "total_nodes_created": self.node_count,
            "full_copy_nodes": full_copy_nodes,
            "sharing_ratio": round(1 - len(total_seen)/max(full_copy_nodes,1), 3),
            "nodes_per_version": per_version,
        }


if __name__ == "__main__":
    pbt = PersistentBST()

    # Build a versioned stock catalogue
    # V0 = empty
    v1 = pbt.insert(1, {"name":"AeroBook 14","stock":10,"price":45000})
    v2 = pbt.insert(4, {"name":"StudyMate 15","stock":3,"price":55000})
    v3 = pbt.insert(1, {"name":"AeroBook 14","stock":5,"price":45000})  # stock update

    print("=== Persistent BST – Catalogue Versions ===\n")
    for v in range(pbt.version + 1):
        items = pbt.to_sorted_list(v)
        print(f"V{v}: {[(k, val['stock']) for k, val in items]}")

    print(f"\nSearch key=1 at V1: stock={pbt.search(1, version=v1)['stock']}")  # 10
    print(f"Search key=1 at V3: stock={pbt.search(1, version=v3)['stock']}")  # 5
    print(f"Search key=1 at V2: stock={pbt.search(1, version=v2)['stock']}")  # 10 (unchanged)

    mr = pbt.memory_report()
    print(f"\nMemory: {mr['unique_nodes']} unique nodes shared across "
          f"{mr['versions']} versions (sharing ratio={mr['sharing_ratio']})")
