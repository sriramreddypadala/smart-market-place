"""Session 16 – experiment.py: t-digest compression vs p50/p95/p99 accuracy."""
import csv
import random
from pathlib import Path
from tdigest import TDigest, exact_quantile


def main():
    rng = random.Random(42)
    latencies = [
        max(1.0, rng.gauss(18, 4) if rng.random() < 0.93 else rng.uniform(90, 420))
        for _ in range(10_000)
    ]
    sorted_lat = sorted(latencies)
    ex_p50 = exact_quantile(sorted_lat, 0.50)
    ex_p95 = exact_quantile(sorted_lat, 0.95)
    ex_p99 = exact_quantile(sorted_lat, 0.99)

    rows = []
    for comp in [20, 50, 100, 200]:
        td = TDigest(compression=comp)
        for v in latencies:
            td.add(v)
        ap_p50 = td.quantile(0.50)
        ap_p95 = td.quantile(0.95)
        ap_p99 = td.quantile(0.99)
        rows.append({
            "compression": comp,
            "centroids": td.num_centroids,
            "memory_bytes": td.memory_bytes(),
            "exact_p50_ms": round(ex_p50, 2),
            "td_p50_ms": round(ap_p50, 2),
            "p50_err_ms": round(abs(ap_p50 - ex_p50), 2),
            "exact_p95_ms": round(ex_p95, 2),
            "td_p95_ms": round(ap_p95, 2),
            "p95_err_ms": round(abs(ap_p95 - ex_p95), 2),
            "exact_p99_ms": round(ex_p99, 2),
            "td_p99_ms": round(ap_p99, 2),
            "p99_err_ms": round(abs(ap_p99 - ex_p99), 2),
        })

    headers = list(rows[0].keys())
    print(" | ".join(headers))
    for r in rows:
        print(" | ".join(str(r[h]) for h in headers))

    out = Path(__file__).resolve().parents[2] / "benchmarks" / "session16_results.csv"
    out.parent.mkdir(exist_ok=True)
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=headers)
        w.writeheader()
        w.writerows(rows)
    print("\nSaved:", out)


if __name__ == "__main__":
    main()
