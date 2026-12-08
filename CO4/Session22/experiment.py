"""Session 22 – experiment.py: HNSW Recall@10 vs ef_search & DiskANN I/O."""
import csv
import math
import random
import time
from pathlib import Path
from graph_ann import HNSWIndex, _dist


def main():
    rng = random.Random(42)
    n, dim, k = 400, 32, 10
    pts = [(i, [rng.gauss(0, 1) for _ in range(dim)]) for i in range(n)]
    queries = [[rng.gauss(0, 1) for _ in range(dim)] for _ in range(15)]

    exact_sets = [
        {pid for pid, _ in sorted(((i, _dist(q, v)) for i, v in pts), key=lambda x: x[1])[:k]}
        for q in queries
    ]

    t0 = time.perf_counter()
    hnsw = HNSWIndex(M=8, ef_construction=32, seed=42)
    for pid, v in pts:
        hnsw.add(pid, v)
    build_ms = round((time.perf_counter() - t0) * 1000, 2)

    rows = []
    for ef in [10, 20, 40, 80]:
        recalls = []
        pages_list = []
        t0 = time.perf_counter()
        for q, gt in zip(queries, exact_sets):
            res, pages = hnsw.simulate_diskann_io(q, k=k, ef_search=ef)
            recalls.append(len({pid for pid, _ in res} & gt) / k)
            pages_list.append(pages)
        q_us = round(((time.perf_counter() - t0) / len(queries)) * 1e6, 2)

        rows.append({
            "index": "HNSW(M=8)",
            "ef_search": ef,
            "build_ms": build_ms,
            "query_us": q_us,
            "recall_at_10": round(sum(recalls) / len(recalls), 3),
            "sim_disk_pages": round(sum(pages_list) / len(pages_list), 1),
            "vector_mem_kb": round((n * dim * 4) / 1024, 1),
        })

    headers = list(rows[0].keys())
    print(" | ".join(headers))
    for r in rows:
        print(" | ".join(str(r[h]) for h in headers))

    out = Path(__file__).resolve().parents[2] / "benchmarks" / "session22_results.csv"
    out.parent.mkdir(exist_ok=True)
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=headers)
        w.writeheader()
        w.writerows(rows)
    print("\nSaved:", out)


if __name__ == "__main__":
    main()
