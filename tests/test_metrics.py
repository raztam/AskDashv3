import pytest

from askdash.metrics import average_precision, mean, precision_at, reciprocal_rank


def test_ap_matches_the_slide_example():
    # Relevant at ranks 1, 4, 5; 3 relevant in total: (1 + 0.5 + 0.6) / 3 = 0.7
    flags = [True, False, False, True, True, False]
    assert average_precision(flags, total_relevant=3, k=6) == pytest.approx(0.7)


def test_precision_at_each_rank_of_the_slide_example():
    flags = [True, False, False, True, True, False]
    expected = [1.0, 0.5, 1 / 3, 0.5, 0.6, 0.5]
    for rank, p in enumerate(expected, start=1):
        assert precision_at(flags, rank) == pytest.approx(p)


def test_ap_rewards_ranking_relevant_chunks_higher():
    assert average_precision([True, False], 1, k=2) == 1.0
    assert average_precision([False, True], 1, k=2) == 0.5


def test_ap_counts_relevant_chunks_that_were_never_retrieved():
    # Found 1 of 3 relevant chunks, at rank 1: not a perfect score.
    assert average_precision([True, False, False, False], 3, k=4) == pytest.approx(1 / 3)


def test_ap_only_looks_at_the_top_k():
    assert average_precision([False, False, True], 1, k=2) == 0.0


def test_ap_denominator_is_capped_at_k():
    # 5 relevant chunks exist but only 2 fit in the top 2: both found is perfect.
    assert average_precision([True, True], 5, k=2) == 1.0


def test_ap_is_undefined_without_relevant_chunks():
    with pytest.raises(ValueError):
        average_precision([False, False], 0, k=2)


def test_reciprocal_rank():
    assert reciprocal_rank([False, False, True]) == pytest.approx(1 / 3)
    assert reciprocal_rank([False, False]) == 0.0


def test_mean():
    assert mean([1.0, 0.5]) == 0.75
    assert mean([]) == 0.0
