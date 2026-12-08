"""Session 29 – experiment.py: LRU vs OPT competitive ratio & concept drift delay."""
import csv
import random
from pathlib import Path
from online_drift import LRUCache, offline_opt_faults, DriftDetector


def main():
    rng = random.Random(42)
    # Paging sequence with locality + shift
    seq = [rng.choice(["Laptop", "Phone", "Tablet", "Monitor"]) for _ in range(150)]
    seq += [rng.choice(["Headphones", "Keyboard", "Camera", "Watch"]) for _ in range(150)]

    rows = []
    # Sweep cache sizes and drift thresholds
    for cap, thresh in [(2, 0.15), (3, 0.25), (4, 0.35)]:
        lru = LRUCache(capacity=cap)
        for k in seq:
            lru.access(k)
        opt_f = offline_opt_faults(seq, capacity=cap)

        # Drift stream: steps 0..199 Laptop=70%, steps 200..399 Laptop=20%
        shift_at = 200
        stream = [
            "Laptop" if (i < shift_at and rng.random() < 0.70) or (i >= shift_at and rng.random() < 0.20) else "Phone"
            for i in range(400)
        ]
        dd = DriftDetector(target_label="Laptop", window=40, threshold_drop=thresh)
        for i, lbl in enumerate(stream):
            dd.update(i, lbl)
        false_alarms = sum(1 for a in dd.alarms if a < shift_at)
        true_alarms = [a for a in dd.alarms if a >= shift_at]
        delay = (true_alarms[0] - shift_at) if true_alarms else -1

        rows.append({
            "cache_capacity": cap,
            "lru_faults": lru.faults,
            "opt_faults": opt_f,
            "competitive_ratio": round(lru.faults / max(1, opt_f), 2),
            "lru_hit_rate": round(lru.hits / len(seq), 3),
            "drift_threshold": thresh,
            "detection_delay_steps": delay,
            "false_alarms": false_alarms,
        })

    headers = list(rows[0].keys())
    print(" | ".join(headers))
    for r in rows:
        print(" | ".join(str(r[h]) for h in headers))

    out = Path(__file__).resolve().parents[2] / "benchmarks" / "session29_results.csv"
    out.parent.mkdir(exist_ok=True)
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=headers)
        w.writeheader()
        w.writerows(rows)
    print("\nSaved:", out)


if __name__ == "__main__":
    main()
