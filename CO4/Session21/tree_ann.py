"""Session 21 – KD-trees and Ball-trees.
Module 4: Vector Search and High-Dimensional Similarity (CO4)

Implements exact k-NN using:
  - KDTree   : axis-aligned coordinate splits + branch-and-bound pruning
  - BallTree : hypersphere centroid/radius metric bounds + pruning
Demonstrates how high dimensionality weakens spatial pruning vs linear scan.
"""
from __future__ import annotations
import heapq
import math


def _sq_dist(a: list[float], b: list[float]) -> float:
    return sum((x - y) ** 2 for x, y in zip(a, b))


class _KDNode:
    __slots__ = ("pid", "vec", "axis", "left", "right")

    def __init__(self, pid: int, vec: list[float], axis: int, left=None, right=None):
        self.pid = pid
        self.vec = vec
        self.axis = axis
        self.left = left
        self.right = right


class KDTree:
    def __init__(self, points: list[tuple[int, list[float]]], leaf_size: int = 1):
        self.dim = len(points[0][1]) if points else 0
        self.nodes_visited = 0
        self.root = self._build(list(points), 0)

    def _build(self, pts: list[tuple[int, list[float]]], depth: int):
        if not pts:
            return None
        axis = depth % self.dim
        pts.sort(key=lambda p: p[1][axis])
        mid = len(pts) // 2
        return _KDNode(
            pts[mid][0], pts[mid][1], axis,
            self._build(pts[:mid], depth + 1),
            self._build(pts[mid + 1:], depth + 1),
        )

    def query(self, target: list[float], k: int = 5) -> tuple[list[tuple[int, float]], int]:
        self.nodes_visited = 0
        heap: list[tuple[float, int]] = []  # max-heap via negative sq_dist

        def search(node: _KDNode | None):
            if node is None:
                return
            self.nodes_visited += 1
            d2 = _sq_dist(target, node.vec)
            if len(heap) < k:
                heapq.heappush(heap, (-d2, node.pid))
            elif d2 < -heap[0][0]:
                heapq.heapreplace(heap, (-d2, node.pid))

            diff = target[node.axis] - node.vec[node.axis]
            near, far = (node.left, node.right) if diff <= 0 else (node.right, node.left)
            search(near)
            if len(heap) < k or (diff * diff) < -heap[0][0]:
                search(far)

        search(self.root)
        res = sorted(((pid, math.sqrt(-nd2)) for nd2, pid in heap), key=lambda x: (x[1], x[0]))
        return res, self.nodes_visited


class _BallNode:
    __slots__ = ("centroid", "radius", "points", "left", "right")

    def __init__(self, centroid: list[float], radius: float, points=None, left=None, right=None):
        self.centroid = centroid
        self.radius = radius
        self.points = points
        self.left = left
        self.right = right


class BallTree:
    def __init__(self, points: list[tuple[int, list[float]]], leaf_size: int = 8):
        self.leaf_size = leaf_size
        self.dim = len(points[0][1]) if points else 0
        self.points_examined = 0
        self.root = self._build(list(points))

    def _build(self, pts: list[tuple[int, list[float]]]):
        if not pts:
            return None
        centroid = [sum(p[1][d] for p in pts) / len(pts) for d in range(self.dim)]
        radius = max(math.sqrt(_sq_dist(centroid, p[1])) for p in pts)
        if len(pts) <= self.leaf_size:
            return _BallNode(centroid, radius, points=pts)

        # Pick dimension with maximum spread
        spreads = [max(p[1][d] for p in pts) - min(p[1][d] for p in pts) for d in range(self.dim)]
        axis = spreads.index(max(spreads))
        pts.sort(key=lambda p: p[1][axis])
        mid = len(pts) // 2
        return _BallNode(
            centroid, radius,
            left=self._build(pts[:mid]),
            right=self._build(pts[mid:]),
        )

    def query(self, target: list[float], k: int = 5) -> tuple[list[tuple[int, float]], int]:
        self.points_examined = 0
        heap: list[tuple[float, int]] = []  # max-heap via negative dist

        def search(node: _BallNode | None):
            if node is None:
                return
            dist_c = math.sqrt(_sq_dist(target, node.centroid))
            min_possible = max(0.0, dist_c - node.radius)
            if len(heap) == k and min_possible >= -heap[0][0]:
                return
            if node.points is not None:
                for pid, vec in node.points:
                    self.points_examined += 1
                    d = math.sqrt(_sq_dist(target, vec))
                    if len(heap) < k:
                        heapq.heappush(heap, (-d, pid))
                    elif d < -heap[0][0]:
                        heapq.heapreplace(heap, (-d, pid))
                return
            d_left = math.sqrt(_sq_dist(target, node.left.centroid))
            d_right = math.sqrt(_sq_dist(target, node.right.centroid))
            if d_left <= d_right:
                search(node.left)
                search(node.right)
            else:
                search(node.right)
                search(node.left)

        search(self.root)
        res = sorted(((pid, -nd) for nd, pid in heap), key=lambda x: (x[1], x[0]))
        return res, self.points_examined


if __name__ == "__main__":
    import random
    rng = random.Random(42)
    for dim in [3, 32]:
        pts = [(i, [rng.uniform(-1, 1) for _ in range(dim)]) for i in range(400)]
        q = [rng.uniform(-1, 1) for _ in range(dim)]
        kd = KDTree(pts)
        bt = BallTree(pts)
        kd_res, kd_vis = kd.query(q, 5)
        bt_res, bt_vis = bt.query(q, 5)
        assert [x[0] for x in kd_res] == [x[0] for x in bt_res]
        print(f"dim={dim:>2} | KD visited={kd_vis}/400 | Ball examined={bt_vis}/400 | exact match OK")
