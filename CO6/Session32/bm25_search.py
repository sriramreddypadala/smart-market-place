"""Session 32 – BM25 ranking and query processing.
Module 6: Production Search and Retrieval Systems (CO6)

Implements:
  - Okapi BM25 scoring with documented k1=1.5, b=0.75 parameters
  - Query processing pipeline: tokenization, light suffix stripping (stemming),
    and controlled synonym mapping
  - Structured filtering kept separate from text relevance scoring
"""
from __future__ import annotations
import math
import re
from collections import Counter


CONTROLLED_SYNONYMS = {
    "portable": ["light", "lightweight", "travel", "compact"],
    "computer": ["laptop"],
    "coding": ["programming", "editing"],
    "cheap": ["budget", "entry", "cheapest"],
}


def light_stem(tok: str) -> str:
    for suf in ("ing", "ed", "es", "s"):
        if len(tok) > 4 and tok.endswith(suf):
            return tok[:-len(suf)]
    return tok


def preprocess_text(text: str, use_stem: bool = True, expand_synonyms: bool = False) -> list[str]:
    tokens = re.findall(r"[a-z0-9]+", text.lower())
    out = []
    for t in tokens:
        base = light_stem(t) if use_stem else t
        out.append(base)
        if expand_synonyms and t in CONTROLLED_SYNONYMS:
            for syn in CONTROLLED_SYNONYMS[t]:
                out.append(light_stem(syn) if use_stem else syn)
    return out


class BM25Index:
    """Okapi BM25 ranker preserving structured filters separate from text score."""

    def __init__(self, k1: float = 1.5, b: float = 0.75, use_stem: bool = True):
        self.k1 = k1
        self.b = b
        self.use_stem = use_stem
        self.docs: dict[int, object] = {}
        self.tf: dict[int, Counter[str]] = {}
        self.doc_len: dict[int, int] = {}
        self.df: Counter[str] = Counter()
        self.postings: dict[str, set[int]] = {}
        self.avgdl = 0.0
        self.N = 0

    def build(self, products: list) -> None:
        self.docs.clear()
        self.tf.clear()
        self.doc_len.clear()
        self.df.clear()
        self.postings.clear()
        for p in products:
            self.docs[p.product_id] = p
            toks = preprocess_text(f"{p.title} {p.description} {p.category}", use_stem=self.use_stem)
            counts = Counter(toks)
            self.tf[p.product_id] = counts
            self.doc_len[p.product_id] = len(toks)
            for term in counts:
                self.df[term] += 1
                self.postings.setdefault(term, set()).add(p.product_id)
        self.N = len(products)
        self.avgdl = sum(self.doc_len.values()) / max(1, self.N)

    def idf(self, term: str, N_override: int | None = None, df_override: int | None = None) -> float:
        n_total = N_override if N_override is not None else self.N
        df_val = df_override if df_override is not None else self.df.get(term, 0)
        return math.log((n_total - df_val + 0.5) / (df_val + 0.5) + 1.0)

    def score_doc(self, pid: int, q_terms: list[str],
                  global_N: int | None = None, global_df: dict[str, int] | None = None,
                  global_avgdl: float | None = None) -> float:
        tf_map = self.tf[pid]
        dl = self.doc_len[pid]
        avgdl = global_avgdl if global_avgdl is not None else self.avgdl
        score = 0.0
        for t in q_terms:
            f = tf_map.get(t, 0)
            if f == 0:
                continue
            df_v = global_df.get(t, 0) if global_df is not None else None
            idf_v = self.idf(t, N_override=global_N, df_override=df_v)
            denom = f + self.k1 * (1.0 - self.b + self.b * (dl / max(1e-9, avgdl)))
            score += idf_v * (f * (self.k1 + 1.0)) / denom
        return score

    def search(self, query: str, category: str | None = "Laptop",
               max_price: int = 60000, stock_gt: int = 0,
               k: int = 10, expand_synonyms: bool = False) -> list[tuple[int, float]]:
        q_terms = preprocess_text(query, use_stem=self.use_stem, expand_synonyms=expand_synonyms)
        cands = set()
        for t in q_terms:
            cands.update(self.postings.get(t, ()))

        scored = []
        for pid in cands:
            p = self.docs[pid]
            if category and p.category != category:
                continue
            if p.price > max_price or p.stock <= stock_gt:
                continue
            s = self.score_doc(pid, q_terms)
            if s > 0:
                scored.append((pid, s))
        scored.sort(key=lambda x: (-x[1], x[0]))
        return scored[:k]


if __name__ == "__main__":
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "CO1" / "Session1"))
    from products import FIXTURE_20

    bm = BM25Index()
    bm.build(FIXTURE_20)
    res_plain = bm.search("portable laptop for coding", expand_synonyms=False)
    res_syn = bm.search("portable laptop for coding", expand_synonyms=True)
    print("Without synonyms:", [(pid, round(s, 3)) for pid, s in res_plain[:5]])
    print("With synonyms   :", [(pid, round(s, 3)) for pid, s in res_syn[:5]])
