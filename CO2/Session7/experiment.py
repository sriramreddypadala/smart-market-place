"""Session 7 – experiment.py"""
import csv, sys, platform, time, statistics, random
from pathlib import Path
from range_structures import FenwickTree, LazySegTree

SIZES  = [100, 1_000, 10_000]
TRIALS = 200

def run(n):
    arr = [random.randint(1,100) for _ in range(n)]
    rng = random.Random(42)

    # Fenwick
    fw = FenwickTree(n); fw.build(arr)
    t0=time.perf_counter()
    for _ in range(TRIALS):
        l,r = sorted(rng.sample(range(1,n+1),2))
        fw.range_sum(l,r)
    fw_q = round((time.perf_counter()-t0)/TRIALS*1e6,3)

    t0=time.perf_counter()
    for _ in range(TRIALS):
        fw.update(rng.randint(1,n), rng.randint(-5,5))
    fw_u = round((time.perf_counter()-t0)/TRIALS*1e6,3)

    # Lazy Seg Tree
    lst = LazySegTree(arr)
    t0=time.perf_counter()
    for _ in range(TRIALS):
        l,r = sorted(rng.sample(range(n),2))
        lst.range_sum(l,r)
    lst_q = round((time.perf_counter()-t0)/TRIALS*1e6,3)

    t0=time.perf_counter()
    for _ in range(TRIALS):
        l,r = sorted(rng.sample(range(n),2))
        lst.range_add(l,r, rng.randint(-5,5))
    lst_u = round((time.perf_counter()-t0)/TRIALS*1e6,3)

    # Naive
    t0=time.perf_counter()
    for _ in range(TRIALS):
        l,r = sorted(rng.sample(range(n),2)); sum(arr[l:r+1])
    naive_q = round((time.perf_counter()-t0)/TRIALS*1e6,3)

    return {"n":n,"fw_query_us":fw_q,"fw_update_us":fw_u,
            "lst_query_us":lst_q,"lst_rangeadd_us":lst_u,"naive_query_us":naive_q}

def main():
    rows = [run(n) for n in SIZES]
    h = list(rows[0].keys())
    print(" | ".join(h))
    for r in rows: print(" | ".join(str(r[k]) for k in h))
    out = Path(__file__).resolve().parents[2]/"benchmarks"/"session7_results.csv"
    out.parent.mkdir(exist_ok=True)
    with open(out,"w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=h); w.writeheader(); w.writerows(rows)
    print("\nSaved:", out)

if __name__ == "__main__":
    main()
