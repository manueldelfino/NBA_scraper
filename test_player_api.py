import requests
import json

HEADERS = {
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "it-IT,it;q=0.9,en-US;q=0.8,en;q=0.7",
    "Origin": "https://www.pbpstats.com",
    "Referer": "https://www.pbpstats.com/",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
}

def test():
    url = "https://api.pbpstats.com/get-team-players-for-season"
    params = {
        "Season": "2015-16",
        "TeamId": "1610612737",
        "SeasonType": "Regular Season"
    }
    
    print(f"Testing {url}...")
    response = requests.get(url, params=params, headers=HEADERS)
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print("Keys:", list(data.keys()))
        players = data.get('players', [])
        if isinstance(players, list):
            print(f"Found {len(players)} players.")
            if players:
                print("First player sample:", players[0])
        elif isinstance(players, dict):
             print(f"Players is a dict with keys: {list(players.keys())}")
             # Check if it's one of those { "id": "Name" } dicts
             sample_key = list(players.keys())[0] if players else None
             if sample_key:
                 print(f"Sample entry: {sample_key} -> {players[sample_key]}")

if __name__ == "__main__":
    test()
