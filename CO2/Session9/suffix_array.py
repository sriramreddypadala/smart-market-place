"""Session 9 – Suffix arrays and LCP arrays.
Used for exact substring search in product descriptions.

Construction: O(n log² n) sort-based approach (pure Python, standard library only).
LCP array: Kasai's algorithm O(n).
"""
from __future__ import annotations


# ══════════════════════════════════════════════════════
# SUFFIX ARRAY CONSTRUCTION  (O(n log² n))
# ══════════════════════════════════════════════════════

def build_suffix_array(text: str) -> list[int]:
    """Return suffix array of text (0-indexed positions), sorted lexicographically."""
    n = len(text)
    sa = sorted(range(n), key=lambda i: text[i:])
    return sa


# ══════════════════════════════════════════════════════
# LCP ARRAY  – Kasai's algorithm O(n)
# ══════════════════════════════════════════════════════

def build_lcp_array(text: str, sa: list[int]) -> list[int]:
    """LCP[i] = length of longest common prefix between sa[i-1] and sa[i].
    LCP[0] = 0 by convention.
    """
    n = len(text)
    rank = [0] * n
    for i, s in enumerate(sa):
        rank[s] = i

    lcp = [0] * n
    h = 0
    for i in range(n):
        if rank[i] > 0:
            j = sa[rank[i] - 1]
            while i + h < n and j + h < n and text[i + h] == text[j + h]:
                h += 1
            lcp[rank[i]] = h
            if h > 0:
                h -= 1
    return lcp


# ══════════════════════════════════════════════════════
# SUBSTRING SEARCH
# ══════════════════════════════════════════════════════

def search_suffix_array(text: str, sa: list[int], pattern: str) -> list[int]:
    """Binary search on suffix array; returns sorted list of match positions."""
    n, m = len(text), len(pattern)

    def lower():
        lo, hi = 0, n
        while lo < hi:
            mid = (lo + hi) // 2
            if text[sa[mid]:sa[mid]+m] < pattern: lo = mid + 1
            else: hi = mid
        return lo

    def upper():
        lo, hi = 0, n
        while lo < hi:
            mid = (lo + hi) // 2
            if text[sa[mid]:sa[mid]+m] <= pattern: lo = mid + 1
            else: hi = mid
        return lo

    return sorted(sa[lower():upper()])


# ══════════════════════════════════════════════════════
# MULTI-DOCUMENT WRAPPER
# ══════════════════════════════════════════════════════

SEPARATOR = "\x00"   # unique byte that cannot appear in descriptions


class MultiDocSuffixArray:
    """Builds a combined suffix array over all product descriptions.
    Uses separator character to prevent cross-document matches.
    """

    def __init__(self, docs: list[tuple[int, str]]):
        """docs: list of (product_id, description)."""
        self._ids    = [pid for pid, _ in docs]
        self._texts  = [desc for _, desc in docs]
        # offsets[i] = start position of doc i in combined text
        self._offsets: list[int] = []
        combined = ""
        for t in self._texts:
            self._offsets.append(len(combined))
            combined += t + SEPARATOR
        self._combined = combined
        self._sa  = build_suffix_array(combined)
        self._lcp = build_lcp_array(combined, self._sa)

    def search(self, pattern: str) -> list[int]:
        """Return product_ids whose description contains pattern."""
        positions = search_suffix_array(self._combined, self._sa, pattern)
        matched_ids = set()
        for pos in positions:
            # find which document owns this position
            for i in range(len(self._offsets) - 1, -1, -1):
                if pos >= self._offsets[i]:
                    # ensure match doesn't cross separator
                    end = pos + len(pattern)
                    doc_end = (self._offsets[i+1] - 1
                               if i + 1 < len(self._offsets)
                               else len(self._combined))
                    if end <= doc_end:
                        matched_ids.add(self._ids[i])
                    break
        return sorted(matched_ids)

    def stats(self) -> dict:
        return {
            "total_docs": len(self._ids),
            "combined_length": len(self._combined),
            "sa_length": len(self._sa),
        }


if __name__ == "__main__":
    import sys
    sys.path.insert(0, "../../CO1/Session1")
    from products import FIXTURE_20

    docs = [(p.product_id, p.description) for p in FIXTURE_20]
    msa = MultiDocSuffixArray(docs)

    queries = ["laptop", "phone", "light", "stock", "cheap"]
    print("=== Suffix Array – Substring Search ===\n")
    for q in queries:
        ids = msa.search(q)
        print(f"  '{q}' → {ids}")

    # direct scan oracle
    print("\n=== Oracle (direct scan) ===")
    for q in queries:
        ids_naive = sorted(p.product_id for p in FIXTURE_20
                          if q.lower() in p.description.lower())
        print(f"  '{q}' → {ids_naive}")
