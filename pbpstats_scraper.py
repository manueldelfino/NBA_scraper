import requests
import pandas as pd
import time
import os
import json
import random
from datetime import datetime

# NBA Team IDs (30 teams)
NBA_TEAMS = {
    "1610612737": "ATL", "1610612738": "BOS", "1610612739": "CLE", "1610612740": "NOP",
    "1610612741": "CHI", "1610612742": "DAL", "1610612743": "DEN", "1610612744": "GSW",
    "1610612745": "HOU", "1610612746": "LAC", "1610612747": "LAL", "1610612748": "MIA",
    "1610612749": "MIL", "1610612750": "MIN", "1610612751": "BKN", "1610612752": "NYK",
    "1610612753": "ORL", "1610612754": "IND", "1610612755": "PHI", "1610612756": "PHX",
    "1610612757": "POR", "1610612758": "SAC", "1610612759": "SAS", "1610612760": "OKC",
    "1610612761": "TOR", "1610612762": "UTA", "1610612763": "MEM", "1610612764": "WAS",
    "1610612765": "DET", "1610612766": "CHA"
}

SEASONS = [
    "2015-16", "2016-17", "2017-18", "2018-19", "2019-20", "2020-21",
    "2021-22", "2022-23", "2023-24", "2024-25", "2025-26"
]

