"""Session 35 – experiment.py: Sharded correctness, failover & MRR/NDCG evaluation."""
import csv
import sys
from pathlib import Path
from distributed_eval import ShardedBM25Cluster, BM25Index, mrr_at_k, ndcg_at_k

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "CO1" / "Session1"))
from products import FIXTURE_20


def main():
    unsharded = BM25Index(use_stem=True)
    unsharded.build(FIXTURE_20)
    cluster = ShardedBM25Cluster(FIXTURE_20, num_shards=3)

    judged = [
        ("lightweight laptop", {1: 3, 11: 2, 19: 1}),
        ("student budget laptop", {4: 3, 9: 2, 14: 2, 20: 1}),
        ("editing creator laptop", {12: 3, 5: 1}),
    ]

    rows = []
    for scenario, fail_shard in [("3 Shards Healthy", None), ("Shard-1 Primary Down (Failover)", 1)]:
        if fail_shard is not None:
            cluster.set_primary_status(fail_shard, False)
        else:
            cluster.set_primary_status(1, True)

        exact_agree = True
        mrr_sum, ndcg_sum, failovers_total = 0.0, 0.0, 0
        for q, rels in judged:
            ref = unsharded.search(q, category="Laptop", max_price=60000, k=10)
            shd, fails = cluster.search_fanout(q, category="Laptop", max_price=60000, k=10)
            failovers_total += fails
            if [(p, round(s, 6)) for p, s in ref] != [(p, round(s, 6)) for p, s in shd]:
                exact_agree = False
            ids = [p for p, _ in shd]
            mrr_sum += mrr_at_k(ids, set(rels.keys()), k=10)
            ndcg_sum += ndcg_at_k(ids, rels, k=10)

        rows.append({
            "scenario": scenario,
            "shards": 3,
            "failovers_triggered": failovers_total,
            "matches_unsharded": exact_agree,
            "mean_mrr_10": round(mrr_sum / len(judged), 3),
            "mean_ndcg_10": round(ndcg_sum / len(judged), 3),
        })

    headers = list(rows[0].keys())
    print(" | ".join(headers))
    for r in rows:
        print(" | ".join(str(r[h]) for h in headers))

    out = Path(__file__).resolve().parents[2] / "benchmarks" / "session35_results.csv"
    out.parent.mkdir(exist_ok=True)
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=headers)
        w.writeheader()
        w.writerows(rows)
    print("\nSaved:", out)


if __name__ == "__main__":
    main()
