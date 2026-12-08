"""Session 25 – Streaming model and bounded state.
Module 5: Streaming and Online Algorithms (CO5)

Implements a single-pass event generator (search/view/purchase with anonymous user_id)
and bounded-memory analytics processor reusing Module 3 summaries (HLL, CountMin, TDigest, SpaceSaving),
contrasting O(1) bounded analytics memory against O(N) exact retained event history.
"""
from __future__ import annotations
import random
import sys
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "CO3" / "Session14"))
sys.path.insert(0, str(ROOT / "CO3" / "Session15"))
sys.path.insert(0, str(ROOT / "CO3" / "Session16"))
sys.path.insert(0, str(ROOT / "CO3" / "Session18"))

from hyperloglog import HyperLogLog
from count_min_sketch import CountMinSketch
from tdigest import TDigest
from heavy_hitters import SpaceSaving


@dataclass(frozen=True)
class Event:
    event_id: str
    timestamp: int
    event_type: str  # 'search' | 'view' | 'purchase'
    user_id: str
    product_id: int
    query: str
    latency_ms: float


def event_stream(n_events: int, seed: int = 42, start_ts: int = 1000):
    """Single-pass generator yielding synthetic marketplace events without retaining history."""
    rng = random.Random(seed)
    queries = ["laptop", "lightweight laptop", "smartphone", "headphones", "gaming laptop", "tablet", "monitor"]
    q_weights = [35, 25, 18, 8, 6, 4, 4]
    ev_types = ["search", "view", "purchase"]
    ev_weights = [50, 40, 10]
    for i in range(n_events):
        ts = start_ts + i
        etype = rng.choices(ev_types, weights=ev_weights)[0]
        uid = f"anon-{rng.randint(1, max(50, n_events // 5))}"
        pid = rng.randint(1, 1000)
        q = rng.choices(queries, weights=q_weights)[0]
        lat = max(1.0, rng.gauss(16, 4) if rng.random() < 0.94 else rng.uniform(75, 260))
        yield Event(f"ev-{i}", ts, etype, uid, pid, q, round(lat, 2))


class BoundedStreamProcessor:
    """Single-pass streaming aggregator with strictly O(1) bounded analytics state."""

    def __init__(self, hll_p: int = 10, cms_eps: float = 0.01, cms_delta: float = 0.01, hh_k: int = 16):
        self.hll = HyperLogLog(p=hll_p, seed=42)
        self.cms = CountMinSketch.from_error_bounds(cms_eps, cms_delta, seed=42)
        self.tdigest = TDigest(compression=100)
        self.heavy = SpaceSaving(k=hh_k)
        self.events_processed = 0

    def process(self, ev: Event) -> None:
        self.events_processed += 1
        self.hll.add(ev.user_id)
        self.cms.update(ev.query)
        self.tdigest.add(ev.latency_ms)
        self.heavy.update(f"P-{ev.product_id}")

    def state_bytes(self) -> int:
        return (
            self.hll.memory_bytes()
            + self.cms.memory_bytes()
            + self.tdigest.memory_bytes()
            + self.heavy.memory_slots() * 48
        )


if __name__ == "__main__":
    proc = BoundedStreamProcessor()
    for ev in event_stream(5000):
        proc.process(ev)
    print(f"Processed {proc.events_processed} events in 1 pass | "
          f"Bounded state = {proc.state_bytes()} bytes | "
          f"Est unique users = {round(proc.hll.count())} | "
          f"p95 latency = {proc.tdigest.quantile(0.95):.2f} ms")
