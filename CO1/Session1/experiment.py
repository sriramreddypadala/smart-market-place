"""Session 1 - Experiments on 20, 100 and 1,000 products.

MEASURED : wall-clock time (time.perf_counter, median of repeated trials)
COUNTED  : comparisons / records examined (exact, deterministic)
SIMULATED: block reads (external memory model, B = 4)
"""
import csv
import platform
import statistics
import sys
import time
from pathlib import Path

from products import get_dataset
from linear_search import linear_search
from correctness_oracle import oracle_matching_ids
from block_simulation import block_scan, theoretical_scan_blocks

SIZES = [20, 100, 1000]
BLOCK_SIZE = 4
TRIALS = 200


def time_search(products, trials):
    samples = []
    for _ in range(trials):
        t0 = time.perf_counter()
        linear_search(products)
        samples.append(time.perf_counter() - t0)
    return statistics.median(samples), min(samples)


def main():
    rows = []
    for n in SIZES:
        data = get_dataset(n)
        ids, ops = linear_search(data)
        oracle = oracle_matching_ids(data)
        blk_ids, blk_reads = block_scan(data, BLOCK_SIZE)
        median_t, min_t = time_search(data, TRIALS)
        rows.append({
            "n": n,
            "matches": len(ids),
            "oracle_agrees": ids == oracle,
            "block_scan_agrees": blk_ids == oracle,
            "records_examined": ops.records_examined,
            "total_comparisons": ops.total_comparisons,
            "block_reads_simulated": blk_reads,
            "block_reads_theory": theoretical_scan_blocks(n, BLOCK_SIZE),
            "median_time_us_measured": round(median_t * 1e6, 2),
            "min_time_us_measured": round(min_t * 1e6, 2),
        })

    print(f"Python {sys.version.split()[0]} | {platform.platform()} | trials per size = {TRIALS}")
    print("Dataset: n=20 is the fixed fixture; 100 and 1000 are synthetic (seed 42).\n")
    header = list(rows[0].keys())
    print(" | ".join(header))
    for r in rows:
        print(" | ".join(str(r[h]) for h in header))

    out_dir = Path(__file__).resolve().parents[2] / "benchmarks"
    out_dir.mkdir(exist_ok=True)
    out = out_dir / "session1_results.csv"
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=header)
        w.writeheader()
        w.writerows(rows)
    print("\nSaved:", out)


if __name__ == "__main__":
    main()
