"""Session 10 – Suffix automaton for description text.
Builds a Suffix Automaton (SAM) over product descriptions.
Supports O(|pattern|) substring membership queries.
"""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class _SAMState:
    length: int = 0
    link:   int = -1
    next:   dict = field(default_factory=dict)


class SuffixAutomaton:
    """Online suffix automaton construction (Blumer et al.).
    Builds in O(n) time and O(n) space (alphabet-aware).

    Supports:
      - extend(char)   : add one character
      - contains(pat)  : O(|pat|) membership query
      - count_distinct : number of distinct substrings represented
    """

    def __init__(self):
        self._st: list[_SAMState] = [_SAMState()]   # state 0 = initial
        self._last = 0
        self._size = 1

    def _new_state(self, length: int) -> int:
        self._st.append(_SAMState(length=length))
        idx = self._size
        self._size += 1
        return idx

    def extend(self, ch: str) -> None:
        """Extend the automaton by one character."""
        cur  = self._new_state(self._st[self._last].length + 1)
        last = self._last
        while last != -1 and ch not in self._st[last].next:
            self._st[last].next[ch] = cur
            last = self._st[last].link
        if last == -1:
            self._st[cur].link = 0
        else:
            q = self._st[last].next[ch]
            if self._st[last].length + 1 == self._st[q].length:
                self._st[cur].link = q
            else:
                clone = self._new_state(self._st[last].length + 1)
                self._st[clone].link = self._st[q].link
                self._st[clone].next = dict(self._st[q].next)
                while last != -1 and self._st[last].next.get(ch) == q:
                    self._st[last].next[ch] = clone
                    last = self._st[last].link
                self._st[q].link    = clone
                self._st[cur].link  = clone
        self._last = cur

    def build(self, text: str) -> "SuffixAutomaton":
        """Build automaton from full string."""
        for ch in text:
            self.extend(ch)
        return self

    def contains(self, pattern: str) -> bool:
        """Return True iff pattern is a substring of the built text."""
        cur = 0
        for ch in pattern:
            if ch not in self._st[cur].next:
                return False
            cur = self._st[cur].next[ch]
        return True

    @property
    def num_states(self) -> int:
        return self._size

    @property
    def num_transitions(self) -> int:
        return sum(len(s.next) for s in self._st)

    def count_distinct_substrings(self) -> int:
        """Count distinct non-empty substrings (topological DP)."""
        # toposort by length
        order = sorted(range(self._size), key=lambda i: self._st[i].length)
        dp = [0] * self._size
        dp[0] = 1
        for v in order:
            for _, u in self._st[v].next.items():
                dp[u] += dp[v]
        return sum(dp) - 1   # subtract empty string


class PerDocSuffixAutomaton:
    """One SAM per product description – avoids cross-document matches."""

    def __init__(self, docs: list[tuple[int, str]]):
        self._entries: list[tuple[int, SuffixAutomaton]] = []
        for pid, desc in docs:
            sam = SuffixAutomaton().build(desc.lower())
            self._entries.append((pid, sam))

    def search(self, pattern: str) -> list[int]:
        p = pattern.lower()
        return sorted(pid for pid, sam in self._entries if sam.contains(p))

    def stats(self) -> list[dict]:
        return [{"pid": pid, "states": sam.num_states,
                 "transitions": sam.num_transitions}
                for pid, sam in self._entries]


if __name__ == "__main__":
    import sys
    sys.path.insert(0, "../../CO1/Session1")
    from products import FIXTURE_20

    docs = [(p.product_id, p.description) for p in FIXTURE_20]
    pdsam = PerDocSuffixAutomaton(docs)

    queries = ["laptop", "phone", "light", "stock", "cheap"]
    print("=== Suffix Automaton – Substring Search ===\n")
    for q in queries:
        ids = pdsam.search(q)
        print(f"  '{q}' → {ids}")

    print(f"\nTotal states across all automata: "
          f"{sum(s['states'] for s in pdsam.stats())}")

    # Verify against suffix array results
    sys.path.insert(0, "../Session9")
    from suffix_array import MultiDocSuffixArray
    msa = MultiDocSuffixArray([(p.product_id, p.description.lower()) for p in FIXTURE_20])
    print("\n=== Agreement check: SAM vs Suffix Array ===")
    for q in queries:
        sa_ids  = msa.search(q)
        sam_ids = pdsam.search(q)
        ok = "✓" if sa_ids == sam_ids else "✗ MISMATCH"
        print(f"  '{q}': SA={sa_ids} SAM={sam_ids} {ok}")
