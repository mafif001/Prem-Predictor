import pytest

from pick import best_pick, score_probabilities


def test_probabilities_add_up_to_one():
    probs = score_probabilities(1.5, 1.2)
    assert sum(probs.values()) == pytest.approx(1.0, abs=1e-4)


def test_big_home_favourite_gets_home_win_pick():
    home, away = best_pick(3.0, 0.5)
    assert home > away


def test_even_low_scoring_match_picks_1_1():
    assert best_pick(1.0, 1.0) == (1, 1)


# 1-1 is the single most likely score here, but 1-0 earns more points on average
def test_best_pick_is_not_always_most_likely_score():
    assert best_pick(1.5, 1.2) == (1, 0)