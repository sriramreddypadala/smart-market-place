"""Session 5 – Profiling-driven optimisation.
Profiles the baseline linear search and an optimised variant.
Demonstrates that profiling should precede optimisation.

MEASURED: cProfile call counts + wall-clock time.
"""
import cProfile
import pstats
import io
import time
import statistics
import sys
sys.path.insert(0, "../Session1")
from products import generate_products
from linear_search import linear_search

TRIALS = 100


# ── optimised search ──────────────────────────────────────────────────────────

def optimised_search(products, category="Laptop", max_price=60_000,
                     stock_gt=0):
    """Pre-filter with a category index built once; reduces inner loop."""
    # Build category index (would be cached in a real system)
    cat_index: dict[str, list] = {}
    for p in products:
        cat_index.setdefault(p.category, []).append(p)

    ids = [
        p.product_id
        for p in cat_index.get(category, [])
        if p.price <= max_price and p.stock > stock_gt
    ]
    return ids


# ── profiling helper ──────────────────────────────────────────────────────────

def profile_fn(fn, *args, top_n: int = 5) -> dict:
    """Run fn(*args) under cProfile; return top-N hotspots."""
    pr = cProfile.Profile()
    pr.enable()
    result = fn(*args)
    pr.disable()

    sio = io.StringIO()
    ps = pstats.Stats(pr, stream=sio).sort_stats("cumulative")
    ps.print_stats(top_n)
    return {"result": result, "profile": sio.getvalue()}


def median_time_us(fn, *args) -> float:
    s = []
    for _ in range(TRIALS):
        t0 = time.perf_counter()
        fn(*args)
        s.append(time.perf_counter() - t0)
    return round(statistics.median(s) * 1e6, 2)


if __name__ == "__main__":
    for n in [1_000, 5_000]:
        prods = generate_products(n)
        t_base = median_time_us(linear_search, prods)
        t_opt  = median_time_us(optimised_search, prods)

        # verify same results
        ids_base, _ = linear_search(prods)
        ids_opt = optimised_search(prods)
        assert sorted(ids_base) == sorted(ids_opt), "Result mismatch!"

        speedup = round(t_base / t_opt, 2) if t_opt else float("inf")
        print(f"n={n:>5}  baseline={t_base:>8.2f} μs  "
              f"optimised={t_opt:>8.2f} μs  speedup={speedup}x")

    print("\n--- cProfile of baseline (n=1000) ---")
    prods = generate_products(1_000)
    info = profile_fn(linear_search, prods, top_n=5)
    print(info["profile"])
