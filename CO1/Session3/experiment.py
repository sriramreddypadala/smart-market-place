"""Session 3 – experiment.py"""
import csv, sys, platform, time, statistics
from pathlib import Path
from doubling_buffer import DoublingBuffer, accounting_analysis, potential_analysis

SIZES = [16, 64, 256, 1024]
TRIALS = 500

def time_appends(n):
    samples = []
    for _ in range(TRIALS):
        buf = DoublingBuffer(1)
        t0 = time.perf_counter()
        for i in range(n): buf.append(i)
        samples.append(time.perf_counter() - t0)
    return round(statistics.median(samples)*1e6, 2)

def main():
    rows = []
    for n in SIZES:
        buf = DoublingBuffer(1)
        for i in range(n): buf.append(i)
        t = time_appends(n)
        rows.append({
            "n": n,
            "resize_count": buf.resize_count,
            "total_copies": buf.total_copies,
            "amortised_copies": round(buf.amortised_cost_per_append(), 4),
            "median_time_us": t,
            "time_per_append_us": round(t/n, 4),
        })

    print(f"Python {sys.version.split()[0]} | {platform.platform()} | {TRIALS} trials\n")
    h = list(rows[0].keys())
    print(" | ".join(h))
    for r in rows: print(" | ".join(str(r[k]) for k in h))

    out = Path(__file__).resolve().parents[2] / "benchmarks" / "session3_results.csv"
    out.parent.mkdir(exist_ok=True)
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=h); w.writeheader(); w.writerows(rows)
    print("\nSaved:", out)

if __name__ == "__main__":
    main()
