"""Session 19 – experiment.py: Exact top-k scaling & distance concentration."""
import csv
import random
import time
from pathlib import Path
from exact_vector_search import normalise, exact_topk, distance_concentration_ratio


def main():
    rng = random.Random(42)
    rows = []
    for n in [100, 500, 1000]:
        for dim in [8, 32, 128]:
            corpus = [(i, normalise([rng.gauss(0, 1) for _ in range(dim)])) for i in range(1, n + 1)]
            q = normalise([rng.gauss(0, 1) for _ in range(dim)])
            t0 = time.perf_counter()
            for _ in range(20):
                exact_topk(q, corpus, k=10, metric="euclidean")
            avg_us = round(((time.perf_counter() - t0) / 20) * 1e6, 2)
            contrast = round(distance_concentration_ratio([v for _, v in corpus], q), 4)
            rows.append({
                "n": n,
                "dim": dim,
                "k": 10,
                "query_time_us": avg_us,
                "contrast_ratio": contrast,
            })

    headers = list(rows[0].keys())
    print(" | ".join(headers))
    for r in rows:
        print(" | ".join(str(r[h]) for h in headers))

    out = Path(__file__).resolve().parents[2] / "benchmarks" / "session19_results.csv"
    out.parent.mkdir(exist_ok=True)
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=headers)
        w.writeheader()
        w.writerows(rows)
    print("\nSaved:", out)


if __name__ == "__main__":
    main()
