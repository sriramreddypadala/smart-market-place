"""Session 8 – experiment.py"""
import csv, sys, platform, time, statistics
from pathlib import Path
sys.path.insert(0,"../Session1/../../../CO1/Session1")
from persistent_bst import PersistentBST

SIZES  = [10, 50, 100, 500]
TRIALS = 100

def run(n):
    pbt = PersistentBST()
    import random; rng=random.Random(42)
    keys = rng.sample(range(1, 10*n), n)
    t0=time.perf_counter()
    for k in keys: pbt.insert(k, {"stock": rng.randint(0,50)})
    t_insert = round((time.perf_counter()-t0)*1e6/n, 3)

    # query old version
    t0=time.perf_counter()
    for _ in range(TRIALS):
        pbt.search(keys[0], version=1)
    t_query = round((time.perf_counter()-t0)/TRIALS*1e6, 3)

    mr = pbt.memory_report()
    return {"n":n, "insert_us_per_op":t_insert, "query_us":t_query,
            "unique_nodes":mr["unique_nodes"], "sharing_ratio":mr["sharing_ratio"]}

def main():
    import time
    rows=[run(n) for n in SIZES]
    h=list(rows[0].keys())
    print(" | ".join(h))
    for r in rows: print(" | ".join(str(r[k]) for k in h))
    out = Path(__file__).resolve().parents[2]/"benchmarks"/"session8_results.csv"
    out.parent.mkdir(exist_ok=True)
    with open(out,"w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=h); w.writeheader(); w.writerows(rows)
    print("\nSaved:", out)

if __name__ == "__main__":
    main()
