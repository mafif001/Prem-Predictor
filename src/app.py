import pandas as pd
import streamlit as st

from data import CURRENT_SEASON, PAST_SEASONS, load_seasons
from fixtures import next_gameweek_fixtures
from model import Ratings, weighted_ratings
from predictions import build_predictions
from pick import DRAW_MARGIN


st.set_page_config(page_title="Prem Predictor", page_icon="⚽", layout="wide")


@st.cache_data(ttl="6h")
def get_results() -> pd.DataFrame:
    return load_seasons(PAST_SEASONS + [CURRENT_SEASON])


@st.cache_data(ttl="1h")
def get_fixtures() -> tuple[int, list[tuple[str, str]]]:
    """Get next gameweek's fixtures from the FPL API (saved for 1 hour)."""
    return next_gameweek_fixtures()


@st.cache_data(ttl="6h")
def get_ratings() -> Ratings:
    """Rate every team (saved separately for each half-life setting)."""
    return weighted_ratings(get_results())


# ---------- Page ----------
st.title("⚽ Prem Predictor")
st.caption("Premier League score predictions, built to win a weekly prediction game.")

results = get_results()
ratings = get_ratings()
gameweek, fixtures = get_fixtures()

st.subheader(f"Gameweek {gameweek} picks")
st.caption(f"Based on results up to {results['date'].max():%d %B %Y}")
st.dataframe(build_predictions(ratings, fixtures, DRAW_MARGIN), hide_index=True)

st.subheader("Team ratings")
st.caption("1.00 = league average. Attack: higher is better. Defense: lower is better.")
current_teams = sorted(set(results[results["season"] == CURRENT_SEASON]["home_team"]))
ratings_table = pd.DataFrame({
    "Team": current_teams,
    "Attack": [round(ratings.attack[team], 2) for team in current_teams],
    "Defense": [round(ratings.defense[team], 2) for team in current_teams],
}).sort_values("Attack", ascending=False)
st.dataframe(ratings_table, hide_index=True)

with st.expander("How it works"):
    st.markdown(
        """
1. **Ratings:** each team's goals scored and conceded are compared with what an
   average team would manage against the same opponents. Recent matches count more.
2. **Expected goals:** base rate × home advantage × attack × opponent's defense.
3. **Score chances:** a Poisson model turns expected goals into the chance of every scoreline.
4. **Pick:** the score with the highest expected points under our scoring rules
   (3 exact score, 2 correct margin, 1 correct result). Very close games get a draw.
"""
    )