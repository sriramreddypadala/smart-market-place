"""Session 23 – experiment.py: IVF-PQ Recall / Compression / Latency sweep."""
import csv
import math
import random
import time
from pathlib import Path
from ivf_pq import IVFPQIndex, _sq_dist


def main():
    rng = random.Random(42)
    dim, n, k = 16, 400, 10
    train_vecs = [[rng.gauss(0, 1) for _ in range(dim)] for _ in range(150)]
    eval_pts = [(i, [rng.gauss(0, 1) for _ in range(dim)]) for i in range(n)]
    queries = [[rng.gauss(0, 1) for _ in range(dim)] for _ in range(15)]

    exact_sets = [
        {pid for pid, _ in sorted(((i, _sq_dist(q, v)) for i, v in eval_pts), key=lambda x: x[1])[:k]}
        for q in queries
    ]

    rows = []
    for pq_m in [2, 4, 8]:
        idx = IVFPQIndex(dim=dim, nlist=8, pq_m=pq_m, pq_k=8, seed=42)
        idx.train(train_vecs)
        mse = sum(idx.add(pid, v) for pid, v in eval_pts) / n
        for nprobe in [1, 2, 4]:
            t0 = time.perf_counter()
            rec = sum(
                len({pid for pid, _ in idx.search(q, k=k, nprobe=nprobe)} & gt) / k
                for q, gt in zip(queries, exact_sets)
            ) / len(queries)
            q_us = round(((time.perf_counter() - t0) / len(queries)) * 1e6, 2)
            rows.append({
                "pq_subspaces": pq_m,
                "nprobe": nprobe,
                "recall_at_10": round(rec, 3),
                "recon_mse": round(mse, 3),
                "compressed_bytes": idx.compressed_memory_bytes(),
                "raw_bytes": n * dim * 4,
                "query_us": q_us,
            })

    headers = list(rows[0].keys())
    print(" | ".join(headers))
    for r in rows:
        print(" | ".join(str(r[h]) for h in headers))

    out = Path(__file__).resolve().parents[2] / "benchmarks" / "session23_results.csv"
    out.parent.mkdir(exist_ok=True)
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=headers)
        w.writeheader()
        w.writerows(rows)
    print("\nSaved:", out)


if __name__ == "__main__":
    main()
