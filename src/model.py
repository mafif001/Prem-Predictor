from dataclasses import dataclass

import pandas as pd

@dataclass
class Ratings:
    base: float
    home_advantage: float
    attack: dict[str, float]
    defense: dict[str, float]

    "predicts how many goals the home and away team will score"
    def expected_goals(self, home_team: str, away_team: str) -> tuple[float, float]:

        home_xg = (self.base * self.home_advantage * self.attack[home_team] * self.defense[away_team])

        away_xg = self.base * self.attack[away_team] * self.defense[home_team]

        return home_xg, away_xg

def simple_ratings(df: pd.DataFrame) -> Ratings:
    """Rate each team from its average goals scored and conceded (1.0 = average)."""
    home_rows = pd.DataFrame({
        "team": df["home_team"],
        "scored": df["home_goals"],
        "conceded": df["away_goals"],
    })
    away_rows = pd.DataFrame({
        "team": df["away_team"],
        "scored": df["away_goals"],
        "conceded": df["home_goals"],
    })
    per_team = pd.concat([home_rows, away_rows]).groupby("team").mean()

    league_avg = (df["home_goals"].mean() + df["away_goals"].mean()) / 2

    return Ratings(
        base=df["away_goals"].mean(),
        home_advantage=df["home_goals"].mean() / df["away_goals"].mean(),
        attack=(per_team["scored"] / league_avg).to_dict(),
        defense=(per_team["conceded"] / league_avg).to_dict(),
    )

def weighted_ratio(
    team: pd.Series,
    weight: pd.Series,
    actual: pd.Series,
    expected: pd.Series,
    prior_goals: float,
) -> dict[str, float]:
    """For each team: (weighted actual goals + prior) / (weighted expected goals + prior)."""
    totals = pd.DataFrame({
        "team": team,
        "actual": weight * actual,
        "expected": weight * expected,
    }).groupby("team").sum()
    return ((totals["actual"] + prior_goals) / (totals["expected"] + prior_goals)).to_dict()


def weighted_ratings(
    df: pd.DataFrame,
    half_life_days: float = 180,
    prior_goals: float = 5,
    rounds: int = 10,
) -> Ratings:
    """Rate each team by its goals compared with what an average team would
    score (or concede) against the same opponents. Recent matches count more."""
    # Recency: a match half_life_days old counts half as much as the newest one
    age_days = (df["date"].max() - df["date"]).dt.days
    weight = 0.5 ** (age_days / half_life_days)

    # League-wide numbers (weighted)
    base = (weight * df["away_goals"]).sum() / weight.sum()
    home_advantage = (weight * df["home_goals"]).sum() / weight.sum() / base

    # One row per team per match
    home_rows = pd.DataFrame({
        "team": df["home_team"],
        "opponent": df["away_team"],
        "at_home": True,
        "scored": df["home_goals"],
        "conceded": df["away_goals"],
        "weight": weight,
    })
    away_rows = pd.DataFrame({
        "team": df["away_team"],
        "opponent": df["home_team"],
        "at_home": False,
        "scored": df["away_goals"],
        "conceded": df["home_goals"],
        "weight": weight,
    })
    games = pd.concat([home_rows, away_rows], ignore_index=True)

    # Home teams get the home advantage boost when scoring
    my_boost = games["at_home"].map({True: home_advantage, False: 1.0})
    their_boost = games["at_home"].map({True: 1.0, False: home_advantage})

    # Start everyone at average, then refine over several rounds
    teams = games["team"].unique()
    attack = {team: 1.0 for team in teams}
    defense = {team: 1.0 for team in teams}

    for _ in range(rounds):
        # Attack: goals scored vs what an average team would score against these opponents
        expected_scored = base * my_boost * games["opponent"].map(defense)
        attack = weighted_ratio(
            games["team"], games["weight"], games["scored"], expected_scored, prior_goals
        )

        # Defense: goals conceded vs what these opponents would score against an average team
        expected_conceded = base * their_boost * games["opponent"].map(attack)
        defense = weighted_ratio(
            games["team"], games["weight"], games["conceded"], expected_conceded, prior_goals
        )

    return Ratings(
        base=float(base),
        home_advantage=float(home_advantage),
        attack=attack,
        defense=defense,
    )
    