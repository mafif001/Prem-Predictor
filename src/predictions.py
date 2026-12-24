import pandas as pd

from model import Ratings
from pick import final_pick, outcome_probabilities, rank_picks, score_probabilities

CLOSE_CALL = 0.02

def build_predictions(
    ratings: Ratings,
    fixtures: list[tuple[str, str]],
    draw_margin: float,
    close_call: float = CLOSE_CALL,
)-> pd.DataFrame:
    rows = []
    for home, away in fixtures:
        home_xg, away_xg = ratings.expected_goals(home, away)
        probs = score_probabilities(home_xg, away_xg)
        home_win, draw, away_win = outcome_probabilities(probs)

        most_likely = max(probs, key=probs.get)


        pick, used_draw_rule = final_pick(home_xg, away_xg, draw_margin)
        (top, top_points), (second, second_points) = rank_picks(home_xg, away_xg)[:2]

        if used_draw_rule:
            note = "Draw rule"
        elif top_points - second_points < close_call:
            note = f"Close call: {second[0]}-{second[1]} is just as good"
        else:
            note = ""

        rows.append({
            "Home": home,
            "Away": away,
            "xG": f"{home_xg:.2f} - {away_xg:.2f}",
            "Home win": f"{home_win:.0%}",
            "Draw": f"{draw:.0%}",
            "Away win": f"{away_win:.0%}",
            "Pick": f"{most_likely[0]}-{most_likely[1]}",
            "Note": note,
        })
    return pd.DataFrame(rows)
