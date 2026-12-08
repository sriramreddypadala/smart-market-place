"""Session 30 – milestone_m5.py: M5 Streaming Pipeline Fault-Case & Burst Benchmark."""
import csv
import random
import time
from pathlib import Path
from realtime_pipeline import RealTimeAnalyticsPipeline
from stream_model import Event


def main():
    rng = random.Random(42)
    pipe = RealTimeAnalyticsPipeline(window_sec=120)

    # Phase 1: Normal stream (laptop dominant)
    # Phase 2: Burst + distribution shift (headphones dominant) + injected duplicates & late events
    events = []
    for i in range(1500):
        ts = 1000 + i
        q = "laptop" if rng.random() < 0.65 else rng.choice(["smartphone", "tablet"])
        events.append(Event(f"ev-{i}", ts, "search", f"u-{rng.randint(1, 300)}", rng.randint(1, 500), q, rng.uniform(10, 28)))

    for i in range(1500, 3000):
        ts = 2500 + (i - 1500) // 3  # burst: 3x event rate
        q = "headphones" if rng.random() < 0.70 else "laptop"
        events.append(Event(f"ev-{i}", ts, "search", f"u-{rng.randint(1, 500)}", rng.randint(1, 500), q, rng.uniform(25, 110)))

    # Inject 50 duplicate events and 40 late events
    dups = [events[i] for i in range(2800, 2850)]
    lates = [Event(f"late-{i}", 1005, "view", "u-999", 10, "tablet", 15.0) for i in range(40)]
    all_events = events + dups + lates

    t0 = time.perf_counter()
    for ev in all_events:
        pipe.ingest(ev)
    elapsed_ms = round((time.perf_counter() - t0) * 1000, 2)
    snap = pipe.snapshot()

    rows = [{
        "total_input_events": len(all_events),
        "accepted": snap["accepted"],
        "duplicates_dropped": snap["duplicates_dropped"],
        "late_dropped": snap["late_dropped"],
        "lifetime_users_hll": snap["lifetime_unique_users"],
        "recent_users_hll": snap["recent_unique_users"],
        "p95_latency_ms": snap["p95_latency_ms"],
        "top_recent_query": snap["top_recent_query"][0] if snap["top_recent_query"] else "",
        "drift_triggered_at": snap["drift_triggered_at"] or -1,
        "state_bytes": snap["state_bytes"],
        "elapsed_ms": elapsed_ms,
    }]

    headers = list(rows[0].keys())
    print(" | ".join(headers))
    for r in rows:
        print(" | ".join(str(r[h]) for h in headers))

    out = Path(__file__).resolve().parents[2] / "benchmarks" / "session30_m5_results.csv"
    out.parent.mkdir(exist_ok=True)
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=headers)
        w.writeheader()
        w.writerows(rows)
    print("\nSaved:", out)


if __name__ == "__main__":
    main()
