import pytest
from scoring import score_prediction

@pytest.mark.parametrize(
    "pred, actual, expected",
    [
        ((2, 0), (2, 0), 3),  # exact score
        ((2, 0), (3, 1), 2),  # same margin
        ((1, 0), (4, 3), 2),  # same margin, high scoring
        ((2, 0), (1, 0), 1),  # right outcome, wrong margin
        ((0, 1), (1, 3), 1),  # away win, wrong margin
        ((1, 0), (0, 1), 0),  # wrong outcome
        ((2, 2), (1, 1), 2),  # draw, within 1 goal
        ((0, 0), (1, 1), 2),  # draw, within 1 goal
        ((3, 3), (1, 1), 1),  # draw, more than 1 goal apart
        ((1, 1), (0, 1), 0),  # wrong outcome off by one goal
    ],
)

def test_score_prediction(pred, actual, expected):
    assert score_prediction(pred, actual) == expected