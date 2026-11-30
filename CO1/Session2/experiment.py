"""Session 2 – experiment.py
Runs contiguous vs indirect access at three catalogue sizes,
saves results to benchmarks/session2_results.csv.
"""
import csv, statistics, time, sys, platform
from pathlib import Path
from memory_layout import build_contiguous, build_indirect, scan_contiguous, scan_indirect, scan_branch_heavy, scan_branch_light, TRIALS

SIZES = [1_000, 5_000, 10_000]


def time_fn(fn, *args):
    s = []
    for _ in range(TRIALS):
        t0 = time.perf_counter()
        fn(*args)
        s.append(time.perf_counter() - t0)
    return round(statistics.median(s) * 1e6, 2), round(min(s) * 1e6, 2)


def main():
    rows = []
    for n in SIZES:
        cont  = build_contiguous(n)
        indir = build_indirect(cont)
        t_cont,  _ = time_fn(scan_contiguous,    cont)
        t_indir, _ = time_fn(scan_indirect,      indir)
        t_bh,    _ = time_fn(scan_branch_heavy,  cont)
        t_bl,    _ = time_fn(scan_branch_light,  cont)
        rows.append({
            "n": n,
            "contiguous_us": t_cont,
            "indirect_us":   t_indir,
            "slowdown_ratio": round(t_indir / t_cont, 3),
            "branch_heavy_us": t_bh,
            "branch_light_us": t_bl,
        })

    print(f"Python {sys.version.split()[0]} | {platform.platform()} | {TRIALS} trials\n")
    headers = list(rows[0].keys())
    print(" | ".join(headers))
    for r in rows:
        print(" | ".join(str(r[h]) for h in headers))

    out = Path(__file__).resolve().parents[2] / "benchmarks" / "session2_results.csv"
    out.parent.mkdir(exist_ok=True)
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=headers)
        w.writeheader(); w.writerows(rows)
    print("\nSaved:", out)


if __name__ == "__main__":
    main()