DATA_FILE = "nba_all_stats.csv"
BASE_URL = "https://api.pbpstats.com/get-game-logs/nba"
HEADERS = {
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

def fetch_game_logs(team_id, season, season_type="Regular Season", retries=5):
    params = {
        "Season": season,
        "SeasonType": season_type,
        "EntityId": team_id,
        "EntityType": "Team"
    }
    headers = HEADERS
    for i in range(retries):
        try:
            response = requests.get(BASE_URL, params=params, headers=headers, timeout=30)
            if i == 0:
                print(f"\n      URL: {response.url}")
            
            if response.status_code == 200:
                data = response.json()
                results = data.get("results", [])
                if not results:
                    results = data.get("multi_row_table_data", [])
                
                if not results:
                    print(f"      [200 OK] Results list is empty. Retrying in 10s...")
                    if i < retries - 1:
                        time.sleep(10)
                        continue
                return results
            else:
                print(f"\n      Error: Status {response.status_code}")
                if response.status_code in [429, 503]:
                     print(f"      Rate limit or Server Busy. Sleeping 30s...")
                     time.sleep(30)
                     continue 
                return []
        except Exception as e:
            print(f"\n      Exception: {e}")
            time.sleep(5)
    return []

def save_logs(logs, team_abbr, season, season_type):
    if not logs:
        return
    
    for log in logs:
        log['TeamAbbr'] = team_abbr
        log['Season'] = season
        log['SeasonType'] = season_type
    
    df_new = pd.DataFrame(logs)
    
    # Validations: Remove rows with no Date or GameId
    if 'Date' in df_new.columns and 'GameId' in df_new.columns:
        df_new.dropna(subset=['Date', 'GameId'], inplace=True)
    
    if df_new.empty:
        return

    # Ensure Date is at the start if it exists
    cols = list(df_new.columns)
    if 'Date' in cols:
        cols.insert(0, cols.pop(cols.index('Date')))
        df_new = df_new[cols]

    file_exists = os.path.exists(DATA_FILE)
    
    if file_exists:
        try:
            # Read existing header
            existing_cols = pd.read_csv(DATA_FILE, nrows=0).columns.tolist()
            
            # Check for new columns in the fresh data
            new_cols_set = set(df_new.columns)
            existing_cols_set = set(existing_cols)
            
            if not new_cols_set.issubset(existing_cols_set):
                print(f"  [Smart Schema Update] Found {len(new_cols_set - existing_cols_set)} new columns from API. Expanding CSV schema...")
                try:
                    df_old = pd.read_csv(DATA_FILE)
                    # Concatenate old and new (auto-aligns and adds NaN for missing values)
                    df_combined = pd.concat([df_old, df_new], ignore_index=True)
                    df_combined.to_csv(DATA_FILE, index=False)
                    print(f" Saved {len(logs)} games with expanded schema ({len(df_combined.columns)} cols).")
                    return
                except Exception as e:
                    print(f"Error expanding schema: {e}. Falling back to subset append.")
            
            # If no new columns, just align and append (faster)
            for col in existing_cols:
                if col not in df_new.columns:
                    df_new[col] = pd.NA
            
            # Important: strictly order by existing columns for append mode
            df_new = df_new[existing_cols]
            
        except Exception as e:
            print(f"Error reading existing file header: {e}")
            return

    # Append or Write (if not handled by schema expansion above)
    if not file_exists:
        df_new.to_csv(DATA_FILE, index=False)
        print(f" Saved {len(logs)} games (CREATED: {len(df_new.columns)} columns detected).")
    else:
        try:
            df_new.to_csv(DATA_FILE, mode='a', header=False, index=False)
            print(f" Saved {len(logs)} games (APPENDED).")
        except Exception as e:
            print(f"Error appending CSV: {e}")

def main():
    print("Smart Scraping Mode: Active")
    print(" - Auto-detecting schema from API")
    print(" - Handling duplicates and schema evolution")
    
    # Load existing data header and info
    if os.path.exists(DATA_FILE):
        try:
            df_existing = pd.read_csv(DATA_FILE)
            initial_len = len(df_existing)
            df_existing.drop_duplicates(inplace=True)
            if len(df_existing) < initial_len:
                print(f"Removed {initial_len - len(df_existing)} duplicates from existing data.")
            print(f"Loaded existing data with {len(df_existing)} games.")
        except Exception:
            print("Error reading existing file. Starting fresh.")
            df_existing = pd.DataFrame()
    else:
        df_existing = pd.DataFrame()
        print("No existing data found. Starting fresh.")

    for season in SEASONS:
        print(f"\nProcessing Season: {season}")
        for team_id, team_abbr in NBA_TEAMS.items():
            # Initialize skip flags
            skip_regular_season = False
            skip_playoffs = False
            
            # Check if we already have this team for this season
            if not df_existing.empty:
                existing_team_season = df_existing[
                    (df_existing['Season'] == season) & 
                    (df_existing['TeamAbbr'] == team_abbr)
                ]
                
                # Check for Regular Season and Playoffs
                for stype in ["Regular Season", "Playoffs"]:
                    # Skip logic: only skip if we have meaningful data (e.g. at least one game with Assists)
                    has_data = False
                    stype_data = existing_team_season[existing_team_season['SeasonType'] == stype]
                    if len(stype_data) > 0:
                        # Check if high-value stats are present (were missing in old scraper)
                        if 'Assists' in stype_data.columns and not stype_data['Assists'].isnull().all():
                             has_data = True
                    
                    if has_data:
                        print(f"  Skipping {team_abbr} {season} {stype} (Data already presents).")
                        if stype == "Regular Season":
                            skip_regular_season = True
                        else:
                            skip_playoffs = True
            
            print(f"  Fetching {team_abbr} ({season})...", end="", flush=True)
            
            # Fetch & Save Regular Season IMMEDIATELY
            if not skip_regular_season:
                logs = fetch_game_logs(team_id, season, "Regular Season")
                save_logs(logs, team_abbr, season, "Regular Season")
            else:
                logs = [] # Ensure logs is defined for the check below

            # Fetch & Save Playoffs IMMEDIATELY
            if not skip_playoffs:
                playoff_logs = fetch_game_logs(team_id, season, "Playoffs")
                save_logs(playoff_logs, team_abbr, season, "Playoffs")
            else:
                playoff_logs = [] # Ensure playoff_logs is defined for the check below
            
            if not logs and not playoff_logs:
                 print(" No data found.")
            
            # Respectful delay
            time.sleep(10)

    print(f"\nScrape process finished. Data available in {DATA_FILE}")
    
    # Final duplicate cleanup to ensure file health after possible re-fetches
    if os.path.exists(DATA_FILE):
        print("Performing final duplicate cleanup...")
        try:
            df_final = pd.read_csv(DATA_FILE)
            initial_len = len(df_final)
            # Drop duplicates based on core unique identifiers
            subset_cols = ['GameId', 'EntityId', 'TeamAbbr', 'Season', 'SeasonType']
            # Only use columns that exist
            subset_cols = [c for c in subset_cols if c in df_final.columns]
            df_final.drop_duplicates(subset=subset_cols, keep='last', inplace=True)
            
            if len(df_final) < initial_len:
                df_final.to_csv(DATA_FILE, index=False)
                print(f"Removed {initial_len - len(df_final)} duplicate entries. Total games: {len(df_final)}")
            else:
                print("No duplicates found.")
        except Exception as e:
            print(f"Error during final cleanup: {e}")

if __name__ == "__main__":
    main()
