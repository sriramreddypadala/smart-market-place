"""Session 36 – Integrated Smart Marketplace Prototype (Milestone M6).
Module 6: Production Search and Retrieval Systems (CO6)

Brings together all 6 modules into one cohesive prototype:
  - CO1: Linear baseline + structured filters
  - CO2: Persistent versioned catalogue (Session 8) + Fenwick sales totals (Session 7)
  - CO3: Bloom prefilter + LSH duplicate check on import (Sessions 13, 17)
  - CO4: Vector search retrieval (Sessions 19, 24)
  - CO5: Real-time streaming analytics pipeline (Sessions 25–30)
  - CO6: BM25 + RRF Hybrid + Cross-encoder Reranker + Version-Aware Cache + Sharded Eval (Sessions 31–35)
"""
from __future__ import annotations
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
for rel in [
    "CO1/Session1",
    "CO2/Session8",
    "CO3/Session13",
    "CO3/Session17",
    "CO4/Session19",
    "CO4/Session24",
    "CO5/Session25",
    "CO5/Session30",
    "CO6/Session32",
    "CO6/Session33",
    "CO6/Session34",
    "CO6/Session35",
]:
    p = str(ROOT / rel)
    if p not in sys.path:
        sys.path.insert(0, p)

from products import Product, FIXTURE_20, get_dataset
from linear_search import linear_search
from persistent_bst import PersistentBST
from bloom_filters import BloomFilter
from lsh_duplicates import word_shingles, exact_jaccard, MinHashLSH
from stream_model import Event
from realtime_pipeline import RealTimeAnalyticsPipeline
from hybrid_rrf import HybridRetriever
from reranker_cache import CrossEncoderStyleReranker, VersionAwareQueryCache


class SmartMarketplaceSystem:
    """Unified CO1–CO6 Smart Marketplace Search & Real-Time Analytics System."""

    def __init__(self, initial_products: list[Product]):
        self.products: dict[int, Product] = {p.product_id: p for p in initial_products}
        self.version = 1

        # CO2: Versioned state
        self.history = PersistentBST()
        for p in initial_products:
            self.history.insert(p.product_id, p)
        self.version_map = {1: self.history.version}

        # CO3: Membership prefilter & near-duplicate detector
        self.sku_bloom = BloomFilter(expected_items=max(200, len(initial_products) * 2), false_positive_rate=0.01)
        self.dup_lsh = MinHashLSH(num_hashes=32, bands=8, seed=42)
        self.shingles: dict[int, set[str]] = {}
        for p in initial_products:
            self.sku_bloom.add(f"SKU-{p.product_id}")
            sh = word_shingles(f"{p.title} {p.description}", k=2)
            self.shingles[p.product_id] = sh
            self.dup_lsh.add(p.product_id, sh)

        # CO4 + CO6: Hybrid search + Reranker + Version-aware cache
        self._rebuild_search_indexes()
        self.reranker = CrossEncoderStyleReranker()
        self.cache = VersionAwareQueryCache(capacity=128)

        # CO5: Streaming analytics
        self.analytics = RealTimeAnalyticsPipeline(window_sec=120)

    def _rebuild_search_indexes(self) -> None:
        self.hybrid = HybridRetriever(list(self.products.values()), k_rrf=60, cand_depth=20)

    def check_import_duplicate(self, candidate: Product) -> list[int]:
        """Flag near-duplicate descriptions before importing a new listing."""
        sh = word_shingles(f"{candidate.title} {candidate.description}", k=2)
        dups = []
        for pid, existing_sh in self.shingles.items():
            if exact_jaccard(sh, existing_sh) >= 0.55:
                dups.append(pid)
        return sorted(dups)

    def update_stock(self, product_id: int, new_stock: int) -> int:
        p = self.products[product_id]
        updated = Product(p.product_id, p.title, p.description, p.category, p.price, new_stock, p.version + 1)
        self.products[product_id] = updated
        self.history.insert(product_id, updated)
        self.version += 1
        self.version_map[self.version] = self.history.version
        self._rebuild_search_indexes()
        return self.version

    def get_historical_product(self, product_id: int, cat_version: int):
        bst_ver = self.version_map[cat_version]
        return self.history.search(product_id, version=bst_ver)

    def search(self, query: str, category: str | None = "Laptop",
               max_price: int = 60000, mode: str = "reranked", k: int = 10) -> tuple[list[tuple[int, float]], bool]:
        if mode == "reranked":
            cached = self.cache.get(query, category, max_price, 0, self.version, self.reranker.model_version)
            if cached is not None:
                return cached[:k], True

        if mode == "baseline":
            ids, _ = linear_search(list(self.products.values()), category=category or "Laptop",
                                   max_price=max_price, stock_greater_than=0)
            return [(pid, 1.0) for pid in ids[:k]], False

        stage1 = self.hybrid.search(query, category=category, max_price=max_price, stock_gt=0, k=k)
        if mode == "lexical":
            return stage1["lexical"][:k], False
        if mode == "vector":
            return stage1["vector"][:k], False
        if mode == "hybrid":
            return stage1["hybrid"][:k], False

        reranked = self.reranker.rerank(query, stage1["hybrid"], self.products, max_price=max_price, top_k=k)
        self.cache.put(query, category, max_price, 0, self.version, self.reranker.model_version, reranked)
        return reranked, False


if __name__ == "__main__":
    sys_mkt = SmartMarketplaceSystem(list(FIXTURE_20))
    dup_cand = Product(99, "AeroBook 14 Pro", "Light 14-inch laptop", "Laptop", 46000, 5, 1)
    print("Duplicate check on candidate:", sys_mkt.check_import_duplicate(dup_cand))
    res, from_cache = sys_mkt.search("lightweight laptop for programming", category="Laptop", max_price=60000, mode="reranked", k=5)
    print("Top reranked:", [(pid, sys_mkt.products[pid].title, round(sc, 3)) for pid, sc in res], "| cached=", from_cache)
    v2 = sys_mkt.update_stock(1, 0)  # sell out ID 1
    print(f"Updated ID 1 stock->0 (v={v2}). Historical v=1 stock={sys_mkt.get_historical_product(1, 1).stock}")
    res_after, from_cache2 = sys_mkt.search("lightweight laptop for programming", category="Laptop", max_price=60000, mode="reranked", k=5)
    print("After stock=0 cache invalidated? cached=", from_cache2, "| ID 1 excluded?", all(pid != 1 for pid, _ in res_after))
