import requests
import json

def test_api():
    # Lakers ID: 1610612747
    # Season: 2023-24
    url = "https://api.pbpstats.com/get-game-logs/nba"
    params = {
        "Season": "2023-24",
        "SeasonType": "Regular Season",
        "EntityId": "1610612747",
        "EntityType": "Team"
    }
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    
    print(f"Testing URL: {url} with params {params}")
    response = requests.get(url, params=params, headers=headers)
    print(f"Final URL: {response.url}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"SUCCESS! Response Keys: {list(data.keys())}")
        
        results = data.get("results", [])
        if not results:
             results = data.get("multi_row_table_data", [])
             
        if results:
            print(f"Results length: {len(results)}")
            # Print ALL keys from the first game to verify available stats
            first_game = results[0]
            print("ALL AVAILABLE COLUMNS:", list(first_game.keys()))
        else:
            print("No 'results' key found!")
    else:
        print(f"Failed with status code: {response.status_code}")
        print("Response:", response.text)

if __name__ == "__main__":
    test_api()
