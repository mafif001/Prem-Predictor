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

    return Ratings (
        base=df["away_goals"].mean(),
        home_advantage=df["home_goals"].mean() / df["away_goals"].mean(),
        attack=(per_team["scored"] / league_avg).to_dict(),
        defense=(per_team["conceded"] / league_avg).to_dict(),
    )
    