import pandas as pd
import os
from pbpstats_scraper import fetch_game_logs, save_logs

def verify():
    team_id = "1610612737" # ATL
    team_abbr = "ATL"
    season = "2025-26"
    season_type = "Regular Season"
    
    print(f"Fetching logs for {team_abbr} {season}...")
    logs = fetch_game_logs(team_id, season, season_type)
    
    if not logs:
        print("FAILED: No logs fetched.")
        return

    print(f"Fetched {len(logs)} games. Saving to CSV...")
    save_logs(logs, team_abbr, season, season_type)
    
    # Check the CSV
    if os.path.exists("nba_game_logs.csv"):
        df = pd.read_csv("nba_game_logs.csv")
        print(f"CSV now has {len(df.columns)} columns.")
        
        target_keys = ["OffPoss", "AtRimFGM", "ShotQualityAvg", "PenaltyOffPoss"]
        print("\nSCANNED COLUMNS IN CSV:")
        found_any = False
        for key in target_keys:
            if key in df.columns:
                print(f"  - {key}: FOUND")
                found_any = True
            else:
                print(f"  - {key}: MISSING")
        
        if found_any:
            print("\nSUCCESS: Detailed stats are now being saved to the CSV.")
        else:
            print("\nFAILURE: Detailed stats were not found in the CSV columns.")
    else:
        print("FAILED: CSV file not found.")

if __name__ == "__main__":
    verify()
