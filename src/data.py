import pandas as pd

BASE_URL = "https://www.football-data.co.uk/mmz4281/{season}/E0.csv"

CURRENT_SEASON = "2627"
PAST_SEASONS = ["2122", "2223", "2324", "2425", "2526"]


def load_one_season(season: str) -> pd.DataFrame:
    url = BASE_URL.format(season=season)
    df = pd.read_csv(url)

    df = df[["Date", "HomeTeam", "AwayTeam", "FTHG", "FTAG"]]

    df = df.rename(columns={
        "Date": "date",
        "HomeTeam": "home_team",
        "AwayTeam": "away_team",
        "FTHG": "home_goals",
        "FTAG": "away_goals",

    })

    df["date"] = pd.to_datetime(df["date"], dayfirst=True)

    df = df.dropna(subset=["home_goals", "away_goals"])
    df["season"] = season
    return df

def load_seasons(seasons: list[str]) -> pd.DataFrame:
    frames = []
    for season in seasons:
        frames.append(load_one_season(season))
    return pd.concat(frames, ignore_index=True)