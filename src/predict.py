from data import CURRENT_SEASON, PAST_SEASONS, load_seasons
from fixtures import next_gameweek_fixtures
from model import weighted_ratings
from pick import DRAW_MARGIN
from predictions import build_predictions

df = load_seasons(PAST_SEASONS + [CURRENT_SEASON])
ratings = weighted_ratings(df)

print(f"Base: {ratings.base:.2f}   Home advantage: {ratings.home_advantage:.2f}")

# Only show teams in this season (ratings also include relegated teams)
current_teams = set(df[df["season"] == CURRENT_SEASON]["home_team"])

print("\nTeams, best attack first (defense: lower is better):")
for team in sorted(current_teams, key=ratings.attack.get, reverse=True):
    print(f"  {team:<15} attack {ratings.attack[team]:.2f}   defense {ratings.defense[team]:.2f}")

gameweek, fixtures = next_gameweek_fixtures()

print(f"\nGameweek {gameweek} picks:")
table = build_predictions(ratings, fixtures, DRAW_MARGIN)
print(table.to_string(index=False))