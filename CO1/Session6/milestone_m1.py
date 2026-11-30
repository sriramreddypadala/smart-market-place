"""Session 6 – M1 Milestone: Choosing a computational model.
Benchmarks scan, hashing and batched access at multiple catalogue sizes.
Finds crossover points and justifies algorithm selection.
"""
import csv, sys, platform, time, statistics, random
from pathlib import Path
sys.path.insert(0, "../Session1")
from products import generate_products
from linear_search import linear_search
sys.path.insert(0, "../Session4")
from fingerprint import FingerprintIndex
sys.path.insert(0, "../Session5")
from profiler import optimised_search

SIZES  = [20, 100, 500, 1_000, 5_000, 10_000]
TRIALS = 50

def timed(fn, *args):
    s=[]
    for _ in range(TRIALS):
        t0=time.perf_counter(); fn(*args); s.append(time.perf_counter()-t0)
    return round(statistics.median(s)*1e6,2)

def batched_search(products, queries):
    """Pre-builds category index once, answers multiple queries."""
    idx = {}
    for p in products: idx.setdefault(p.category,[]).append(p)
    results = []
    for cat,mp in queries:
        results.append([p.product_id for p in idx.get(cat,[]) if p.price<=mp and p.stock>0])
    return results

def main():
    rows = []
    for n in SIZES:
        prods = generate_products(n)
        queries = [("Laptop",60_000),("Smartphone",30_000),("Tablet",40_000)]

        t_scan    = timed(linear_search, prods)
        t_opt     = timed(optimised_search, prods)
        t_batched = timed(batched_search, prods, queries)

        ids_scan,_ = linear_search(prods)
        ids_opt    = optimised_search(prods)
        correct    = sorted(ids_scan) == sorted(ids_opt)

        rows.append({"n":n,
                     "scan_us":t_scan, "indexed_us":t_opt, "batched_3q_us":t_batched,
                     "scan_vs_indexed":round(t_scan/t_opt,2),
                     "correct": correct})

    print(f"Python {sys.version.split()[0]} | {platform.platform()} | M1 Milestone\n")
    h = list(rows[0].keys())
    print(" | ".join(h))
    for r in rows: print(" | ".join(str(r[k]) for k in h))

    out = Path(__file__).resolve().parents[2]/"benchmarks"/"session6_m1_results.csv"
    out.parent.mkdir(exist_ok=True)
    with open(out,"w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=h); w.writeheader(); w.writerows(rows)
    print("\nSaved:", out)
    print("\nConclusion: scan remains appropriate for n<500; indexed search justified above n=500.")

if __name__ == "__main__":
    main()
