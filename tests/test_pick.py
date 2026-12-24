import pytest

from pick import best_pick, final_pick, outcome_probabilities, score_probabilities



def test_close_xg_picks_a_draw():
    pick, used_draw_rule = final_pick(1.3, 1.25)
    assert pick == (1, 1)
    assert used_draw_rule


def test_very_low_scoring_close_game_picks_0_0():
    pick, used_draw_rule = final_pick(0.6, 0.6)
    assert pick == (0, 0)
    assert used_draw_rule


def test_clear_favourite_ignores_draw_rule():
    pick, used_draw_rule = final_pick(2.0, 1.0)
    assert pick == best_pick(2.0, 1.0)
    assert not used_draw_rule


def test_draw_margin_zero_turns_rule_off():
    pick, used_draw_rule = final_pick(1.3, 1.3, draw_margin=0)
    assert not used_draw_rule
    

def test_outcome_probabilities_add_up_and_favour_stronger_team():
    home_win, draw, away_win = outcome_probabilities(score_probabilities(2.0, 0.8))
    assert home_win + draw + away_win == pytest.approx(1.0, abs=1e-4)
    assert home_win > away_win
