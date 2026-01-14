import requests
import json

HEADERS = {
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "it-IT,it;q=0.9,en-US;q=0.8,en;q=0.7",
    "Origin": "https://www.pbpstats.com",
    "Referer": "https://www.pbpstats.com/",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
}

def test_league_api():
    url = "https://api.pbpstats.com/get-game-logs-for-entity"
    params = {
        "Season": "2023-24",
        "SeasonType": "Regular Season",
        "EntityId": "NBA", # Testing if 'NBA' or empty works for League
        "EntityType": "League"
    }
    
    print(f"Testing League API with EntityType=League...")
    response = requests.get(url, params=params, headers=HEADERS)
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        results = data.get("results", [])
        print(f"Success! Found {len(results)} game log entries.")
        if results:
            print("Keys in first result:", list(results[0].keys())[:10])
    else:
        print("Failed with EntityType=League. Trying EntityType=Team with empty EntityId...")
        params = {
            "Season": "2023-24",
            "SeasonType": "Regular Season",
            "EntityType": "Team" # Missing EntityId?
        }
        response = requests.get(url, params=params, headers=HEADERS)
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
             data = response.json()
             print(f"Success! Found {len(data.get('results', []))} entries.")

if __name__ == "__main__":
    test_league_api()
