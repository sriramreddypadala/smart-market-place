"""Session 4 – Expected complexity and fingerprints.
Polynomial rolling-hash fingerprint for duplicate-candidate detection.

COUNTED: collision count, candidate checks vs naive pairwise.
"""
import random


# ── polynomial rolling hash ───────────────────────────────────────────────────

def poly_hash(text: str, base: int = 31, mod: int = 10**9 + 7) -> int:
    h = 0
    for ch in text:
        h = (h * base + ord(ch)) % mod
    return h


class FingerprintIndex:
    """Groups descriptions by fingerprint; flags pairs that share one.

    Parameters
    ----------
    hash_width : int
        Fingerprint space = 2**hash_width  (smaller → more collisions).
    """

    def __init__(self, hash_width: int = 30):
        self._mod = 2 ** hash_width
        self._buckets: dict[int, list[tuple[int, str]]] = {}
        self.candidate_checks = 0
        self.false_positives  = 0   # fingerprint matched but strings differ

    def add(self, product_id: int, description: str) -> list[int]:
        """Insert description; return list of exact-duplicate IDs (if any)."""
        fp = poly_hash(description) % self._mod
        bucket = self._buckets.setdefault(fp, [])
        duplicates = []
        for pid, stored_desc in bucket:
            self.candidate_checks += 1
            if stored_desc == description:
                duplicates.append(pid)
            else:
                self.false_positives += 1
        bucket.append((product_id, description))
        return duplicates

    def stats(self) -> dict:
        return {
            "total_fingerprints": sum(len(b) for b in self._buckets.values()),
            "unique_fingerprints": len(self._buckets),
            "candidate_checks": self.candidate_checks,
            "false_positives": self.false_positives,
        }


# ── naive pairwise comparison (reference) ────────────────────────────────────

def naive_pairwise_duplicates(descriptions: list[tuple[int, str]]) -> int:
    """O(n²) baseline: returns total exact-match pairs found."""
    checks = 0
    matches = 0
    n = len(descriptions)
    for i in range(n):
        for j in range(i + 1, n):
            checks += 1
            if descriptions[i][1] == descriptions[j][1]:
                matches += 1
    return checks, matches


if __name__ == "__main__":
    import sys
    sys.path.insert(0, "../Session1")
    from products import FIXTURE_20

    descriptions = [(p.product_id, p.description) for p in FIXTURE_20]

    print("=== Fingerprint Duplicate Detection ===\n")
    for width in [4, 8, 30]:    # tiny → moderate → full
        idx = FingerprintIndex(hash_width=width)
        all_dupes = []
        for pid, desc in descriptions:
            dupes = idx.add(pid, desc)
            if dupes:
                all_dupes.append((pid, dupes))
        s = idx.stats()
        print(f"hash_width={width:>2}  fingerprint_space={2**width:>12,}  "
              f"candidate_checks={s['candidate_checks']:>3}  "
              f"false_positives={s['false_positives']:>3}  "
              f"confirmed_dupes={len(all_dupes)}")

    naive_checks, naive_matches = naive_pairwise_duplicates(descriptions)
    print(f"\nNaive pairwise: {naive_checks} checks, {naive_matches} duplicates")
