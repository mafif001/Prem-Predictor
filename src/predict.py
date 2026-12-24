from data import CURRENT_SEASON, load_seasons
from fixtures import next_gameweek_fixtures
from model import simple_ratings
from pick import rank_picks

df = load_seasons([CURRENT_SEASON])
ratings = simple_ratings(df)

print(f"Base: {ratings.base:.2f}   Home advantage: {ratings.home_advantage:.2f}")
print("\nTeams, best attack first (defense: lower is better):")

for team in sorted(ratings.attack, key=ratings.attack.get, reverse=True):
    print(f"  {team:<15} attack {ratings.attack[team]:.2f}   defense {ratings.defense[team]:.2f}")

gameweek, fixtures = next_gameweek_fixtures()

print(f"\nGameweek {gameweek} picks:")
for home, away in fixtures:
    home_xg, away_xg = ratings.expected_goals(home, away)
    pick, points = rank_picks(home_xg, away_xg)[0]

    print(
        f"  {home:<15} vs {away:<15} xG {home_xg:.2f}-{away_xg:.2f}"
        f"  ->  pick {pick[0]}-{pick[1]}  ({points:.2f} expected pts)"
    )