import requests
import json

HEADERS = {
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "it-IT,it;q=0.9,en-US;q=0.8,en;q=0.7",
    "Origin": "https://www.pbpstats.com",
    "Referer": "https://www.pbpstats.com/",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
}

def inspect_team_log_json():
    url = "https://api.pbpstats.com/get-game-logs/nba"
    params = {
        "Season": "2015-16",
        "SeasonType": "Regular Season",
        "EntityId": "1610612737",
        "EntityType": "Team"
    }
    
    print("Fetching ATL 2015-16 team logs full JSON...")
    response = requests.get(url, params=params, headers=HEADERS)
    if response.status_code == 200:
        data = response.json()
        print("Top level keys:", list(data.keys()))
        # Check if there's anything besides results or table data
        for key in data:
            if key not in ['results', 'multi_row_table_data', 'single_row_table_data']:
                print(f"Interesting key: {key} -> {str(data[key])[:200]}")
    else:
        print(f"Failed: {response.status_code}")

if __name__ == "__main__":
    inspect_team_log_json()
