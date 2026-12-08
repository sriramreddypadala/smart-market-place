"""Session 33 – experiment.py: Lexical-only vs Vector-only vs Hybrid RRF on dev queries."""
import csv
import sys
import time
from pathlib import Path
from hybrid_rrf import HybridRetriever

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "CO1" / "Session1"))
from products import FIXTURE_20


def main():
    hr = HybridRetriever(FIXTURE_20, k_rrf=60, cand_depth=15)
    dev_queries = [
        ("lightweight laptop for programming", {1, 4, 11, 12}),
        ("portable computer travel", {1, 11, 19}),
        ("cheap budget student laptop", {4, 9, 14, 20}),
        ("AeroBook 14 light laptop", {1}),
    ]

    rows = []
    for k_rrf in [20, 60, 100]:
        hr.k_rrf = k_rrf
        lex_mrr, vec_mrr, hyb_mrr = 0.0, 0.0, 0.0
        t0 = time.perf_counter()
        for q, rel_ids in dev_queries:
            res = hr.search(q, category="Laptop", max_price=60000, k=5)
            for name, lst in [("lex", res["lexical"]), ("vec", res["vector"]), ("hyb", res["hybrid"])]:
                rr = 0.0
                for rank, (pid, _) in enumerate(lst, 1):
                    if pid in rel_ids:
                        rr = 1.0 / rank
                        break
                if name == "lex":
                    lex_mrr += rr
                elif name == "vec":
                    vec_mrr += rr
                else:
                    hyb_mrr += rr
        elapsed_us = round(((time.perf_counter() - t0) / len(dev_queries)) * 1e6, 2)
        n_q = len(dev_queries)
        rows.append({
            "k_rrf": k_rrf,
            "lexical_mrr5": round(lex_mrr / n_q, 3),
            "vector_mrr5": round(vec_mrr / n_q, 3),
            "hybrid_rrf_mrr5": round(hyb_mrr / n_q, 3),
            "avg_query_us": elapsed_us,
        })

    headers = list(rows[0].keys())
    print(" | ".join(headers))
    for r in rows:
        print(" | ".join(str(r[h]) for h in headers))

    out = Path(__file__).resolve().parents[2] / "benchmarks" / "session33_results.csv"
    out.parent.mkdir(exist_ok=True)
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=headers)
        w.writeheader()
        w.writerows(rows)
    print("\nSaved:", out)


if __name__ == "__main__":
    main()
