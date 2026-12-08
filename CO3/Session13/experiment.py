"""Session 13 – experiment.py: Bloom, Scalable, Counting & Cuckoo Filter benchmarks."""
import csv
import time
from pathlib import Path
from bloom_filters import BloomFilter, ScalableBloomFilter, CountingBloomFilter, CuckooFilter


def main():
    rows = []
    n_insert = 1000
    n_probe = 2000
    inserted = [f"SKU-{i}" for i in range(1, n_insert + 1)]
    absent = [f"SKU-{i}" for i in range(50000, 50000 + n_probe)]

    for target_fpr in [0.05, 0.01, 0.001]:
        bf = BloomFilter(n_insert, target_fpr)
        t0 = time.perf_counter()
        for item in inserted:
            bf.add(item)
        fn_count = sum(1 for item in inserted if item not in bf)
        fp_count = sum(1 for item in absent if item in bf)
        elapsed_us = round((time.perf_counter() - t0) * 1e6, 2)
        rows.append({
            "variant": f"Bloom(p={target_fpr})",
            "n_items": n_insert,
            "target_fpr": target_fpr,
            "observed_fpr": round(fp_count / n_probe, 5),
            "false_negatives": fn_count,
            "memory_bytes": bf.memory_bytes(),
            "supports_delete": False,
            "time_us": elapsed_us,
        })

    # Scalable Bloom Filter starting small (100) and growing to 1000
    sbf = ScalableBloomFilter(initial_capacity=100, initial_fpr=0.01)
    t0 = time.perf_counter()
    for item in inserted:
        sbf.add(item)
    fn_sbf = sum(1 for item in inserted if item not in sbf)
    fp_sbf = sum(1 for item in absent if item in sbf)
    rows.append({
        "variant": f"ScalableBloom({len(sbf.slices)} slices)",
        "n_items": n_insert,
        "target_fpr": 0.01,
        "observed_fpr": round(fp_sbf / n_probe, 5),
        "false_negatives": fn_sbf,
        "memory_bytes": sbf.memory_bytes(),
        "supports_delete": False,
        "time_us": round((time.perf_counter() - t0) * 1e6, 2),
    })

    # Counting Bloom Filter
    cbf = CountingBloomFilter(n_insert, 0.01)
    t0 = time.perf_counter()
    for item in inserted:
        cbf.add(item)
    for item in inserted[:100]:
        cbf.delete(item)
    fn_cbf = sum(1 for item in inserted[100:] if item not in cbf)
    fp_cbf = sum(1 for item in absent if item in cbf)
    rows.append({
        "variant": "CountingBloom(p=0.01)",
        "n_items": n_insert - 100,
        "target_fpr": 0.01,
        "observed_fpr": round(fp_cbf / n_probe, 5),
        "false_negatives": fn_cbf,
        "memory_bytes": cbf.memory_bytes(),
        "supports_delete": True,
        "time_us": round((time.perf_counter() - t0) * 1e6, 2),
    })

    # Cuckoo Filter
    cf = CuckooFilter(capacity=1500, bucket_size=4, fp_bits=12)
    t0 = time.perf_counter()
    for item in inserted:
        cf.add(item)
    for item in inserted[:100]:
        cf.delete(item)
    fn_cf = sum(1 for item in inserted[100:] if item not in cf)
    fp_cf = sum(1 for item in absent if item in cf)
    rows.append({
        "variant": f"Cuckoo(reloc={cf.relocations})",
        "n_items": cf.items_inserted,
        "target_fpr": 0.002,
        "observed_fpr": round(fp_cf / n_probe, 5),
        "false_negatives": fn_cf,
        "memory_bytes": cf.memory_bytes(),
        "supports_delete": True,
        "time_us": round((time.perf_counter() - t0) * 1e6, 2),
    })

    headers = list(rows[0].keys())
    print(" | ".join(headers))
    for r in rows:
        print(" | ".join(str(r[h]) for h in headers))

    out = Path(__file__).resolve().parents[2] / "benchmarks" / "session13_results.csv"
    out.parent.mkdir(exist_ok=True)
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=headers)
        w.writeheader()
        w.writerows(rows)
    print("\nSaved:", out)


if __name__ == "__main__":
    main()
