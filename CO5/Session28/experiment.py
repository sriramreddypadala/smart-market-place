"""Session 28 – experiment.py: Sketch join size & MinHash+HLL set overlap accuracy."""
import csv
import random
from pathlib import Path
from stream_joins_sets import exact_join_size, sketch_join_size, estimate_set_overlap


def main():
    rng = random.Random(42)
    vocab = [f"P-{i}" for i in range(1, 101)]
    w = [1.0 / (i ** 1.2) for i in range(1, 101)]
    views = rng.choices(vocab, weights=w, k=4000)
    purchases = rng.choices(vocab, weights=w, k=1500)
    ex_join = exact_join_size(views, purchases)

    set_a = {f"u-{i}" for i in range(1, 1001)}
    set_b = {f"u-{i}" for i in range(601, 1601)}
    ov = estimate_set_overlap(set_a, set_b, p=10, num_hashes=128)

    rows = []
    for eps in [0.02, 0.01, 0.005]:
        est_join = sketch_join_size(views, purchases, eps=eps, delta=0.01)
        rows.append({
            "cms_epsilon": eps,
            "exact_join_size": ex_join,
            "sketch_join_size": est_join,
            "join_rel_err_pct": round(abs(est_join - ex_join) / ex_join * 100, 2),
            "exact_union": ov["exact_union"],
            "est_union": ov["est_union"],
            "exact_inter": ov["exact_intersection"],
            "est_inter": ov["est_intersection"],
        })

    headers = list(rows[0].keys())
    print(" | ".join(headers))
    for r in rows:
        print(" | ".join(str(r[h]) for h in headers))

    out = Path(__file__).resolve().parents[2] / "benchmarks" / "session28_results.csv"
    out.parent.mkdir(exist_ok=True)
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=headers)
        w.writeheader()
        w.writerows(rows)
    print("\nSaved:", out)


if __name__ == "__main__":
    main()
