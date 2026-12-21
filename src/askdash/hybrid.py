"""Hybrid search: run semantic and keyword search, merge them with RRF.

Cosine similarities (around 0.5-0.8) and BM25 scores (0 to 10+) are on
different scales, so adding them up doesn't work. Reciprocal Rank Fusion
ignores the scores and uses only each chunk's position in each list:

    rrf_score(chunk) = sum over lists of  1 / (RRF_K + rank in that list)

A chunk near the top of both lists wins. A chunk found by only one search
still gets credit from that one.
"""

import numpy as np

from askdash import config, embedder, store
from askdash.keyword_search import keyword_search

MODES = ("hybrid", "semantic", "keyword")


def search(
    question: str,
    vectors: np.ndarray,
    chunks: list[dict],
    mode: str = config.SEARCH_MODE,
    top_k: int = config.TOP_K,
) -> list[tuple[dict, float]]:
    """Find the top_k chunks for a question. Returns (chunk, score), best first.

    The score's meaning depends on the mode: cosine similarity, BM25 score,
    or RRF score.
    """
    if mode == "semantic":
        return store.search(embedder.embed_query(question), vectors, chunks, top_k)
    if mode == "keyword":
        return keyword_search(question, chunks, top_k)
    if mode == "hybrid":
        n = max(config.SEARCH_CANDIDATES, top_k)
        semantic = store.search(embedder.embed_query(question), vectors, chunks, n)
        keyword = keyword_search(question, chunks, n)
        return rrf([semantic, keyword], top_k=top_k)
    raise ValueError(f"unknown search mode {mode!r}, expected one of {MODES}")


def rrf(
    result_lists: list[list[tuple[dict, float]]],
    top_k: int,
    k: int = config.RRF_K,
) -> list[tuple[dict, float]]:
    """Merge ranked lists with Reciprocal Rank Fusion."""
    scores: dict[tuple, float] = {}
    by_key: dict[tuple, dict] = {}
    for results in result_lists:
        for rank, (chunk, _score) in enumerate(results, start=1):
            key = _key(chunk)
            scores[key] = scores.get(key, 0.0) + 1.0 / (k + rank)
            by_key[key] = chunk

    best = sorted(scores, key=scores.get, reverse=True)[:top_k]
    return [(by_key[key], scores[key]) for key in best]


def _key(chunk: dict) -> tuple:
    # Identifies a chunk across the two lists.
    return (chunk["source"], chunk.get("page"), chunk["text"])
