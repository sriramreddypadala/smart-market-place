"""Session 15 – experiment.py: Skewed query stream Count-Min Sketch evaluation."""
import csv
import random
from collections import Counter
from pathlib import Path
from count_min_sketch import CountMinSketch


def main():
    rng = random.Random(42)
    vocab = [f"query-{i}" for i in range(1, 501)]
    # Zipf-like skewed probabilities
    weights = [1.0 / (i ** 1.2) for i in range(1, 501)]
    stream = rng.choices(vocab, weights=weights, k=10_000)
    stream.append("rare-collided-query")
    exact = Counter(stream)

    rows = []
    configs = [(0.02, 0.05), (0.01, 0.01), (0.005, 0.005), (0.002, 0.001)]
    for eps, delta in configs:
        cms = CountMinSketch.from_error_bounds(eps, delta, seed=42)
        for q in stream:
            cms.update(q)

        # Verify one-sided error guarantee on all observed queries
        all_non_under = all(cms.query(q) >= exact[q] for q in exact)
        top_err = abs(cms.query("query-1") - exact["query-1"])
        rare_err = abs(cms.query("rare-collided-query") - exact["rare-collided-query"])
        max_allowable = round(eps * cms.total_count, 2)
        mean_abs_err = round(sum(cms.query(q) - exact[q] for q in vocab[:50]) / 50, 2)

        rows.append({
            "epsilon": eps,
            "delta": delta,
            "width": cms.width,
            "depth": cms.depth,
            "memory_bytes": cms.memory_bytes(),
            "top_query_err": top_err,
            "rare_query_err": rare_err,
            "mean_top50_err": mean_abs_err,
            "eps_N_bound": max_allowable,
            "one_sided_ok": all_non_under,
        })

    headers = list(rows[0].keys())
    print(" | ".join(headers))
    for r in rows:
        print(" | ".join(str(r[h]) for h in headers))

    out = Path(__file__).resolve().parents[2] / "benchmarks" / "session15_results.csv"
    out.parent.mkdir(exist_ok=True)
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=headers)
        w.writeheader()
        w.writerows(rows)
    print("\nSaved:", out)


if __name__ == "__main__":
    main()
