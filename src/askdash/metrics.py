"""Retrieval metrics. Each takes one query's results as relevance flags:
flags[i] is True when the chunk at rank i + 1 is relevant.
"""


def precision_at(flags: list[bool], rank: int) -> float:
    """Share of the first `rank` results that are relevant."""
    return sum(flags[:rank]) / rank


def average_precision(flags: list[bool], total_relevant: int, k: int) -> float:
    """AP@K: average of precision@rank over the ranks where a relevant chunk sits.

    Divides by min(k, total_relevant), the most relevant chunks that could fit
    in the top k. So a relevant chunk that was never retrieved counts as a
    miss. (Dividing by the relevant chunks *found* would give a perfect 1.0 to
    a search that finds 1 of 3 relevant chunks at rank 1.)

    The example from the slides: relevant at ranks 1, 4, 5 out of 3 relevant,
    (1/1 + 2/4 + 3/5) / 3 = 2.1 / 3 = 0.7.
    """
    denominator = min(k, total_relevant)
    if denominator == 0:
        raise ValueError("AP is undefined for a query with no relevant chunks")
    found = 0
    total = 0.0
    for rank, relevant in enumerate(flags[:k], start=1):
        if relevant:
            found += 1
            total += found / rank  # precision@rank, taken only at relevant ranks
    return total / denominator


def reciprocal_rank(flags: list[bool]) -> float:
    """1 / rank of the first relevant result, 0 if none."""
    for rank, relevant in enumerate(flags, start=1):
        if relevant:
            return 1 / rank
    return 0.0


def mean(values: list[float]) -> float:
    """MAP is mean(average_precision(...) for each query), MRR likewise."""
    return sum(values) / len(values) if values else 0.0
