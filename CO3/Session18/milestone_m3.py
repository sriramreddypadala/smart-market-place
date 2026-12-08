"""Session 18 – milestone_m3.py: M3 Probabilistic Data Structures Benchmark & Report."""
import csv
import random
from collections import Counter
from pathlib import Path
from heavy_hitters import MisraGries, SpaceSaving


def main():
    rng = random.Random(42)
    items = [f"Prod-{i}" for i in range(1, 301)]
    weights = [1.0 / (i ** 1.35) for i in range(1, 301)]
    stream = rng.choices(items, weights=weights, k=15_000)
    exact = Counter(stream)
    exact_top5 = [k for k, _ in exact.most_common(5)]

    rows = []
    for k in [5, 10, 20, 40]:
        mg = MisraGries(k=k)
        ss = SpaceSaving(k=k)
        for x in stream:
            mg.update(x)
            ss.update(x)

        mg_top5 = [x for x, _ in mg.top(5)]
        ss_top5 = [x for x, _, _ in ss.top(5)]
        mg_rec5 = len(set(mg_top5) & set(exact_top5)) / 5.0
        ss_rec5 = len(set(ss_top5) & set(exact_top5)) / 5.0

        mg_top1_err = abs(dict(mg.top()).get(exact_top5[0], 0) - exact[exact_top5[0]])
        ss_top1_err = abs(ss.counts.get(exact_top5[0], 0) - exact[exact_top5[0]])

        rows.append({
            "k_counters": k,
            "stream_len": len(stream),
            "threshold_N_over_k": round(len(stream) / k, 1),
            "mg_top5_recall": round(mg_rec5, 2),
            "ss_top5_recall": round(ss_rec5, 2),
            "mg_top1_err": mg_top1_err,
            "ss_top1_err": ss_top1_err,
            "exact_top1": exact_top5[0],
        })

    headers = list(rows[0].keys())
    print(" | ".join(headers))
    for r in rows:
        print(" | ".join(str(r[h]) for h in headers))

    out = Path(__file__).resolve().parents[2] / "benchmarks" / "session18_m3_results.csv"
    out.parent.mkdir(exist_ok=True)
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=headers)
        w.writeheader()
        w.writerows(rows)
    print("\nSaved:", out)


if __name__ == "__main__":
    main()
