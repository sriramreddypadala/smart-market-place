"""Session 4 – experiment.py"""
import csv, sys, platform
from pathlib import Path
sys.path.insert(0, "../Session1")
from products import generate_products
from fingerprint import FingerprintIndex, naive_pairwise_duplicates

SIZES = [20, 100, 500]

def run(n, width):
    prods = generate_products(n)
    # inject a few deliberate duplicates
    for i in range(0, min(10, n), 5):
        prods[i] = prods[i].__class__(prods[i].product_id,
            prods[0].title, prods[0].description,
            prods[i].category, prods[i].price, prods[i].stock, prods[i].version)
    descs = [(p.product_id, p.description) for p in prods]
    idx = FingerprintIndex(hash_width=width)
    confirmed = 0
    for pid, d in descs:
        if idx.add(pid, d): confirmed += 1
    s = idx.stats()
    nc, nm = naive_pairwise_duplicates(descs)
    return {
        "n": n, "hash_width": width,
        "candidate_checks": s["candidate_checks"],
        "false_positives": s["false_positives"],
        "confirmed_dupes": confirmed,
        "naive_checks": nc, "naive_dupes": nm,
        "savings_pct": round((1 - s["candidate_checks"]/max(nc,1))*100, 1),
    }

def main():
    rows = [run(n, w) for n in SIZES for w in [8, 20, 30]]
    h = list(rows[0].keys())
    print(" | ".join(h))
    for r in rows: print(" | ".join(str(r[k]) for k in h))
    out = Path(__file__).resolve().parents[2] / "benchmarks" / "session4_results.csv"
    out.parent.mkdir(exist_ok=True)
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=h); w.writeheader(); w.writerows(rows)
    print("\nSaved:", out)

if __name__ == "__main__":
    main()
