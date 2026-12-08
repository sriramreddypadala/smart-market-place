"""Session 34 – experiment.py: Cold vs Warm cache & Rerank latency/quality separation."""
import csv
import sys
import time
from pathlib import Path
from reranker_cache import CrossEncoderStyleReranker, VersionAwareQueryCache, HybridRetriever

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "CO1" / "Session1"))
from products import get_dataset


def main():
    prods = get_dataset(1000)
    pmap = {p.product_id: p for p in prods}
    hr = HybridRetriever(prods, k_rrf=60, cand_depth=20)
    rr = CrossEncoderStyleReranker(model_version="rerank-v1")
    cache = VersionAwareQueryCache(capacity=64)
    query = "lightweight laptop for programming"

    cat_version = 1
    # 1. Cold Hybrid + Rerank (separately timed)
    t0 = time.perf_counter()
    stage1 = hr.search(query, category="Laptop", max_price=60000, k=15)
    t_hybrid_us = round((time.perf_counter() - t0) * 1e6, 2)

    t1 = time.perf_counter()
    reranked = rr.rerank(query, stage1["hybrid"], pmap, max_price=60000, top_k=10)
    t_rerank_us = round((time.perf_counter() - t1) * 1e6, 2)

    cache.put(query, "Laptop", 60000, 0, cat_version, rr.model_version, reranked)

    # 2. Warm Cache Hit
    t2 = time.perf_counter()
    warm_hit = cache.get(query, "Laptop", 60000, 0, cat_version, rr.model_version)
    t_warm_us = round((time.perf_counter() - t2) * 1e6, 2)

    # 3. Catalogue Update -> Version bump -> Stale entry blocked (cache miss)
    cat_version = 2
    after_update = cache.get(query, "Laptop", 60000, 0, cat_version, rr.model_version)
    invalidation_ok = (warm_hit is not None) and (after_update is None)

    rows = [
        {"stage": "Cold Stage-1 Hybrid (RRF)", "latency_us": t_hybrid_us, "cache_hit": False, "invalidation_ok": invalidation_ok},
        {"stage": "Cold Stage-2 Reranker", "latency_us": t_rerank_us, "cache_hit": False, "invalidation_ok": invalidation_ok},
        {"stage": "Cold End-to-End Total", "latency_us": round(t_hybrid_us + t_rerank_us, 2), "cache_hit": False, "invalidation_ok": invalidation_ok},
        {"stage": "Warm Version-Aware Cache", "latency_us": t_warm_us, "cache_hit": True, "invalidation_ok": invalidation_ok},
    ]

    headers = list(rows[0].keys())
    print(" | ".join(headers))
    for r in rows:
        print(" | ".join(str(r[h]) for h in headers))

    out = Path(__file__).resolve().parents[2] / "benchmarks" / "session34_results.csv"
    out.parent.mkdir(exist_ok=True)
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=headers)
        w.writeheader()
        w.writerows(rows)
    print("\nSaved:", out)


if __name__ == "__main__":
    main()
