"""Session 20 – experiment.py: Random-Hyperplane vs p-Stable LSH Recall@10."""
import csv
import math
import random
import time
from pathlib import Path
from metrics_and_lsh import cosine_sim, euclidean, RandomHyperplaneLSH, PStableLSH


def norm(v):
    s = math.sqrt(sum(x * x for x in v))
    return [x / s for x in v]


def main():
    rng = random.Random(42)
    dim, n, k = 32, 500, 10
    vectors = [(i, norm([rng.gauss(0, 1) for _ in range(dim)])) for i in range(n)]
    queries = [norm([rng.gauss(0, 1) for _ in range(dim)]) for _ in range(15)]

    exact_cos = [
        {pid for pid, _ in sorted(((i, cosine_sim(q, v)) for i, v in vectors), key=lambda x: -x[1])[:k]}
        for q in queries
    ]
    exact_l2 = [
        {pid for pid, _ in sorted(((i, euclidean(q, v)) for i, v in vectors), key=lambda x: x[1])[:k]}
        for q in queries
    ]

    rows = []
    for tables in [4, 8, 16]:
        rh = RandomHyperplaneLSH(dim, num_tables=tables, num_bits=5, seed=42)
        ps = PStableLSH(dim, num_tables=tables, num_hashes=3, bucket_width=1.2, seed=42)
        for pid, v in vectors:
            rh.add(pid, v)
            ps.add(pid, v)

        t0 = time.perf_counter()
        rh_rec, rh_cands = 0.0, 0.0
        for q, gt in zip(queries, exact_cos):
            res, cnt = rh.query(q, k)
            rh_rec += len({pid for pid, _ in res} & gt) / k
            rh_cands += cnt
        rh_us = round(((time.perf_counter() - t0) / len(queries)) * 1e6, 2)

        t0 = time.perf_counter()
        ps_rec, ps_cands = 0.0, 0.0
        for q, gt in zip(queries, exact_l2):
            res, cnt = ps.query(q, k)
            ps_rec += len({pid for pid, _ in res} & gt) / k
            ps_cands += cnt
        ps_us = round(((time.perf_counter() - t0) / len(queries)) * 1e6, 2)

        rows.append({
            "family": "RandomHyperplane(Cosine)",
            "tables": tables,
            "avg_candidates": round(rh_cands / len(queries), 1),
            "recall_at_10": round(rh_rec / len(queries), 3),
            "query_us": rh_us,
        })
        rows.append({
            "family": "p-Stable(L2)",
            "tables": tables,
            "avg_candidates": round(ps_cands / len(queries), 1),
            "recall_at_10": round(ps_rec / len(queries), 3),
            "query_us": ps_us,
        })

    headers = list(rows[0].keys())
    print(" | ".join(headers))
    for r in rows:
        print(" | ".join(str(r[h]) for h in headers))

    out = Path(__file__).resolve().parents[2] / "benchmarks" / "session20_results.csv"
    out.parent.mkdir(exist_ok=True)
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=headers)
        w.writeheader()
        w.writerows(rows)
    print("\nSaved:", out)


if __name__ == "__main__":
    main()
