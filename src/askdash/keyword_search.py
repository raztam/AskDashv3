"""Keyword search with BM25: rank chunks by the question's words they contain.

BM25 scores a chunk higher when it contains the question's words, more so for
rare words (in few chunks) than common ones, and with diminishing returns
when a word repeats. It finds exact terms that embeddings can blur, such as
"free trial" vs "security training", names, and error codes.

The BM25 index is built from the chunks on every search. For a few thousand
chunks that's fast; a bigger corpus would save it at index time instead.
"""

import bm25s


def keyword_search(
    question: str, chunks: list[dict], top_k: int
) -> list[tuple[dict, float]]:
    """Return up to top_k (chunk, BM25 score) pairs, best first.

    Chunks that share no words with the question are left out, so the list
    can be shorter than top_k, or empty.
    """
    if not chunks:
        return []
    bm25 = bm25s.BM25()
    bm25.index(_tokenize([c["text"] for c in chunks]), show_progress=False)

    ids, scores = bm25.retrieve(
        _tokenize([question]), k=min(top_k, len(chunks)), show_progress=False
    )
    return [
        (chunks[i], float(score))
        for i, score in zip(ids[0], scores[0])
        if score > 0
    ]


def _tokenize(texts: list[str]) -> list[list[str]]:
    # Lowercase, split into words, drop English stopwords ("the", "is", ...).
    # return_ids=False gives plain words: token ids would be numbered
    # separately for the question and the chunks, and wouldn't match.
    return bm25s.tokenize(
        texts, stopwords="en", return_ids=False, show_progress=False
    )
