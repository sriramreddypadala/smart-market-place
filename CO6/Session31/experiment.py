"""Session 31 – experiment.py: Inverted index build, VByte compression & skip intersection."""
import csv
import sys
import time
from pathlib import Path
from inverted_index import InvertedIndex, SkipList, decode_gaps_vbyte

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "CO1" / "Session1"))
from products import get_dataset


def main():
    rows = []
    for n in [20, 100, 1000]:
        prods = get_dataset(n)
        docs = [(p.product_id, f"{p.title} {p.description} {p.category}") for p in prods]
        idx = InvertedIndex()
        t0 = time.perf_counter()
        idx.build(docs)
        build_us = round((time.perf_counter() - t0) * 1e6, 2)

        t0 = time.perf_counter()
        matches, comps = idx.and_query(["laptop", "synthetic"]) if n > 20 else idx.and_query(["laptop"])
        q_us = round((time.perf_counter() - t0) * 1e6, 2)

        raw_b, comp_b = idx.raw_vs_compressed_bytes()
        roundtrip_ok = all(decode_gaps_vbyte(idx.compressed[t]) == idx.postings[t] for t in idx.postings)

        # SkipList sanity check
        sl = SkipList()
        for p in prods[:min(n, 200)]:
            sl.insert(p.product_id)
        found, steps = sl.search(prods[min(n, 200) // 2].product_id)

        rows.append({
            "n": n,
            "vocab_terms": len(idx.postings),
            "build_us": build_us,
            "query_us": q_us,
            "skip_comps": comps,
            "raw_postings_bytes": raw_b,
            "vbyte_bytes": comp_b,
            "compression_ratio": round(raw_b / max(1, comp_b), 2),
            "codec_roundtrip_ok": roundtrip_ok,
            "skiplist_ok": found,
        })

    headers = list(rows[0].keys())
    print(" | ".join(headers))
    for r in rows:
        print(" | ".join(str(r[h]) for h in headers))

    out = Path(__file__).resolve().parents[2] / "benchmarks" / "session31_results.csv"
    out.parent.mkdir(exist_ok=True)
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=headers)
        w.writeheader()
        w.writerows(rows)
    print("\nSaved:", out)


if __name__ == "__main__":
    main()
