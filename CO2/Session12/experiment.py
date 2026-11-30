"""Session 12 – experiment.py (M2 Milestone)"""
import csv, sys, platform, time, statistics, random, math
from pathlib import Path
from mo_algorithm import mo_distinct, naive_distinct, BlockDecomposition

SIZES  = [50, 200, 1_000]
Q      = 20
TRIALS = 50

def run(n):
    rng = random.Random(42)
    arr = [rng.randint(1, max(1, n//5)) for _ in range(n)]
    qs  = []
    for _ in range(Q):
        l = rng.randint(0, n-2)
        r = rng.randint(l, min(l+n//4, n-1))
        qs.append((l, r))

    # Mo
    t0=time.perf_counter()
    for _ in range(TRIALS): mo_ans,moves=mo_distinct(arr,qs)
    t_mo=round((time.perf_counter()-t0)/TRIALS*1e6,2)

    # Naive
    t0=time.perf_counter()
    for _ in range(TRIALS): nv_ans,_=naive_distinct(arr,qs)
    t_nv=round((time.perf_counter()-t0)/TRIALS*1e6,2)

    # Block
    bd=BlockDecomposition(arr)
    t0=time.perf_counter()
    for _ in range(TRIALS): bd_ans=[bd.count_distinct(l,r) for l,r in qs]
    t_bd=round((time.perf_counter()-t0)/TRIALS*1e6,2)

    correct = all(mo_ans[i]==nv_ans[i] for i in range(Q))
    return {"n":n,"queries":Q,"block_size":int(math.isqrt(n)),
            "naive_us":t_nv,"mo_us":t_mo,"block_us":t_bd,
            "mo_speedup":round(t_nv/t_mo,2),"all_correct":correct}

def main():
    rows=[run(n) for n in SIZES]
    h=list(rows[0].keys())
    print(f"Python {sys.version.split()[0]} | {platform.platform()} | M2 Milestone\n")
    print(" | ".join(h))
    for r in rows: print(" | ".join(str(r[k]) for k in h))
    out=Path(__file__).resolve().parents[2]/"benchmarks"/"session12_m2_results.csv"
    out.parent.mkdir(exist_ok=True)
    with open(out,"w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=h); w.writeheader(); w.writerows(rows)
    print("\nSaved:", out)

if __name__ == "__main__":
    main()
