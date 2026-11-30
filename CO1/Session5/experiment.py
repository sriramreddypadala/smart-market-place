"""Session 5 – experiment.py"""
import csv, sys, platform, time, statistics
from pathlib import Path
sys.path.insert(0, "../Session1")
from products import generate_products
from linear_search import linear_search
from profiler import optimised_search

SIZES = [1000, 5000, 10000]
TRIALS = 100

def timed(fn, *args):
    s = []; 
    for _ in range(TRIALS):
        t0=time.perf_counter(); fn(*args); s.append(time.perf_counter()-t0)
    return round(statistics.median(s)*1e6,2)

def main():
    rows = []
    for n in SIZES:
        p = generate_products(n)
        tb = timed(linear_search, p)
        to = timed(optimised_search, p)
        ids_b,_ = linear_search(p)
        ids_o   = optimised_search(p)
        rows.append({"n":n,"baseline_us":tb,"optimised_us":to,
                     "speedup":round(tb/to,3),"results_match":sorted(ids_b)==sorted(ids_o)})
    h = list(rows[0].keys())
    print(" | ".join(h))
    for r in rows: print(" | ".join(str(r[k]) for k in h))
    out = Path(__file__).resolve().parents[2]/"benchmarks"/"session5_results.csv"
    out.parent.mkdir(exist_ok=True)
    with open(out,"w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=h); w.writeheader(); w.writerows(rows)
    print("\nSaved:", out)

if __name__ == "__main__":
    main()
