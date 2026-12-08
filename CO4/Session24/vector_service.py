"""Session 24 – M4 Vector service integration and prefilter vs postfilter trade-offs.
Module 4: Vector Search and High-Dimensional Similarity (CO4)

Freezes the vector search interface with structured price/category/stock filters
and demonstrates prefiltering vs postfiltering under restrictive filters.
"""
from __future__ import annotations
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "Session19"))
from exact_vector_search import embed_text, cosine_similarity, exact_topk

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "CO1" / "Session1"))
from products import get_dataset


class VectorSearchService:
    """Frozen M4 vector retrieval service supporting prefilter & postfilter."""

    def __init__(self, products, dim: int = 32):
        self.dim = dim
        self.products = {p.product_id: p for p in products}
        self.vectors = {
            p.product_id: embed_text(f"{p.title} {p.description} {p.category}", dim=dim)
            for p in products
        }

    def _matches_filter(self, p, category: str | None, max_price: int, stock_gt: int) -> bool:
        if category and p.category != category:
            return False
        if p.price > max_price:
            return False
        if p.stock <= stock_gt:
            return False
        return True

    def search_prefilter(self, query_text: str, category: str | None = "Laptop",
                         max_price: int = 60000, stock_gt: int = 0, k: int = 10) -> list[tuple[int, float]]:
        """Filter structured predicates first, then rank exact vector similarities."""
        q_vec = embed_text(query_text, dim=self.dim)
        eligible = [
            (pid, self.vectors[pid])
            for pid, p in self.products.items()
            if self._matches_filter(p, category, max_price, stock_gt)
        ]
        return exact_topk(q_vec, eligible, k=k, metric="cosine")

    def search_postfilter(self, query_text: str, category: str | None = "Laptop",
                          max_price: int = 60000, stock_gt: int = 0,
                          k: int = 10, ann_top_m: int = 20) -> list[tuple[int, float]]:
        """Retrieve top-M vector neighbours globally, then apply structured filters (risks under-filling!)."""
        q_vec = embed_text(query_text, dim=self.dim)
        all_vecs = list(self.vectors.items())
        candidates = exact_topk(q_vec, all_vecs, k=ann_top_m, metric="cosine")
        filtered = [
            (pid, score) for pid, score in candidates
            if self._matches_filter(self.products[pid], category, max_price, stock_gt)
        ]
        return filtered[:k]


if __name__ == "__main__":
    prods = get_dataset(1000)
    svc = VectorSearchService(prods, dim=32)
    pre = svc.search_prefilter("lightweight laptop for programming", max_price=25000, k=10)
    post = svc.search_postfilter("lightweight laptop for programming", max_price=25000, k=10, ann_top_m=20)
    print(f"Restrictive filter (Laptop <= 25000): prefilter returned {len(pre)}/10, postfilter returned {len(post)}/10")
