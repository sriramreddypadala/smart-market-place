"""Session 31 – Inverted index, posting lists, gap codec & skip list.
Module 6: Production Search and Retrieval Systems (CO6)

Implements:
  - Variable-byte (VByte) gap encoding/decoding for sorted doc ID lists
  - Skip-pointer accelerated posting list intersection (AND queries)
  - Multi-level probabilistic SkipList for dynamic ordered sequences
  - InvertedIndex over product titles & descriptions
"""
from __future__ import annotations
import math
import random
import re


def tokenize(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", text.lower())


def encode_gaps_vbyte(doc_ids: list[int]) -> bytes:
    """Delta-encode sorted doc_ids and compress with Variable-Byte (VByte) codec."""
    if not doc_ids:
        return b""
    out = bytearray()
    prev = 0
    for doc_id in doc_ids:
        gap = doc_id - prev
        prev = doc_id
        while True:
            b = gap & 0x7F
            gap >>= 7
            if gap == 0:
                out.append(b | 0x80)  # MSB=1 marks last byte
                break
            out.append(b)
    return bytes(out)


def decode_gaps_vbyte(data: bytes) -> list[int]:
    """Decode VByte gap-encoded bytes back to original sorted doc_ids."""
    res = []
    prev = 0
    val = 0
    shift = 0
    for b in data:
        val |= (b & 0x7F) << shift
        if b & 0x80:
            prev += val
            res.append(prev)
            val = 0
            shift = 0
        else:
            shift += 7
    return res


def intersect_with_skips(a: list[int], b: list[int]) -> tuple[list[int], int]:
    """Sorted posting intersection using static sqrt(n) skip pointers.
    Returns (intersection_list, comparisons_count).
    """
    skip_a = max(1, int(math.isqrt(len(a)))) if a else 1
    skip_b = max(1, int(math.isqrt(len(b)))) if b else 1
    i = j = 0
    res = []
    comps = 0
    while i < len(a) and j < len(b):
        comps += 1
        if a[i] == b[j]:
            res.append(a[i])
            i += 1
            j += 1
        elif a[i] < b[j]:
            if i + skip_a < len(a) and a[i + skip_a] <= b[j]:
                while i + skip_a < len(a) and a[i + skip_a] <= b[j]:
                    i += skip_a
                    comps += 1
            else:
                i += 1
        else:
            if j + skip_b < len(b) and b[j + skip_b] <= a[i]:
                while j + skip_b < len(b) and b[j + skip_b] <= a[i]:
                    j += skip_b
                    comps += 1
            else:
                j += 1
    return res, comps


class _SkipNode:
    def __init__(self, key: int, level: int):
        self.key = key
        self.forward: list[_SkipNode | None] = [None] * (level + 1)


class SkipList:
    """Multi-level Skip List supporting O(log n) expected search & insertion."""

    def __init__(self, max_level: int = 8, p: float = 0.5, seed: int = 42):
        self.max_level = max_level
        self.p = p
        self.rng = random.Random(seed)
        self.head = _SkipNode(-1, max_level)
        self.level = 0

    def _random_level(self) -> int:
        lvl = 0
        while self.rng.random() < self.p and lvl < self.max_level:
            lvl += 1
        return lvl

    def insert(self, key: int) -> None:
        update = [None] * (self.max_level + 1)
        cur = self.head
        for i in range(self.level, -1, -1):
            while cur.forward[i] and cur.forward[i].key < key:
                cur = cur.forward[i]
            update[i] = cur
        cur = cur.forward[0]
        if cur is None or cur.key != key:
            rlvl = self._random_level()
            if rlvl > self.level:
                for i in range(self.level + 1, rlvl + 1):
                    update[i] = self.head
                self.level = rlvl
            node = _SkipNode(key, rlvl)
            for i in range(rlvl + 1):
                node.forward[i] = update[i].forward[i]
                update[i].forward[i] = node

    def search(self, key: int) -> tuple[bool, int]:
        cur = self.head
        steps = 0
        for i in range(self.level, -1, -1):
            while cur.forward[i] and cur.forward[i].key < key:
                cur = cur.forward[i]
                steps += 1
        cur = cur.forward[0]
        steps += 1
        return (cur is not None and cur.key == key), steps


class InvertedIndex:
    """Exact inverted index with sorted postings & VByte gap compression."""

    def __init__(self):
        self.postings: dict[str, list[int]] = {}
        self.compressed: dict[str, bytes] = {}
        self.doc_count = 0

    def build(self, docs: list[tuple[int, str]]) -> None:
        self.postings.clear()
        self.doc_count = len(docs)
        for doc_id, text in docs:
            for tok in set(tokenize(text)):
                self.postings.setdefault(tok, []).append(doc_id)
        for tok, plist in self.postings.items():
            plist.sort()
            self.compressed[tok] = encode_gaps_vbyte(plist)

    def and_query(self, terms: list[str]) -> tuple[list[int], int]:
        toks = [t for q in terms for t in tokenize(q)]
        if not toks:
            return [], 0
        lists = [self.postings.get(t, []) for t in toks]
        lists.sort(key=len)
        cur = lists[0]
        total_comps = 0
        for nxt in lists[1:]:
            cur, c = intersect_with_skips(cur, nxt)
            total_comps += c
            if not cur:
                break
        return cur, total_comps

    def raw_vs_compressed_bytes(self) -> tuple[int, int]:
        raw = sum(len(p) * 4 for p in self.postings.values())
        comp = sum(len(b) for b in self.compressed.values())
        return raw, comp


if __name__ == "__main__":
    sample_ids = [3, 10, 14, 150, 151, 900]
    enc = encode_gaps_vbyte(sample_ids)
    dec = decode_gaps_vbyte(enc)
    assert dec == sample_ids
    print(f"VByte round-trip OK: {len(sample_ids)*4}B raw -> {len(enc)}B compressed")
