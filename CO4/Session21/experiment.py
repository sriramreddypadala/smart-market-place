"""Session 21 – experiment.py: KD-tree & Ball-tree pruning decay across dimensions."""
import csv
import math
import random
import time
from pathlib import Path
from tree_ann import KDTree, BallTree


def exact_scan(pts, q, k=5):
    scored = [(pid, math.sqrt(sum((a - b) ** 2 for a, b in zip(q, v)))) for pid, v in pts]
    scored.sort(key=lambda x: (x[1], x[0]))
    return scored[:k]


def main():
    rng = random.Random(42)
    n, k = 600, 5
    rows = []

    for dim in [2, 4, 8, 16, 32, 64]:
        pts = [(i, [rng.gauss(0, 1) for _ in range(dim)]) for i in range(n)]
        queries = [[rng.gauss(0, 1) for _ in range(dim)] for _ in range(20)]
        kd = KDTree(pts)
        bt = BallTree(pts, leaf_size=8)

        t0 = time.perf_counter()
        kd_vis = []
        for q in queries:
            res, vis = kd.query(q, k)
            kd_vis.append(vis)
        kd_us = round(((time.perf_counter() - t0) / len(queries)) * 1e6, 2)

        t0 = time.perf_counter()
        bt_vis = []
        for q in queries:
            res, vis = bt.query(q, k)
            bt_vis.append(vis)
        bt_us = round(((time.perf_counter() - t0) / len(queries)) * 1e6, 2)

        t0 = time.perf_counter()
        for q in queries:
            exact_scan(pts, q, k)
        scan_us = round(((time.perf_counter() - t0) / len(queries)) * 1e6, 2)

        rows.append({
            "dim": dim,
            "n": n,
            "kd_nodes_visited_pct": round(sum(kd_vis) / len(kd_vis) / n * 100, 1),
            "ball_examined_pct": round(sum(bt_vis) / len(bt_vis) / n * 100, 1),
            "kd_us": kd_us,
            "ball_us": bt_us,
            "linear_scan_us": scan_us,
        })

    headers = list(rows[0].keys())
    print(" | ".join(headers))
    for r in rows:
        print(" | ".join(str(r[h]) for h in headers))

    out = Path(__file__).resolve().parents[2] / "benchmarks" / "session21_results.csv"
    out.parent.mkdir(exist_ok=True)
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=headers)
        w.writeheader()
        w.writerows(rows)
    print("\nSaved:", out)


if __name__ == "__main__":
    main()
