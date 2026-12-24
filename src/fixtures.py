import requests

FPL_URL = "https://fantasy.premierleague.com/api/"

NAME_FIXES = {
    "Coventry City": "Coventry",
    "Hull City": "Hull",
    "Ipswich Town": "Ipswich",
    "Man Utd": "Man United",
    "Spurs": "Tottenham",
}

def get_json(endpoint: str):
    """Fetch data from the FPL API and return it as Python dicts and lists."""
    response = requests.get(FPL_URL + endpoint, timeout=10)
    response.raise_for_status()
    return response.json()

def next_gameweek_fixtures() -> tuple[int, list[tuple[str, str]]]:
    """Return the next gameweek number and its fixtures as (home, away) pairs."""
    info = get_json("bootstrap-static/")

    teams = {}
    for team in info ["teams"]:
        name = team["name"]
        teams[team["id"]] = NAME_FIXES.get(name, name)

    #find next gaemweek
    gameweek = None
    for event in info["events"]:
        if event["is_next"]:
            gameweek = event["id"]
            break

    fixtures = []
    for match in get_json(f"fixtures/?event={gameweek}"):
        fixtures.append((teams[match["team_h"]], teams[match["team_a"]]))

    return gameweek, fixtures

if __name__ == "__main__":
    gameweek, fixtures = next_gameweek_fixtures()
    print (f"Gameweek {gameweek}:")
    for home, away in fixtures:
        print(f" {home} vs {away}")
