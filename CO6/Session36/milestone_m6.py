"""Session 36 – milestone_m6.py: Frozen Held-Out Evaluation across all 5 retrieval variants."""
import csv
import time
from pathlib import Path
from final_system import SmartMarketplaceSystem, FIXTURE_20, Event
from distributed_eval import mrr_at_k, ndcg_at_k


def main():
    mkt = SmartMarketplaceSystem(list(FIXTURE_20))

    # Replay streaming events into CO5 pipeline
    for i in range(500):
        q = "lightweight laptop" if i % 3 == 0 else "smartphone"
        mkt.analytics.ingest(Event(f"m6-{i}", 1000 + i, "search", f"u-{i % 80}", (i % 20) + 1, q, 14.5))

    # Held-out evaluation queries with graded relevance judgments
    held_out = [
        ("lightweight laptop for programming", {1: 3, 11: 3, 12: 2, 4: 2, 19: 1}),
        ("portable computer travel", {19: 3, 1: 2, 11: 2}),
        ("student budget entry laptop", {4: 3, 9: 3, 14: 2, 20: 2}),
    ]

    variants = ["baseline", "lexical", "vector", "hybrid", "reranked"]
    rows = []
    for mode in variants:
        mrr_sum, ndcg_sum = 0.0, 0.0
        t0 = time.perf_counter()
        for q, rels in held_out:
            res, _ = mkt.search(q, category="Laptop", max_price=60000, mode=mode, k=5)
            ids = [pid for pid, _ in res]
            mrr_sum += mrr_at_k(ids, set(rels.keys()), k=5)
            ndcg_sum += ndcg_at_k(ids, rels, k=5)
        avg_us = round(((time.perf_counter() - t0) / len(held_out)) * 1e6, 2)
        rows.append({
            "variant": mode,
            "mean_mrr_5": round(mrr_sum / len(held_out), 3),
            "mean_ndcg_5": round(ndcg_sum / len(held_out), 3),
            "avg_query_us": avg_us,
            "analytics_events": mkt.analytics.snapshot()["accepted"],
            "stream_users_hll": mkt.analytics.snapshot()["lifetime_unique_users"],
        })

    headers = list(rows[0].keys())
    print(" | ".join(headers))
    for r in rows:
        print(" | ".join(str(r[h]) for h in headers))

    out = Path(__file__).resolve().parents[2] / "benchmarks" / "session36_m6_results.csv"
    out.parent.mkdir(exist_ok=True)
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=headers)
        w.writeheader()
        w.writerows(rows)
    print("\nSaved:", out)


if __name__ == "__main__":
    main()
