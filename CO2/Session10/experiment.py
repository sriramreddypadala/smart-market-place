"""Session 10 – experiment.py: Suffix Automaton build, state count & query speed."""
import csv
import sys
import time
from pathlib import Path
from suffix_automaton import PerDocSuffixAutomaton

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "CO1" / "Session1"))
from products import get_dataset


def main():
    rows = []
    for n in [20, 100, 300]:
        prods = get_dataset(n)
        docs = [(p.product_id, p.description) for p in prods]
        t0 = time.perf_counter()
        sam = PerDocSuffixAutomaton(docs)
        build_ms = round((time.perf_counter() - t0) * 1000, 2)

        t0 = time.perf_counter()
        for _ in range(20):
            hits = sam.search("laptop")
        q_us = round(((time.perf_counter() - t0) / 20) * 1e6, 2)

        total_states = sum(s["states"] for s in sam.stats())
        total_trans = sum(s["transitions"] for s in sam.stats())
        naive_hits = sorted(p.product_id for p in prods if "laptop" in p.description.lower())

        rows.append({
            "n": n,
            "total_states": total_states,
            "total_transitions": total_trans,
            "build_ms": build_ms,
            "query_us": q_us,
            "matches_found": len(hits),
            "matches_oracle": hits == naive_hits,
        })

    headers = list(rows[0].keys())
    print(" | ".join(headers))
    for r in rows:
        print(" | ".join(str(r[h]) for h in headers))

    out = Path(__file__).resolve().parents[2] / "benchmarks" / "session10_results.csv"
    out.parent.mkdir(exist_ok=True)
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=headers)
        w.writeheader()
        w.writerows(rows)
    print("\nSaved:", out)


if __name__ == "__main__":
    main()
