import pandas as pd
import pytest

from model import simple_ratings, weighted_ratings


def tiny_league() -> pd.DataFrame:
    """Two teams, two matches: A beat B 2-0 at home, then drew 1-1 away."""
    return pd.DataFrame({
        "home_team": ["A", "B"],
        "away_team": ["B", "A"],
        "home_goals": [2, 1],
        "away_goals": [0, 1],
    })

def test_home_advantage():
    ratings = simple_ratings(tiny_league())
    assert ratings.home_advantage == pytest.approx(3.0)


def test_better_team_has_better_ratings():
    ratings = simple_ratings(tiny_league())
    assert ratings.attack["A"] > ratings.attack["B"]
    assert ratings.defense["A"] < ratings.defense["B"]


def test_attack_ratings_average_to_one():
    ratings = simple_ratings(tiny_league())
    average = sum(ratings.attack.values()) / len(ratings.attack)
    assert average == pytest.approx(1.0)
def tiny_league_with_dates() -> pd.DataFrame:
    df = tiny_league()
    df["date"] = pd.to_datetime(["2026-01-01", "2026-01-08"])
    return df


def test_weighted_better_team_has_better_ratings():
    ratings = weighted_ratings(tiny_league_with_dates())
    assert ratings.attack["A"] > ratings.attack["B"]
    assert ratings.defense["A"] < ratings.defense["B"]


def test_weighted_home_advantage_is_positive():
    ratings = weighted_ratings(tiny_league_with_dates())
    assert ratings.home_advantage > 1.0


def test_shrinkage_pulls_toward_average():
    no_shrink = weighted_ratings(tiny_league_with_dates(), prior_goals=0)
    shrunk = weighted_ratings(tiny_league_with_dates(), prior_goals=5)
    assert abs(shrunk.attack["A"] - 1.0) < abs(no_shrink.attack["A"] - 1.0)


def test_expected_goals():
    ratings = simple_ratings(tiny_league())
    home_xg, away_xg = ratings.expected_goals("A", "B")
    assert home_xg == pytest.approx(3.375)
    assert away_xg == pytest.approx(0.125)