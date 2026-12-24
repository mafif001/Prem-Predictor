from data import CURRENT_SEASON, PAST_SEASONS, load_seasons

df = load_seasons(PAST_SEASONS + [CURRENT_SEASON])

print ("Matches per season:")
print (df.groupby("season").size())

current = df[df["season"] == CURRENT_SEASON]
print(f"\nLatest match in data: {current['date'].max().date()}")

home_win = (df["home_goals"] > df["away_goals"]).mean()
draw = (df["home_goals"] == df["away_goals"]).mean()
away_win = (df["home_goals"] < df["away_goals"]).mean()

print(f"\nHome win: {home_win:.1%}")
print(f"Draw:     {draw:.1%}")
print(f"Away win: {away_win:.1%}")

scores = df["home_goals"].astype(int).astype(str) + "-" + df["away_goals"].astype(int).astype(str)
print("\nMost common scores: ")
print(scores.value_counts().head(10))