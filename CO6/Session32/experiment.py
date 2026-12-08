"""Session 32 – experiment.py: BM25 query-processing variants & structured filters."""
import csv
import sys
import time
from pathlib import Path
from bm25_search import BM25Index

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "CO1" / "Session1"))
from products import FIXTURE_20, get_dataset


def main():
    prods_20 = FIXTURE_20
    prods_1000 = get_dataset(1000)

    rows = []
    for use_stem, expand_syn in [(False, False), (True, False), (True, True)]:
        bm20 = BM25Index(use_stem=use_stem)
        bm20.build(prods_20)
        res20 = bm20.search("portable laptop for coding", category="Laptop", max_price=60000, expand_synonyms=expand_syn)

        bm1k = BM25Index(use_stem=use_stem)
        bm1k.build(prods_1000)
        t0 = time.perf_counter()
        for _ in range(50):
            res1k = bm1k.search("lightweight laptop", category="Laptop", max_price=60000, expand_synonyms=expand_syn)
        q_us = round(((time.perf_counter() - t0) / 50) * 1e6, 2)

        # Verify structured price/stock constraints strictly honoured
        constraints_ok = all(
            bm20.docs[pid].category == "Laptop" and bm20.docs[pid].price <= 60000 and bm20.docs[pid].stock > 0
            for pid, _ in res20
        )

        rows.append({
            "stemming": use_stem,
            "controlled_synonyms": expand_syn,
            "fixture20_hits": len(res20),
            "top_hit_id": res20[0][0] if res20 else -1,
            "top_score": round(res20[0][1], 3) if res20 else 0.0,
            "n1000_query_us": q_us,
            "filters_respected": constraints_ok,
        })

    headers = list(rows[0].keys())
    print(" | ".join(headers))
    for r in rows:
        print(" | ".join(str(r[h]) for h in headers))

    out = Path(__file__).resolve().parents[2] / "benchmarks" / "session32_results.csv"
    out.parent.mkdir(exist_ok=True)
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=headers)
        w.writeheader()
        w.writerows(rows)
    print("\nSaved:", out)


if __name__ == "__main__":
    main()
