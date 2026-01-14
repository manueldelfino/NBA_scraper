import requests
import random
import time
import pandas as pd

BASE_URL = "https://api.pbpstats.com/get-game-logs/nba"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}
def debug_fetch():
    team_id = "1610612747" # LAL
    season = "2023-24"
    params = {
        "Season": season,
        "SeasonType": "Regular Season",
        "EntityId": team_id,
        "EntityType": "Team"
    }
    print(f"Testing {team_id} for {season}...")
    response = requests.get(BASE_URL, params=params, headers=HEADERS, timeout=20)
    print(f"Status Code: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        logs = data.get("results", [])
        print(f"Found {len(logs)} games.")
        if len(logs) > 0:
            print("First game ID:", logs[0].get("GameId"))
    else:
        print(f"Error: {response.text}")

if __name__ == "__main__":
    debug_fetch()
