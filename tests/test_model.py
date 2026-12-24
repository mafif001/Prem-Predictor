import pandas as pd
import pytest

from model import simple_ratings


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