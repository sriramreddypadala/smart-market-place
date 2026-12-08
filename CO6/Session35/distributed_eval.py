"""Session 35 – Distributed retrieval (shards + replicas) and evaluation metrics.
Module 6: Production Search and Retrieval Systems (CO6)

Implements:
  - ShardedBM25Cluster : Partitions catalogue into S shards, each with primary + replica.
                         Uses consistent global DF and global avgdl so shard scores match unsharded BM25!
  - Simulates replica failure failover.
  - Ranking evaluation metrics: MRR@k and NDCG@k.
"""
from __future__ import annotations
import math
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "CO6" / "Session32"))
from bm25_search import BM25Index, preprocess_text


def mrr_at_k(ranked_ids: list[int], relevant: set[int], k: int = 10) -> float:
    for idx, pid in enumerate(ranked_ids[:k], 1):
        if pid in relevant:
            return 1.0 / idx
    return 0.0


def ndcg_at_k(ranked_ids: list[int], graded_rel: dict[int, int], k: int = 10) -> float:
    def dcg(ids):
        return sum((graded_rel.get(pid, 0)) / math.log2(i + 2) for i, pid in enumerate(ids[:k]))

    actual = dcg(ranked_ids)
    ideal_ids = [pid for pid, _ in sorted(graded_rel.items(), key=lambda x: -x[1])]
    ideal = dcg(ideal_ids)
    return actual / ideal if ideal > 0 else 0.0


class ShardedBM25Cluster:
    """Distributed search simulation with S shards, 2 replicas per shard, and global BM25 stats."""

    def __init__(self, products: list, num_shards: int = 3):
        self.num_shards = num_shards
        self.shards: list[list[int]] = [[] for _ in range(num_shards)]
        self.replicas: list[dict] = []

        # Compute global BM25 statistics so sharded scoring == unsharded scoring
        self.global_N = len(products)
        self.global_df: Counter[str] = Counter()
        total_len = 0
        shard_prods = [[] for _ in range(num_shards)]
        for idx, p in enumerate(products):
            s_id = p.product_id % num_shards
            shard_prods[s_id].append(p)
            toks = preprocess_text(f"{p.title} {p.description} {p.category}", use_stem=True)
            total_len += len(toks)
            for t in set(toks):
                self.global_df[t] += 1
        self.global_avgdl = total_len / max(1, self.global_N)

        for s_id in range(num_shards):
            primary = BM25Index(use_stem=True)
            primary.build(shard_prods[s_id])
            replica = BM25Index(use_stem=True)
            replica.build(shard_prods[s_id])
            self.replicas.append({"primary": primary, "replica": replica, "primary_up": True})

    def set_primary_status(self, shard_id: int, is_up: bool) -> None:
        self.replicas[shard_id]["primary_up"] = is_up

    def search_fanout(self, query: str, category: str | None = "Laptop",
                      max_price: int = 60000, stock_gt: int = 0, k: int = 10) -> tuple[list[tuple[int, float]], int]:
        q_terms = preprocess_text(query, use_stem=True)
        merged = []
        failovers = 0
        for s_info in self.replicas:
            node = s_info["primary"] if s_info["primary_up"] else s_info["replica"]
            if not s_info["primary_up"]:
                failovers += 1
            cands = set()
            for t in q_terms:
                cands.update(node.postings.get(t, ()))
            for pid in cands:
                p = node.docs[pid]
                if category and p.category != category:
                    continue
                if p.price > max_price or p.stock <= stock_gt:
                    continue
                sc = node.score_doc(pid, q_terms, global_N=self.global_N,
                                    global_df=self.global_df, global_avgdl=self.global_avgdl)
                if sc > 0:
                    merged.append((pid, sc))
        merged.sort(key=lambda x: (-x[1], x[0]))
        return merged[:k], failovers


if __name__ == "__main__":
    sys.path.insert(0, str(ROOT / "CO1" / "Session1"))
    from products import FIXTURE_20

    unsharded = BM25Index(use_stem=True)
    unsharded.build(FIXTURE_20)
    cluster = ShardedBM25Cluster(FIXTURE_20, num_shards=3)

    ref = unsharded.search("lightweight laptop", category="Laptop", max_price=60000, k=10)
    fan, fails = cluster.search_fanout("lightweight laptop", category="Laptop", max_price=60000, k=10)
    assert [(p, round(s, 6)) for p, s in ref] == [(p, round(s, 6)) for p, s in fan]

    cluster.set_primary_status(1, False)
    fan_failover, fails = cluster.search_fanout("lightweight laptop", category="Laptop", max_price=60000, k=10)
    assert [(p, round(s, 6)) for p, s in ref] == [(p, round(s, 6)) for p, s in fan_failover]
    print(f"Sharded fan-out == unsharded exact match! Replica failovers handled: {fails}")
