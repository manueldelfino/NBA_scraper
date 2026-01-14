import requests
import json

def test_user_api():
    url = "https://api.pbpstats.com/get-game-logs/nba"
    params = {
        "Season": "2023-24",
        "SeasonType": "Playoffs",
        "EntityId": "1610612738", # BOS (won the chip)
        "EntityType": "Team"
    }
    headers = {
        "Accept": "application/json, text/plain, */*",
        "Accept-Language": "it-IT,it;q=0.9,en-US;q=0.8,en;q=0.7",
        "Connection": "keep-alive",
        "Origin": "https://www.pbpstats.com",
        "Referer": "https://www.pbpstats.com/",
        "Sec-Fetch-Dest": "empty",
        "Sec-Fetch-Mode": "cors",
        "Sec-Fetch-Site": "same-site",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Safari/537.36",
        "sec-ch-ua": '"Google Chrome";v="143", "Chromium";v="143", "Not A(Brand";v="24"',
        "sec-ch-ua-mobile": "?0",
        "sec-ch-ua-platform": '"Windows"'
    }
    
    print(f"Testing URL: {url} with user headers")
    response = requests.get(url, params=params, headers=headers)
    print(f"Status Code: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        results = data.get("results", [])
        if not results:
             results = data.get("multi_row_table_data", [])
             
        if results:
            print(f"Found {len(results)} games.")
            first_game = results[0]
            print("\nALL AVAILABLE KEYS:")
            all_keys = sorted(list(first_game.keys()))
            for i in range(0, len(all_keys), 5):
                print(", ".join(all_keys[i:i+5]))
            
            # Check for specific missing stats
            target_keys = ["Assists", "Rebounds", "Turnovers", "Fouls", "OffPoss", "AtRimFGM"]
            print("\nCHECKING FOR SPECIFIC STATS:")
            for key in target_keys:
                print(f"  - {key}: {'FOUND' if key in first_game else 'MISSING'}")
        else:
            print("No data in results/multi_row_table_data")
    else:
        print(f"Error: {response.text}")

if __name__ == "__main__":
    test_user_api()
