"""Session 30 – Real-time pipeline integration (Milestone M5).
Module 5: Streaming and Online Algorithms (CO5)

Integrates bounded event replay, Bloom deduplication for duplicate event IDs,
late-event watermark policy, sliding window trends, HLL distincts, t-digest latency,
and concept-drift alerting under burst + distribution shift.
"""
from __future__ import annotations
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "CO3" / "Session13"))
sys.path.insert(0, str(ROOT / "CO5" / "Session25"))
sys.path.insert(0, str(ROOT / "CO5" / "Session26"))
sys.path.insert(0, str(ROOT / "CO5" / "Session27"))
sys.path.insert(0, str(ROOT / "CO5" / "Session29"))

from bloom_filters import BloomFilter
from stream_model import Event, BoundedStreamProcessor
from windows_reservoir import SlidingWindowCounter, ReservoirSampler
from streaming_distinct import WindowedBucketedHLL
from online_drift import DriftDetector


class RealTimeAnalyticsPipeline:
    """End-to-end M5 streaming pipeline with explicit dedup & late-event policy."""

    def __init__(self, window_sec: int = 120):
        self.window_sec = window_sec
        self.dedup_filter = BloomFilter(expected_items=20_000, false_positive_rate=0.005)
        self.exact_seen_recent: set[str] = set()  # small recent-id check for exact dedup safety
        self.proc = BoundedStreamProcessor()
        self.win_trends = SlidingWindowCounter(window_size=window_sec)
        self.win_users = WindowedBucketedHLL(window_sec=window_sec, bucket_sec=20, p=10)
        self.reservoir = ReservoirSampler(k=50, seed=42)
        self.drift = DriftDetector(target_label="laptop", window=80, threshold_drop=0.20)
        self.max_ts = 0
        self.duplicates_dropped = 0
        self.late_dropped = 0
        self.drift_triggered_at: int | None = None

    def ingest(self, ev: Event) -> str:
        """Process a single event. Returns 'accepted' | 'duplicate' | 'late'."""
        if ev.event_id in self.dedup_filter and ev.event_id in self.exact_seen_recent:
            self.duplicates_dropped += 1
            return "duplicate"
        if self.max_ts > 0 and ev.timestamp < self.max_ts - self.window_sec + 1:
            self.late_dropped += 1
            return "late"

        if ev.timestamp > self.max_ts:
            self.max_ts = ev.timestamp

        self.dedup_filter.add(ev.event_id)
        self.exact_seen_recent.add(ev.event_id)
        if len(self.exact_seen_recent) > 2000:
            self.exact_seen_recent.clear()

        self.proc.process(ev)
        self.win_trends.add(ev.timestamp, ev.query)
        self.win_users.add(ev.timestamp, ev.user_id)
        self.reservoir.add(ev)
        if self.drift.update(self.proc.events_processed, ev.query) and self.drift_triggered_at is None:
            self.drift_triggered_at = self.proc.events_processed
        return "accepted"

    def snapshot(self) -> dict:
        return {
            "accepted": self.proc.events_processed,
            "duplicates_dropped": self.duplicates_dropped,
            "late_dropped": self.late_dropped,
            "lifetime_unique_users": round(self.proc.hll.count()),
            "recent_unique_users": round(self.win_users.count_recent()),
            "p95_latency_ms": round(self.proc.tdigest.quantile(0.95), 2),
            "top_recent_query": self.win_trends.top(1)[0] if self.win_trends.top(1) else None,
            "drift_triggered_at": self.drift_triggered_at,
            "state_bytes": self.proc.state_bytes() + self.dedup_filter.memory_bytes(),
        }
