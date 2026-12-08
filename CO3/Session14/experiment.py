"""Session 14 – experiment.py: HyperLogLog accuracy vs memory & merge test."""
import csv
import random
from pathlib import Path
from hyperloglog import HyperLogLog


def main():
    rows = []
    precisions = [6, 8, 10, 12]
    true_distinct = 5000
    total_events = 20000
    seeds = [11, 22, 42]

    for p in precisions:
        errs = []
        last_est = 0
        mem = 0
        for seed in seeds:
            rng = random.Random(seed)
            hll = HyperLogLog(p=p, seed=seed)
            exact = set()
            for _ in range(total_events):
                uid = f"anon-{rng.randint(1, true_distinct)}"
                hll.add(uid)
                exact.add(uid)
            est = hll.count()
            last_est = round(est, 1)
            mem = hll.memory_bytes()
            errs.append(abs(est - len(exact)) / len(exact) * 100)

        # Tiny-cardinality check (n=25)
        tiny_hll = HyperLogLog(p=p, seed=42)
        for i in range(25):
            tiny_hll.add(f"tiny-{i}")
        tiny_err = abs(tiny_hll.count() - 25) / 25 * 100

        # Merge test across 2 overlapping partitions
        h1 = HyperLogLog(p=p, seed=42)
        h2 = HyperLogLog(p=p, seed=42)
        for i in range(1, 3001):
            h1.add(f"u-{i}")
        for i in range(2001, 5001):
            h2.add(f"u-{i}")
        merged = h1.merge(h2)
        merge_err = abs(merged.count() - 5000) / 5000 * 100

        rows.append({
            "precision_p": p,
            "registers_m": 1 << p,
            "memory_bytes": mem,
            "exact_distinct": len(exact),
            "sample_estimate": last_est,
            "mean_rel_error_pct": round(sum(errs) / len(errs), 2),
            "theory_std_err_pct": round(104.0 / ((1 << p) ** 0.5), 2),
            "tiny_n25_err_pct": round(tiny_err, 2),
            "merge_err_pct": round(merge_err, 2),
        })

    headers = list(rows[0].keys())
    print(" | ".join(headers))
    for r in rows:
        print(" | ".join(str(r[h]) for h in headers))

    out = Path(__file__).resolve().parents[2] / "benchmarks" / "session14_results.csv"
    out.parent.mkdir(exist_ok=True)
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=headers)
        w.writeheader()
        w.writerows(rows)
    print("\nSaved:", out)


if __name__ == "__main__":
    main()
