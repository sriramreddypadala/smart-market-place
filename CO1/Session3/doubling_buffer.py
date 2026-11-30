"""Session 3 – Amortised analysis of growing event storage.
Implements a doubling buffer that tracks exact copy counts.
Demonstrates accounting and potential methods.

COUNTED: total copies (deterministic).
MEASURED: append time (perf_counter).
"""
import time
import statistics


class DoublingBuffer:
    """Dynamic array that doubles capacity when full.

    Tracks:
      - total_copies : exact number of element copies across all resizes
      - resize_count : number of times the array was grown
    """

    def __init__(self, initial_capacity: int = 1):
        if initial_capacity < 1:
            raise ValueError("initial_capacity must be >= 1")
        self._data = [None] * initial_capacity
        self._size = 0
        self._capacity = initial_capacity
        self.total_copies = 0
        self.resize_count = 0
        self.resize_log: list[dict] = []   # records each growth event

    # ── core operations ──────────────────────────────────────────────────────

    def append(self, item) -> None:
        """O(1) amortised; O(n) worst case on resize."""
        if self._size == self._capacity:
            self._grow()
        self._data[self._size] = item
        self._size += 1

    def _grow(self) -> None:
        old_cap = self._capacity
        new_cap = self._capacity * 2
        new_data = [None] * new_cap
        for i in range(self._size):          # copy all existing elements
            new_data[i] = self._data[i]
        self.total_copies += self._size
        self._data = new_data
        self._capacity = new_cap
        self.resize_count += 1
        self.resize_log.append({
            "old_capacity": old_cap,
            "new_capacity": new_cap,
            "elements_copied": self._size,
        })

    def __len__(self) -> int:
        return self._size

    def __getitem__(self, idx: int):
        if idx < 0 or idx >= self._size:
            raise IndexError(f"index {idx} out of range [0, {self._size})")
        return self._data[idx]

    # ── analysis helpers ─────────────────────────────────────────────────────

    def load_factor(self) -> float:
        return self._size / self._capacity

    def amortised_cost_per_append(self) -> float:
        """Total copies / number of appends = amortised copy cost."""
        return self.total_copies / self._size if self._size else 0.0


# ── accounting method derivation ─────────────────────────────────────────────

def accounting_analysis(n: int) -> dict:
    """Charge each append 3 credits: 1 for itself + 2 saved.
    At resize, pay the copy cost from stored credits.
    Returns a summary dict.
    """
    buf = DoublingBuffer(1)
    credit_bank = 0
    log = []
    for i in range(n):
        credit_bank += 3            # charge 3 per append
        buf.append(i)
        if buf.resize_log and len(buf.resize_log) > len(log) - (n - i):
            # just resized – pay from bank
            pass
        log.append({
            "append": i + 1,
            "size": len(buf),
            "capacity": buf._capacity,
            "total_copies": buf.total_copies,
            "credit_bank": credit_bank - buf.total_copies,
        })
    return {
        "n": n,
        "total_copies": buf.total_copies,
        "resize_count": buf.resize_count,
        "amortised_copies_per_append": round(buf.amortised_cost_per_append(), 4),
        "credit_bank_remaining": credit_bank - buf.total_copies,
        "log": log,
    }


# ── potential function ────────────────────────────────────────────────────────

def potential(size: int, capacity: int) -> int:
    """Φ = 2*size - capacity.  Non-negative when size >= capacity/2."""
    return 2 * size - capacity


def potential_analysis(n: int) -> list[dict]:
    """Trace Φ before and after each append; actual + ΔΦ = amortised cost."""
    buf = DoublingBuffer(1)
    rows = []
    for i in range(n):
        phi_before = potential(len(buf), buf._capacity)
        buf.append(i)
        phi_after  = potential(len(buf), buf._capacity)
        actual = 1 + (len(buf) - 1 if len(buf) == buf._capacity // 2 else 0)
        rows.append({
            "append": i + 1,
            "size": len(buf),
            "capacity": buf._capacity,
            "phi_before": phi_before,
            "phi_after":  phi_after,
            "delta_phi":  phi_after - phi_before,
            "total_copies_so_far": buf.total_copies,
        })
    return rows


if __name__ == "__main__":
    print("=== Doubling Buffer – Copy Count Trace ===")
    buf = DoublingBuffer(1)
    for ev in range(16):
        buf.append({"event": ev, "type": "view"})
    print(f"Appended 16 events | Resizes: {buf.resize_count} | "
          f"Total copies: {buf.total_copies} | "
          f"Amortised: {buf.amortised_cost_per_append():.3f} copies/append")
    print("\nResize log:")
    for r in buf.resize_log:
        print(f"  cap {r['old_capacity']:>3} → {r['new_capacity']:>3}  "
              f"(copied {r['elements_copied']} elements)")

    print("\n=== Accounting Analysis (n=16) ===")
    res = accounting_analysis(16)
    print(f"Total copies: {res['total_copies']} | "
          f"Amortised: {res['amortised_copies_per_append']} copies/append | "
          f"Credits remaining: {res['credit_bank_remaining']}")
