"""Session 11 – experiment.py: HLD path sums vs naive & Link-Cut dynamic moves."""
import csv
import time
from pathlib import Path
from category_tree import build_category_tree, HLD, SimpleLinkCutForest


def naive_path_sum(tree, u, v):
    def ancestors(node):
        path = []
        while node != -1:
            path.append(node)
            node = tree[node].parent
        return path

    pa = ancestors(u)
    pb = ancestors(v)
    set_b = set(pb)
    lca = next(x for x in pa if x in set_b)
    total = tree[lca].sales
    cur = u
    while cur != lca:
        total += tree[cur].sales
        cur = tree[cur].parent
    cur = v
    while cur != lca:
        total += tree[cur].sales
        cur = tree[cur].parent
    return total


def main():
    tree = build_category_tree()
    hld = HLD(tree, root=0)
    pairs = [(4, 7), (5, 6), (4, 5), (2, 7)]

    rows = []
    for u, v in pairs:
        t0 = time.perf_counter()
        for _ in range(200):
            h_ans = hld.path_sum(u, v)
        h_us = round(((time.perf_counter() - t0) / 200) * 1e6, 2)

        t0 = time.perf_counter()
        for _ in range(200):
            n_ans = naive_path_sum(tree, u, v)
        n_us = round(((time.perf_counter() - t0) / 200) * 1e6, 2)

        rows.append({
            "query": f"{tree[u].name}->{tree[v].name}",
            "hld_sum": h_ans,
            "naive_sum": n_ans,
            "agrees": h_ans == n_ans,
            "hld_us": h_us,
            "naive_us": n_us,
        })

    # Dynamic Link-Cut forest safety check
    lct = SimpleLinkCutForest(8)
    for vid, nd in tree.items():
        if nd.parent >= 0:
            lct.link(vid, nd.parent)
    lct.cut(6)
    legal_move = lct.link(6, 2)
    cycle_rejected = not lct.link(1, 2)
    print(f"Dynamic move Budget->Laptops OK={legal_move}, Cycle move rejected={cycle_rejected}")

    headers = list(rows[0].keys())
    print(" | ".join(headers))
    for r in rows:
        print(" | ".join(str(r[h]) for h in headers))

    out = Path(__file__).resolve().parents[2] / "benchmarks" / "session11_results.csv"
    out.parent.mkdir(exist_ok=True)
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=headers)
        w.writeheader()
        w.writerows(rows)
    print("\nSaved:", out)


if __name__ == "__main__":
    main()
