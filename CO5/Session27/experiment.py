"""Session 27 – experiment.py: FM vs HLL vs Bucketed Sliding-Window HLL."""
import csv
import random
from pathlib import Path
from streaming_distinct import FlajoletMartin, WindowedBucketedHLL
from hyperloglog import HyperLogLog


def main():
    rng = random.Random(42)
    rows = []

    # 1. Lifetime comparison FM vs HLL across partitions
    part_a = [f"u-{rng.randint(1, 1500)}" for _ in range(4000)]
    part_b = [f"u-{rng.randint(800, 2200)}" for _ in range(4000)]
    exact_union = len(set(part_a) | set(part_b))

    fm = FlajoletMartin(num_hashes=32)
    hll_a = HyperLogLog(p=10, seed=42)
    hll_b = HyperLogLog(p=10, seed=42)
    for u in part_a:
        fm.add(u)
        hll_a.add(u)
    for u in part_b:
        fm.add(u)
        hll_b.add(u)
    hll_merged = hll_a.merge(hll_b)

    rows.append({
        "experiment": "Lifetime Merge (A U B)",
        "exact_count": exact_union,
        "fm_estimate": round(fm.count(), 1),
        "hll_estimate": round(hll_merged.count(), 1),
        "hll_rel_err_pct": round(abs(hll_merged.count() - exact_union) / exact_union * 100, 2),
        "active_buckets": 1,
    })

    # 2. Time-bucketed sliding-window HLL at different bucket granularities
    stream = [(ts, f"u-{rng.randint(1, 300)}") for ts in range(1, 301)]
    exact_win = len({u for ts, u in stream if ts >= 241})
    for b_sec in [5, 10, 20]:
        whll = WindowedBucketedHLL(window_sec=60, bucket_sec=b_sec, p=10, seed=42)
        for ts, u in stream:
            whll.add(ts, u)
        est = whll.count_recent()
        rows.append({
            "experiment": f"Window60s(bucket={b_sec}s)",
            "exact_count": exact_win,
            "fm_estimate": "-",
            "hll_estimate": round(est, 1),
            "hll_rel_err_pct": round(abs(est - exact_win) / exact_win * 100, 2),
            "active_buckets": len(whll.buckets),
        })

    headers = list(rows[0].keys())
    print(" | ".join(headers))
    for r in rows:
        print(" | ".join(str(r[h]) for h in headers))

    out = Path(__file__).resolve().parents[2] / "benchmarks" / "session27_results.csv"
    out.parent.mkdir(exist_ok=True)
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=headers)
        w.writeheader()
        w.writerows(rows)
    print("\nSaved:", out)


if __name__ == "__main__":
    main()
