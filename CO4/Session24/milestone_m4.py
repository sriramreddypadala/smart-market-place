"""Session 24 – milestone_m4.py: M4 Vector Service Selection & Filter Trade-offs."""
import csv
import time
from pathlib import Path
from vector_service import VectorSearchService
from products import get_dataset


def main():
    prods = get_dataset(1000)
    svc = VectorSearchService(prods, dim=32)
    query = "lightweight laptop for programming"

    rows = []
    for max_price in [60000, 35000, 15000]:
        t0 = time.perf_counter()
        pre = svc.search_prefilter(query, category="Laptop", max_price=max_price, k=10)
        pre_us = round((time.perf_counter() - t0) * 1e6, 2)

        t0 = time.perf_counter()
        post = svc.search_postfilter(query, category="Laptop", max_price=max_price, k=10, ann_top_m=25)
        post_us = round((time.perf_counter() - t0) * 1e6, 2)

        pre_ids = {pid for pid, _ in pre}
        post_ids = {pid for pid, _ in post}
        recall = round(len(pre_ids & post_ids) / max(1, len(pre_ids)), 3)

        rows.append({
            "filter_max_price": max_price,
            "prefilter_results": len(pre),
            "postfilter_results": len(post),
            "postfilter_recall_vs_pre": recall,
            "prefilter_us": pre_us,
            "postfilter_us": post_us,
        })

    headers = list(rows[0].keys())
    print(" | ".join(headers))
    for r in rows:
        print(" | ".join(str(r[h]) for h in headers))

    out = Path(__file__).resolve().parents[2] / "benchmarks" / "session24_m4_results.csv"
    out.parent.mkdir(exist_ok=True)
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=headers)
        w.writeheader()
        w.writerows(rows)
    print("\nSaved:", out)


if __name__ == "__main__":
    main()
