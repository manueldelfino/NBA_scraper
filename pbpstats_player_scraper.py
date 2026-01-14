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

DATA_FILE = "nba_player_all_stats.csv"
LOG_BASE_URL = "https://api.pbpstats.com/get-game-logs/nba"
ROSTER_URL = "https://api.pbpstats.com/get-team-players-for-season"

HEADERS = {
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "it-IT,it;q=0.9,en-US;q=0.8,en;q=0.7",
    "Connection": "keep-alive",
    "Origin": "https://www.pbpstats.com",
    "Referer": "https://www.pbpstats.com/",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Safari/537.36",
}

def get_team_roster(team_id, season, season_type="Regular Season", retries=5):
    params = {
        "Season": season,
        "TeamId": team_id,
        "SeasonType": season_type
    }
    for i in range(retries):
        try:
            response = requests.get(ROSTER_URL, params=params, headers=HEADERS, timeout=30)
            if response.status_code == 200:
                data = response.json()
                players_dict = data.get('players', {})
                # returns a dict {player_id: name}
                return players_dict
            elif response.status_code in [429, 503]:
                time.sleep(30 * (i + 1))
                continue
            return {}
        except Exception as e:
            if i == retries - 1:
                print(f"Error fetching roster for {team_id} {season}: {e}")
            time.sleep(10)
    return {}

def fetch_player_logs(player_id, season, season_type="Regular Season", retries=5):
    params = {
        "Season": season,
        "SeasonType": season_type,
        "EntityId": player_id,
        "EntityType": "Player"
    }
    for i in range(retries):
        try:
            response = requests.get(LOG_BASE_URL, params=params, headers=HEADERS, timeout=30)
            if response.status_code == 200:
                data = response.json()
                results = data.get("multi_row_table_data", [])
                if not results:
                    results = data.get("results", [])
                return results
            elif response.status_code in [429, 503]:
                time.sleep(30 * (i + 1))
                continue
            else:
                return []
        except Exception:
            time.sleep(10)
    return []

def save_player_logs(logs, player_name, player_id, team_abbr, season, season_type):
    if not logs:
        return
    
    for log in logs:
        log['Name'] = player_name
        log['PlayerId'] = player_id
        log['TeamAbbr'] = team_abbr
        log['Season'] = season
        log['SeasonType'] = season_type
    
    df_new = pd.DataFrame(logs)
    
    if 'Date' in df_new.columns and 'GameId' in df_new.columns:
        df_new.dropna(subset=['Date', 'GameId'], inplace=True)
    
    if df_new.empty:
        return

    file_exists = os.path.exists(DATA_FILE)
    if file_exists:
        try:
            existing_cols = pd.read_csv(DATA_FILE, nrows=0).columns.tolist()
            new_cols = [c for c in df_new.columns if c not in existing_cols]
            
            if new_cols:
                # Schema expansion
                df_old = pd.read_csv(DATA_FILE)
                df_combined = pd.concat([df_old, df_new], ignore_index=True)
                df_combined.to_csv(DATA_FILE, index=False)
                return
            
            # Align columns for append
            for col in existing_cols:
                if col not in df_new.columns:
                    df_new[col] = pd.NA
            df_new = df_new[existing_cols]
            df_new.to_csv(DATA_FILE, mode='a', header=False, index=False)
        except Exception as e:
            print(f"Error saving: {e}")
    else:
        df_new.to_csv(DATA_FILE, index=False)

def main():
    print("NBA Player Stats Scraper: Starting...")
    
    # Load existing data to support resuming
    if os.path.exists(DATA_FILE):
        try:
            df_existing = pd.read_csv(DATA_FILE)
            print(f"Loaded existing data with {len(df_existing)} logs.")
        except Exception as e:
            print(f"Error reading existing file: {e}")
            df_existing = pd.DataFrame()
    else:
        df_existing = pd.DataFrame()

    for season in SEASONS:
        print(f"\nProcessing Season: {season}")
        for team_id, team_abbr in NBA_TEAMS.items():
            for season_type in ["Regular Season", "Playoffs"]:
                print(f"  Fetching Roster: {team_abbr} ({season_type})...", end="", flush=True)
                roster = get_team_roster(team_id, season, season_type)
                print(f" Found {len(roster)} players.")
                
                # Pre-calculate existing combinations for this season/team/type to speed up skipping
                # Actually, let's do it once at the start for the whole file
                if 'existing_keys' not in locals() and not df_existing.empty:
                    print("    Indexing existing data for faster skipping...", end="", flush=True)
                    existing_keys = set(zip(
                        df_existing['Season'].astype(str), 
                        df_existing['SeasonType'].astype(str), 
                        df_existing['PlayerId'].astype(str)
                    ))
                    print(" Done.")
                elif 'existing_keys' not in locals():
                    existing_keys = set()

                for pid, name in roster.items():
                    # Skip logic: check if we already have logs for this player in this season/type
                    key = (str(season), str(season_type), str(pid))
                    if key in existing_keys:
                            print(f"    - {name} ({pid})... Already exists. Skipping.")
                            continue

                    print(f"    - {name} ({pid})...", end="", flush=True)
                    logs = fetch_player_logs(pid, season, season_type)
                    if logs:
                        save_player_logs(logs, name, pid, team_abbr, season, season_type)
                        print(f" Saved {len(logs)} games.")
                    else:
                        print(" No data.")
                    time.sleep(5) # Delay between players to avoid rate limits
    
    print("\nScraping complete!")

if __name__ == "__main__":
    main()
