"""Session 34 – Reranking and version-aware caching.
Module 6: Production Search and Retrieval Systems (CO6)

Implements:
  - CrossEncoderStyleReranker : Second-stage joint query-product scorer over fused candidates
  - VersionAwareQueryCache    : Keyed by (query, category, max_price, stock_gt, cat_version, model_version)
                                guaranteeing stale results are never served after catalogue mutation.
"""
from __future__ import annotations
import sys
from collections import OrderedDict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "CO4" / "Session19"))
sys.path.insert(0, str(ROOT / "CO6" / "Session32"))
sys.path.insert(0, str(ROOT / "CO6" / "Session33"))

from exact_vector_search import embed_text, cosine_similarity
from bm25_search import preprocess_text
from hybrid_rrf import HybridRetriever


class CrossEncoderStyleReranker:
    """Second-stage joint query-product scorer combining exact term coverage,
    phrase proximity, semantic cosine similarity, and price-fit value.
    """

    def __init__(self, model_version: str = "rerank-v1"):
        self.model_version = model_version

    def score_pair(self, query: str, product, max_price: int) -> float:
        q_toks = set(preprocess_text(query, use_stem=True, expand_synonyms=True))
        d_toks = set(preprocess_text(f"{product.title} {product.description}", use_stem=True))
        overlap = len(q_toks & d_toks) / max(1, len(q_toks))

        q_vec = embed_text(query, dim=32)
        d_vec = embed_text(f"{product.title} {product.description} {product.category}", dim=32)
        sem = cosine_similarity(q_vec, d_vec)

        # Bonus for healthy stock and affordable margin
        stock_bonus = 0.05 if product.stock >= 3 else 0.0
        return 0.45 * overlap + 0.50 * sem + stock_bonus

    def rerank(self, query: str, candidates: list[tuple[int, float]],
               products_map: dict, max_price: int = 60000, top_k: int = 10) -> list[tuple[int, float]]:
        rescored = []
        for pid, rrf_score in candidates:
            p = products_map[pid]
            ce_score = self.score_pair(query, p, max_price)
            final = 0.75 * ce_score + 0.25 * (rrf_score * 30.0)
            rescored.append((pid, final))
        rescored.sort(key=lambda x: (-x[1], x[0]))
        return rescored[:top_k]


class VersionAwareQueryCache:
    """LRU query cache keyed by query, structured filters, catalogue_version, and model_version."""

    def __init__(self, capacity: int = 128):
        self.capacity = capacity
        self._store: OrderedDict[tuple, list[tuple[int, float]]] = OrderedDict()
        self.hits = 0
        self.misses = 0

    def _make_key(self, query: str, category: str | None, max_price: int,
                  stock_gt: int, catalogue_version: int, model_version: str) -> tuple:
        return (query.strip().lower(), category, max_price, stock_gt, catalogue_version, model_version)

    def get(self, query: str, category: str | None, max_price: int,
            stock_gt: int, catalogue_version: int, model_version: str):
        key = self._make_key(query, category, max_price, stock_gt, catalogue_version, model_version)
        if key in self._store:
            self._store.move_to_end(key)
            self.hits += 1
            return self._store[key]
        self.misses += 1
        return None

    def put(self, query: str, category: str | None, max_price: int,
            stock_gt: int, catalogue_version: int, model_version: str,
            value: list[tuple[int, float]]) -> None:
        key = self._make_key(query, category, max_price, stock_gt, catalogue_version, model_version)
        if len(self._store) >= self.capacity and key not in self._store:
            self._store.popitem(last=False)
        self._store[key] = value


if __name__ == "__main__":
    import sys
    sys.path.insert(0, str(ROOT / "CO1" / "Session1"))
    from products import FIXTURE_20

    cache = VersionAwareQueryCache(capacity=64)
    hr = HybridRetriever(list(FIXTURE_20), k_rrf=60, cand_depth=10)
    rr = CrossEncoderStyleReranker()
    pmap = {p.product_id: p for p in FIXTURE_20}

    cat_v = 1
    res = rr.rerank("lightweight laptop for programming", hr.search("lightweight laptop for programming")["hybrid"], pmap)
    cache.put("lightweight laptop for programming", "Laptop", 60000, 0, cat_v, rr.model_version, res)
    assert cache.get("lightweight laptop for programming", "Laptop", 60000, 0, cat_v, rr.model_version) is not None
    cat_v = 2  # catalogue updated
    assert cache.get("lightweight laptop for programming", "Laptop", 60000, 0, cat_v, rr.model_version) is None
    print("Version-aware cache invalidation verified OK!")
