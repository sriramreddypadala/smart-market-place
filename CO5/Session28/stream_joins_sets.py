"""Session 28 – Frequency summaries, joins and set operations.
Module 5: Streaming and Online Algorithms (CO5)

Implements:
  - Sketch inner-product join-size estimate via Count-Min Sketch
  - Set Jaccard & intersection estimation via MinHash
  - Compatible HLL union cardinality (without invalid register subtraction!)
"""
from __future__ import annotations
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "CO3" / "Session14"))
sys.path.insert(0, str(ROOT / "CO3" / "Session15"))
sys.path.insert(0, str(ROOT / "CO3" / "Session17"))

from hyperloglog import HyperLogLog
from count_min_sketch import CountMinSketch
from lsh_duplicates import MinHashLSH


def exact_join_size(stream_a: list[str], stream_b: list[str]) -> int:
    ca, cb = Counter(stream_a), Counter(stream_b)
    return sum(ca[k] * cb[k] for k in ca.keys() & cb.keys())


def sketch_join_size(stream_a: list[str], stream_b: list[str], eps: float = 0.01, delta: float = 0.01) -> int:
    cms_a = CountMinSketch.from_error_bounds(eps, delta, seed=42)
    cms_b = CountMinSketch.from_error_bounds(eps, delta, seed=42)
    for x in stream_a:
        cms_a.update(x)
    for x in stream_b:
        cms_b.update(x)
    return cms_a.inner_product(cms_b)


def estimate_set_overlap(set_a: set[str], set_b: set[str], p: int = 10, num_hashes: int = 128) -> dict:
    """Uses HLL union + MinHash Jaccard to estimate union and intersection cleanly."""
    h_a, h_b = HyperLogLog(p=p, seed=42), HyperLogLog(p=p, seed=42)
    for x in set_a:
        h_a.add(x)
    for x in set_b:
        h_b.add(x)
    est_union = h_a.merge(h_b).count()

    mh = MinHashLSH(num_hashes=num_hashes, bands=16, seed=42)
    mh.add(1, set_a)
    mh.add(2, set_b)
    est_jacc = mh.est_jaccard(1, 2)
    est_inter = est_jacc * est_union

    exact_union = len(set_a | set_b)
    exact_inter = len(set_a & set_b)
    return {
        "exact_union": exact_union,
        "est_union": round(est_union, 1),
        "exact_intersection": exact_inter,
        "est_intersection": round(est_inter, 1),
        "exact_jaccard": round(exact_inter / max(1, exact_union), 3),
        "est_jaccard": round(est_jacc, 3),
    }


if __name__ == "__main__":
    views = ["P1"] * 40 + ["P2"] * 25 + ["P3"] * 10
    purchases = ["P1"] * 12 + ["P2"] * 5 + ["P4"] * 8
    print("Exact join size:", exact_join_size(views, purchases))
    print("CMS join size  :", sketch_join_size(views, purchases, eps=0.005))
    print("Set overlap    :", estimate_set_overlap({f"u-{i}" for i in range(1, 401)}, {f"u-{i}" for i in range(201, 601)}))
