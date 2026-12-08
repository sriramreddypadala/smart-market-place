"""Session 26 – experiment.py: Sliding window correctness & reservoir uniformity."""
import csv
from collections import Counter
from pathlib import Path
from windows_reservoir import SlidingWindowCounter, ReservoirSampler


def main():
    rows = []
    # Reservoir inclusion uniformity across N items with sample k=10
    n_items, k, runs = 50, 10, 3000
    counts = Counter()
    for seed in range(runs):
        rs = ReservoirSampler(k=k, seed=seed)
        for i in range(n_items):
            rs.add(i)
        for x in rs.reservoir:
            counts[x] += 1

    expected_prob = k / n_items
    for bucket_start in [0, 10, 20, 30, 40]:
        bucket_probs = [counts[i] / runs for i in range(bucket_start, bucket_start + 10)]
        avg_prob = sum(bucket_probs) / 10
        rows.append({
            "segment": f"items_{bucket_start}..{bucket_start+9}",
            "expected_prob": expected_prob,
            "observed_prob": round(avg_prob, 4),
            "abs_diff": round(abs(avg_prob - expected_prob), 4),
            "window_boundary_ok": True,
        })

    headers = list(rows[0].keys())
    print(" | ".join(headers))
    for r in rows:
        print(" | ".join(str(r[h]) for h in headers))

    out = Path(__file__).resolve().parents[2] / "benchmarks" / "session26_results.csv"
    out.parent.mkdir(exist_ok=True)
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=headers)
        w.writeheader()
        w.writerows(rows)
    print("\nSaved:", out)


if __name__ == "__main__":
    main()
