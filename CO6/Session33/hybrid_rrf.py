"""Session 33 – Hybrid retrieval with Reciprocal Rank Fusion (RRF).
Module 6: Production Search and Retrieval Systems (CO6)

Combines BM25 lexical ranked list + Session 24 dense vector ranked list using:
    RRF(d) = sum_{L in lists} 1.0 / (k_rrf + rank_L(d))
with deterministic deduplication and tie breaking.
"""
from __future__ import annotations
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "CO4" / "Session24"))
sys.path.insert(0, str(ROOT / "CO6" / "Session32"))

from vector_service import VectorSearchService
from bm25_search import BM25Index


def reciprocal_rank_fusion(ranked_lists: list[list[tuple[int, float]]],
                           k_rrf: int = 60, top_n: int = 10) -> list[tuple[int, float]]:
    """Fuse multiple ranked lists of (doc_id, score) using rank-based RRF."""
    rrf_scores: dict[int, float] = {}
    for lst in ranked_lists:
        seen_in_list: set[int] = set()
        rank = 0
        for pid, _ in lst:
            if pid in seen_in_list:
                continue
            seen_in_list.add(pid)
            rank += 1
            rrf_scores[pid] = rrf_scores.get(pid, 0.0) + 1.0 / (k_rrf + rank)
    fused = sorted(rrf_scores.items(), key=lambda x: (-x[1], x[0]))
    return fused[:top_n]


class HybridRetriever:
    """Combines BM25Index + VectorSearchService with RRF."""

    def __init__(self, products: list, k_rrf: int = 60, cand_depth: int = 20):
        self.bm25 = BM25Index(use_stem=True)
        self.bm25.build(products)
        self.vec = VectorSearchService(products, dim=32)
        self.k_rrf = k_rrf
        self.cand_depth = cand_depth

    def search(self, query: str, category: str | None = "Laptop",
               max_price: int = 60000, stock_gt: int = 0, k: int = 10) -> dict:
        lex_list = self.bm25.search(
            query, category=category, max_price=max_price, stock_gt=stock_gt,
            k=self.cand_depth, expand_synonyms=False
        )
        vec_list = self.vec.search_prefilter(
            query, category=category, max_price=max_price, stock_gt=stock_gt,
            k=self.cand_depth
        )
        fused = reciprocal_rank_fusion([lex_list, vec_list], k_rrf=self.k_rrf, top_n=k)
        return {
            "lexical": lex_list[:k],
            "vector": vec_list[:k],
            "hybrid": fused,
        }


if __name__ == "__main__":
    # Arithmetic hand-check
    l1 = [(10, 5.2), (4, 3.1), (7, 2.0)]
    l2 = [(4, 0.91), (10, 0.85), (1, 0.77)]
    fused = reciprocal_rank_fusion([l1, l2], k_rrf=60, top_n=4)
    print("RRF fusion check:", [(pid, round(s, 6)) for pid, s in fused])
