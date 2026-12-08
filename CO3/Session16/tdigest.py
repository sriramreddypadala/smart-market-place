"""Session 16 – Latency percentiles with t-digest.
Module 3: Probabilistic Data Structures (CO3)

Implements a centroid-based merging t-digest for streaming quantile estimation
(p50, p95, p99) with high accuracy in the tails (empirical accuracy, not universal strict bound).
"""
from __future__ import annotations
import bisect
import math


class TDigest:
    """Merging t-digest with k1 scale function (arcsine scaling for tail accuracy)."""

    def __init__(self, compression: float = 100.0):
        self.compression = float(compression)
        self._centroids: list[list[float]] = []  # [mean, count]
        self._buffer: list[float] = []
        self._buffer_limit = max(20, int(compression * 5))
        self.total_count = 0

    def _scale_k(self, q: float) -> float:
        q = min(max(q, 1e-12), 1.0 - 1e-12)
        return (self.compression / (2.0 * math.pi)) * math.asin(2.0 * q - 1.0)

    def add(self, value: float, weight: float = 1.0) -> None:
        self._buffer.append((float(value), float(weight)))
        self.total_count += weight
        if len(self._buffer) >= self._buffer_limit:
            self._compress()

    def _compress(self) -> None:
        if not self._buffer and len(self._centroids) <= self.compression:
            return
        combined = [[m, c] for m, c in self._centroids] + [[v, w] for v, w in self._buffer]
        self._buffer.clear()
        combined.sort(key=lambda x: x[0])

        merged: list[list[float]] = []
        total_w = sum(c[1] for c in combined)
        if total_w == 0:
            self._centroids = []
            return

        cur_mean, cur_w = combined[0]
        weight_so_far = 0.0
        k_limit = self._scale_k(0.0) + 1.0

        for mean, w in combined[1:]:
            proposed_w = cur_w + w
            q_end = (weight_so_far + proposed_w) / total_w
            if self._scale_k(q_end) <= k_limit:
                cur_mean = (cur_mean * cur_w + mean * w) / proposed_w
                cur_w = proposed_w
            else:
                merged.append([cur_mean, cur_w])
                weight_so_far += cur_w
                k_limit = self._scale_k(weight_so_far / total_w) + 1.0
                cur_mean, cur_w = mean, w
        merged.append([cur_mean, cur_w])
        self._centroids = merged

    def quantile(self, q: float) -> float:
        """Estimate quantile q in [0, 1] using piecewise linear interpolation between centroids."""
        self._compress()
        if not self._centroids:
            return 0.0
        if len(self._centroids) == 1:
            return self._centroids[0][0]
        q = min(max(q, 0.0), 1.0)
        if q == 0.0:
            return self._centroids[0][0]
        if q == 1.0:
            return self._centroids[-1][0]

        n = sum(c[1] for c in self._centroids)
        target = q * n
        cum = 0.0
        prev_mean = self._centroids[0][0]
        prev_mid = 0.0

        for i, (mean, w) in enumerate(self._centroids):
            mid = cum + w / 2.0
            if target <= mid:
                if i == 0:
                    return mean
                frac = (target - prev_mid) / max(1e-12, (mid - prev_mid))
                return prev_mean + frac * (mean - prev_mean)
            prev_mean = mean
            prev_mid = mid
            cum += w
        return self._centroids[-1][0]

    @property
    def num_centroids(self) -> int:
        self._compress()
        return len(self._centroids)

    def memory_bytes(self) -> int:
        return self.num_centroids * 16


def exact_quantile(sorted_vals: list[float], q: float) -> float:
    """Linear-interpolated exact quantile (numpy/standard convention)."""
    if not sorted_vals:
        return 0.0
    pos = q * (len(sorted_vals) - 1)
    lo = int(math.floor(pos))
    hi = min(len(sorted_vals) - 1, lo + 1)
    frac = pos - lo
    return sorted_vals[lo] + frac * (sorted_vals[hi] - sorted_vals[lo])


if __name__ == "__main__":
    import random
    rng = random.Random(42)
    # 95% fast queries (~15 ms), 5% slow tail queries (80-350 ms)
    latencies = [rng.gauss(15, 3) if rng.random() < 0.95 else rng.uniform(80, 350) for _ in range(5000)]
    latencies = [max(1.0, x) for x in latencies]
    td = TDigest(compression=100)
    for x in latencies:
        td.add(x)
    s = sorted(latencies)
    for q_label, q in [("p50", 0.50), ("p95", 0.95), ("p99", 0.99)]:
        ex = exact_quantile(s, q)
        ap = td.quantile(q)
        print(f"{q_label}: exact={ex:.2f} ms, t-digest={ap:.2f} ms, abs_err={abs(ap-ex):.2f} ms")
    print(f"Centroids stored: {td.num_centroids} vs {len(latencies)} raw values")
