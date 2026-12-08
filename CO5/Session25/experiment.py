"""Session 25 – experiment.py: Bounded analytics state vs raw event retention."""
import csv
import time
from pathlib import Path
from stream_model import event_stream, BoundedStreamProcessor


def main():
    rows = []
    for n_events in [1000, 5000, 15000, 30000]:
        proc = BoundedStreamProcessor()
        t0 = time.perf_counter()
        for ev in event_stream(n_events, seed=42):
            proc.process(ev)
        elapsed_ms = round((time.perf_counter() - t0) * 1000, 2)
        raw_est_bytes = n_events * 160  # approx per Event object + strings
        bounded_bytes = proc.state_bytes()
        rows.append({
            "stream_events": n_events,
            "bounded_state_bytes": bounded_bytes,
            "raw_retained_bytes": raw_est_bytes,
            "memory_ratio_raw_to_bounded": round(raw_est_bytes / bounded_bytes, 2),
            "throughput_eps": round(n_events / max(1e-6, elapsed_ms / 1000.0)),
            "est_unique_users": round(proc.hll.count()),
            "p95_ms": round(proc.tdigest.quantile(0.95), 2),
        })

    headers = list(rows[0].keys())
    print(" | ".join(headers))
    for r in rows:
        print(" | ".join(str(r[h]) for h in headers))

    out = Path(__file__).resolve().parents[2] / "benchmarks" / "session25_results.csv"
    out.parent.mkdir(exist_ok=True)
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=headers)
        w.writeheader()
        w.writerows(rows)
    print("\nSaved:", out)


if __name__ == "__main__":
    main()
