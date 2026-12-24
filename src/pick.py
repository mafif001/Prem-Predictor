from math import exp, factorial

from scoring import score_prediction

MAX_GOALS = 10
MAX_PICK_GOALS = 5
DRAW_MARGIN = 0.2

"Chance a team scores exactly k goals when it's expected to score `mean`."
def poisson(k: int, mean: float) -> float:
    return mean**k * exp(-mean) / factorial(k)

"the probability of every possible scoreline"
def score_probabilities (home_xg: float, away_xg: float) -> dict[tuple[int, int], float]:
    probs = {}
    for home in range(MAX_GOALS):
        for away in range(MAX_GOALS):
            probs[(home, away)] = poisson(home, home_xg) * poisson(away, away_xg)
    return probs

"avergae points this pick would return, given the chance of each result"
def expected_points(pick: tuple[int, int], probs: dict[tuple[int, int], float]) -> float:
    total = 0.0
    for actual, prob in probs.items():
        total += prob * score_prediction(pick, actual)
    return total

"ranks every possile pick with its expected points"
def rank_picks(home_xg: float, away_xg: float) -> list[tuple[tuple[int, int], float]]:
    probs = score_probabilities(home_xg, away_xg)
    results = []
    for home in range(MAX_PICK_GOALS + 1):
        for away in range(MAX_PICK_GOALS + 1):
            pick = (home, away)
            results.append((pick, expected_points(pick, probs)))
    return sorted(results, key=lambda item: item[1], reverse=True)

"the best pick from the ranked picks"
def best_pick(home_xg: float, away_xg: float) -> tuple[int, int]:
    return rank_picks(home_xg, away_xg) [0][0]

def outcome_probabilities(probs: dict[tuple[int, int], float]) -> tuple[float, float, float]:
    """Add up the score chances into home win, draw and away win chances."""
    home_win = draw = away_win = 0.0
    for (home, away), prob in probs.items():
        if home > away:
            home_win += prob
        elif home == away:
            draw += prob
        else:
            away_win += prob
    return home_win, draw, away_win

if __name__ == "__main__":
    home_xg = 1.5
    away_xg = 1.2
    probs = score_probabilities(home_xg, away_xg)
    mostLikely = max(probs, key=probs.get)

    print(f"Expected goals: {home_xg} - {away_xg}")
    print(f"Most likely score: {mostLikely[0]}-{mostLikely[1]} ({probs[mostLikely]:.1%})")
    print("\nTop 5 picks by expected points:")
    for pick, points in rank_picks(home_xg, away_xg)[:5]:
        print(f"  {pick[0]}-{pick[1]}: {points:.3f}")

def final_pick(
    home_xg: float,
    away_xg: float,
    draw_margin: float = DRAW_MARGIN,
) -> tuple[tuple[int, int], bool]:
    """The pick to actually submit, plus whether the draw rule was used.

    If the xGs are within draw_margin, pick the best draw (usually 1-1).
    Otherwise, pick whatever has the highest expected points.
    """
    if abs(home_xg - away_xg) < draw_margin:
        probs = score_probabilities(home_xg, away_xg)
        draws = [(0, 0), (1, 1), (2, 2)]
        best_draw = max(draws, key=lambda pick: expected_points(pick, probs))
        return best_draw, True

    return best_pick(home_xg, away_xg), False