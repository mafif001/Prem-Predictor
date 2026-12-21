def get_outcome(home_goals: int, away_goals: int) -> str:
    if home_goals > away_goals:
        return "H"
    elif home_goals < away_goals:
        return "A"
    else:
        return "D"

def score_prediction(pred: tuple(int, int), actual: tuple[int, int]) ->int:
    pred_home, pred_away = pred
    actual_home, actual_away = actual

    if pred == actual:
        return 3

    pred_outcome = get_outcome(pred_home, pred_away)
    actual_outcome = get_outcome(actual_home, actual_away)

    if pred_outcome != actual_outcome:
        return 0
    
    if actual_outcome == "D":
        if abs(pred_home - actual_home) <= 1:
            return 2
        return 1

    if pred_home - pred_away == actual_home - actual_away:
        return 2
    return 1