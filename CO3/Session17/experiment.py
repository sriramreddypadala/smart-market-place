"""Session 17 – experiment.py: Near-duplicate detection precision/recall comparison."""
import csv
from pathlib import Path
from lsh_duplicates import word_shingles, exact_jaccard, MinHashLSH, simhash64, hamming_distance


def build_labelled_corpus():
    base_items = [
        "Lightweight 14 inch laptop for programming with 16GB RAM and 512GB NVMe SSD",
        "Student 15 inch budget laptop with Intel i5 processor 8GB RAM and matte display",
        "Creator ultrabook 14 inch OLED display 16GB memory fast SSD for video editing",
        "Business notebook 13 inch aluminum chassis fingerprint reader long battery life",
        "Wireless Bluetooth over ear headphones with active noise cancellation and USB-C",
        "Mechanical gaming keyboard RGB backlight hot swappable tactile switches",
        "27 inch 4K IPS monitor with USB-C power delivery and ergonomic stand",
        "Compact 10 inch Android tablet with stylus support and dual speakers",
    ]
    docs = []
    near_dups = set()
    pid = 1
    for idx, txt in enumerate(base_items):
        orig_id = pid
        docs.append((orig_id, txt))
        pid += 1
        # Lightly edited duplicate (added/swapped a couple words)
        if idx < 5:
            edited = txt.replace("with", "featuring") + " warranty"
            docs.append((pid, edited))
            near_dups.add((orig_id, pid))
            pid += 1
    return docs, near_dups


def main():
    docs, ground_truth = build_labelled_corpus()
    shingle_map = {pid: word_shingles(txt, k=2) for pid, txt in docs}
    simhashes = {pid: simhash64(txt) for pid, txt in docs}

    rows = []
    for bands in [8, 16, 32]:
        lsh = MinHashLSH(num_hashes=64, bands=bands, seed=42)
        for pid, _ in docs:
            lsh.add(pid, shingle_map[pid])
        cands = lsh.candidate_pairs()
        verified = {p for p in cands if exact_jaccard(shingle_map[p[0]], shingle_map[p[1]]) >= 0.45}
        tp = len(cands & ground_truth)
        prec = tp / max(1, len(cands))
        rec = tp / max(1, len(ground_truth))
        rows.append({
            "method": f"MinHash+LSH(b={bands},r={64//bands})",
            "candidates_found": len(cands),
            "true_positives": tp,
            "precision": round(prec, 3),
            "recall": round(rec, 3),
            "verified_matches": len(verified),
        })

    for max_ham in [6, 10, 14]:
        cands = set()
        pids = [pid for pid, _ in docs]
        for i in range(len(pids)):
            for j in range(i + 1, len(pids)):
                if hamming_distance(simhashes[pids[i]], simhashes[pids[j]]) <= max_ham:
                    cands.add((pids[i], pids[j]))
        tp = len(cands & ground_truth)
        prec = tp / max(1, len(cands))
        rec = tp / max(1, len(ground_truth))
        rows.append({
            "method": f"SimHash(hamming<={max_ham})",
            "candidates_found": len(cands),
            "true_positives": tp,
            "precision": round(prec, 3),
            "recall": round(rec, 3),
            "verified_matches": tp,
        })

    headers = list(rows[0].keys())
    print(" | ".join(headers))
    for r in rows:
        print(" | ".join(str(r[h]) for h in headers))

    out = Path(__file__).resolve().parents[2] / "benchmarks" / "session17_results.csv"
    out.parent.mkdir(exist_ok=True)
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=headers)
        w.writeheader()
        w.writerows(rows)
    print("\nSaved:", out)


if __name__ == "__main__":
    main()
