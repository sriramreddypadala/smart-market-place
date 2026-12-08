"""Session 19 – Dimensionality and exact vector retrieval.
Module 4: Vector Search and High-Dimensional Similarity (CO4)

Generates deterministic semantic embeddings for product descriptions & queries,
implements exhaustive top-k nearest-neighbour search, and measures distance
concentration across dimensions d in {8, 32, 64, 128}.
"""
from __future__ import annotations
import hashlib
import math
import random


def l2_norm(v: list[float]) -> float:
    return math.sqrt(sum(x * x for x in v))


def normalise(v: list[float]) -> list[float]:
    n = l2_norm(v)
    return [x / n for x in v] if n > 0 else list(v)


def euclidean_distance(a: list[float], b: list[float]) -> float:
    return math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b)))


def cosine_similarity(a: list[float], b: list[float]) -> float:
    na, nb = l2_norm(a), l2_norm(b)
    if na == 0 or nb == 0:
        return 0.0
    return sum(x * y for x, y in zip(a, b)) / (na * nb)


# Semantic concept synonyms so "portable computer" aligns with "lightweight laptop"
CONCEPT_MAP = {
    "laptop": ["laptop", "notebook", "ultrabook", "computer", "pc", "programming", "book"],
    "lightweight": ["lightweight", "light", "portable", "compact", "slim", "travel", "13", "14"],
    "programming": ["programming", "coding", "developer", "editing", "creator", "work", "16gb"],
    "gaming": ["gaming", "titan", "rtx", "high-end", "gpu", "ultra"],
    "budget": ["budget", "cheap", "cheapest", "entry", "student", "basic", "eco"],
    "phone": ["phone", "smartphone", "mobile", "android"],
    "audio": ["headphones", "buds", "wireless", "audio"],
    "display": ["monitor", "tablet", "screen", "inch", "view"],
    "keyboard": ["keyboard", "mechanical", "switches"],
}


def embed_text(text: str, dim: int = 32, seed: int = 42) -> list[float]:
    """Deterministic semantic feature hashing embedding of dimension `dim`."""
    vec = [0.0] * dim
    tokens = [t.strip(".,!?()[]{}:;\"'-").lower() for t in text.split() if t]
    expanded = list(tokens)
    for tok in tokens:
        for concept, synonyms in CONCEPT_MAP.items():
            if tok in synonyms:
                expanded.append(f"__concept_{concept}")
                expanded.append(f"__concept_{concept}")  # concept boost

    for tok in expanded:
        digest = hashlib.sha256(f"{seed}:{tok}".encode("utf-8")).digest()
        for j in range(4):
            idx = int.from_bytes(digest[j * 2:j * 2 + 2], "big") % dim
            sign = 1.0 if (digest[16 + j] & 1) else -1.0
            vec[idx] += sign
    return normalise(vec)


def exact_topk(query_vec: list[float], corpus_vecs: list[tuple[int, list[float]]],
               k: int = 5, metric: str = "cosine") -> list[tuple[int, float]]:
    """Exhaustive exact top-k search. Returns [(product_id, score_or_dist)]."""
    if metric == "cosine":
        scored = [(pid, cosine_similarity(query_vec, vec)) for pid, vec in corpus_vecs]
        scored.sort(key=lambda x: (-x[1], x[0]))
    elif metric == "euclidean":
        scored = [(pid, euclidean_distance(query_vec, vec)) for pid, vec in corpus_vecs]
        scored.sort(key=lambda x: (x[1], x[0]))
    else:
        raise ValueError(f"Unsupported metric: {metric}")
    return scored[:k]


def distance_concentration_ratio(vecs: list[list[float]], query: list[float]) -> float:
    """Measure relative contrast (max_d - min_d) / min_d in high dimensions."""
    dists = [euclidean_distance(query, v) for v in vecs]
    d_min, d_max = min(dists), max(dists)
    return (d_max - d_min) / max(1e-9, d_min)


if __name__ == "__main__":
    import sys
    sys.path.insert(0, "../../CO1/Session1")
    from products import FIXTURE_20

    q_vec = embed_text("portable computer for programming", dim=32)
    corpus = [(p.product_id, embed_text(f"{p.title} {p.description} {p.category}", dim=32)) for p in FIXTURE_20]
    top5 = exact_topk(q_vec, corpus, k=5, metric="cosine")
    print("Query: 'portable computer for programming'")
    for pid, score in top5:
        prod = next(p for p in FIXTURE_20 if p.product_id == pid)
        print(f"  ID {pid:>2} | {prod.title:<16} | {prod.description:<28} | sim={score:.3f}")
