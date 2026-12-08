"""Session 17 – Duplicate listings and locality-sensitive hashing (LSH).
Module 3: Probabilistic Data Structures (CO3)

Implements:
  - Character/word k-shingling and exact Jaccard similarity
  - MinHash signature generation + LSH banding for candidate pair discovery
  - 64-bit SimHash fingerprint & Hamming distance for near-duplicate candidates
"""
from __future__ import annotations
import hashlib


def word_shingles(text: str, k: int = 2) -> set[str]:
    tokens = [t.strip(".,!?()[]{}:;\"'").lower() for t in text.split()]
    tokens = [t for t in tokens if t]
    if len(tokens) < k:
        return {" ".join(tokens)} if tokens else set()
    return {" ".join(tokens[i:i + k]) for i in range(len(tokens) - k + 1)}


def exact_jaccard(a: set[str], b: set[str]) -> float:
    if not a and not b:
        return 1.0
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


class MinHashLSH:
    """MinHash signatures with LSH banding."""

    def __init__(self, num_hashes: int = 64, bands: int = 16, seed: int = 42):
        if num_hashes % bands != 0:
            raise ValueError("num_hashes must be divisible by bands")
        self.num_hashes = num_hashes
        self.bands = bands
        self.rows_per_band = num_hashes // bands
        self.seed = seed
        self.signatures: dict[int, list[int]] = {}
        self.buckets: dict[tuple[int, tuple[int, ...]], list[int]] = {}

    def _hash_shingle(self, shingle: str, i: int) -> int:
        d = hashlib.sha256(f"{self.seed}:{i}:{shingle}".encode("utf-8")).digest()
        return int.from_bytes(d[:8], "big")

    def signature(self, shingles: set[str]) -> list[int]:
        if not shingles:
            return [0] * self.num_hashes
        sig = []
        for i in range(self.num_hashes):
            sig.append(min(self._hash_shingle(s, i) for s in shingles))
        return sig

    def add(self, doc_id: int, shingles: set[str]) -> None:
        sig = self.signature(shingles)
        self.signatures[doc_id] = sig
        for b in range(self.bands):
            start = b * self.rows_per_band
            band_key = (b, tuple(sig[start:start + self.rows_per_band]))
            self.buckets.setdefault(band_key, []).append(doc_id)

    def candidate_pairs(self) -> set[tuple[int, int]]:
        pairs = set()
        for doc_list in self.buckets.values():
            if len(doc_list) > 1:
                s = sorted(doc_list)
                for i in range(len(s)):
                    for j in range(i + 1, len(s)):
                        pairs.add((s[i], s[j]))
        return pairs

    def est_jaccard(self, id1: int, id2: int) -> float:
        s1, s2 = self.signatures[id1], self.signatures[id2]
        return sum(1 for a, b in zip(s1, s2) if a == b) / self.num_hashes


def simhash64(text: str) -> int:
    """64-bit SimHash over token weights."""
    tokens = [t.strip(".,!?()[]{}:;\"'").lower() for t in text.split() if t]
    v = [0] * 64
    for tok in tokens:
        h = int.from_bytes(hashlib.sha256(tok.encode("utf-8")).digest()[:8], "big")
        for bit in range(64):
            v[bit] += 1 if ((h >> bit) & 1) else -1
    fp = 0
    for bit in range(64):
        if v[bit] >= 0:
            fp |= (1 << bit)
    return fp


def hamming_distance(a: int, b: int) -> int:
    return (a ^ b).bit_count()


if __name__ == "__main__":
    docs = [
        (1, "Lightweight 14 inch laptop for programming with 16GB RAM and SSD"),
        (2, "Lightweight 14 inch laptop for programming with 16GB RAM and fast SSD"),  # near-dup
        (3, "Gaming laptop 15 inch RTX graphics 32GB RAM high refresh display"),
        (4, "Gaming laptop 15 inch RTX graphics 32GB RAM high refresh rate display"),  # near-dup
        (5, "Wireless noise cancelling headphones with 30h battery life"),
    ]
    shingles = {pid: word_shingles(txt, k=2) for pid, txt in docs}
    lsh = MinHashLSH(num_hashes=64, bands=16)
    for pid, _ in docs:
        lsh.add(pid, shingles[pid])
    cands = lsh.candidate_pairs()
    print("LSH candidate pairs:", sorted(cands))
    for i, j in sorted(cands):
        print(f"  ({i},{j}) exact_jaccard={exact_jaccard(shingles[i], shingles[j]):.3f} "
              f"est_jaccard={lsh.est_jaccard(i,j):.3f} "
              f"simhash_hamming={hamming_distance(simhash64(docs[i-1][1]), simhash64(docs[j-1][1]))}")
