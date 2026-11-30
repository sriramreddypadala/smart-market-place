"""Session 2 – Hardware performance bottlenecks.
Compares contiguous (array) vs indirect (pointer-list) memory access
on the same catalogue data to demonstrate cache effects.

MEASURED: wall-clock time (perf_counter, median of TRIALS runs).
"""
import time
import statistics
import random
from dataclasses import dataclass

TRIALS = 200


@dataclass
class Product:
    product_id: int
    title: str
    category: str
    price: int
    stock: int


# ── build dataset ────────────────────────────────────────────────────────────

def build_contiguous(n: int, seed: int = 42) -> list:
    """Products stored sequentially in a plain list (cache-friendly)."""
    rng = random.Random(seed)
    cats = ["Laptop", "Smartphone", "Tablet", "Headphones", "Monitor"]
    return [
        Product(i, f"Product {i}", rng.choice(cats),
                rng.randint(1000, 120_000), rng.randint(0, 50))
        for i in range(1, n + 1)
    ]


def build_indirect(contiguous: list) -> list:
    """Same objects but accessed through a randomly-shuffled index list
    (simulates pointer indirection / scattered heap allocation)."""
    indices = list(range(len(contiguous)))
    random.Random(99).shuffle(indices)
    return [contiguous[i] for i in indices]   # references in random order


# ── scan functions ────────────────────────────────────────────────────────────

def scan_contiguous(products: list, max_price: int = 60_000) -> int:
    """Sum stock of affordable products (sequential access)."""
    total = 0
    for p in products:
        if p.price <= max_price:
            total += p.stock
    return total


def scan_indirect(refs: list, max_price: int = 60_000) -> int:
    """Same logic but object order is shuffled (indirect/scattered access)."""
    total = 0
    for p in refs:
        if p.price <= max_price:
            total += p.stock
    return total


# ── timing helper ─────────────────────────────────────────────────────────────

def median_us(fn, *args) -> float:
    samples = []
    for _ in range(TRIALS):
        t0 = time.perf_counter()
        fn(*args)
        samples.append(time.perf_counter() - t0)
    return round(statistics.median(samples) * 1e6, 2)


# ── branch-heavy vs branch-light ─────────────────────────────────────────────

def scan_branch_heavy(products: list) -> int:
    """Many unpredictable branches (alternating conditions)."""
    total = 0
    for p in products:
        if p.category == "Laptop":
            if p.price < 50_000:
                if p.stock > 5:
                    total += 1
        elif p.category == "Smartphone":
            if p.price < 30_000:
                total += 1
    return total


def scan_branch_light(products: list) -> int:
    """Single predictable branch (almost always True for in-stock)."""
    return sum(1 for p in products if p.stock > 0)


if __name__ == "__main__":
    print("Session 2 – Memory Layout & Branch Prediction Demo\n")
    for n in [1_000, 10_000]:
        cont = build_contiguous(n)
        indir = build_indirect(cont)

        t_cont  = median_us(scan_contiguous, cont)
        t_indir = median_us(scan_indirect,   indir)
        t_bh    = median_us(scan_branch_heavy, cont)
        t_bl    = median_us(scan_branch_light, cont)

        # sanity: both scans return same stock total
        assert scan_contiguous(cont) == scan_indirect(indir)

        print(f"n={n:>6}  contiguous={t_cont:>8.2f} μs  "
              f"indirect={t_indir:>8.2f} μs  "
              f"ratio={t_indir/t_cont:.2f}x  "
              f"branch-heavy={t_bh:.2f} μs  branch-light={t_bl:.2f} μs")
