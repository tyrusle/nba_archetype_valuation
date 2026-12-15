import csv
import time
from nba_api.stats.endpoints import leaguedashplayerstats

SEASONS = ['2021-22', '2022-23', '2023-24', '2024-25', '2025-26']

ADV_COLS = [
    'OFF_RATING', 'DEF_RATING', 'NET_RATING',
    'AST_PCT', 'AST_TO', 'OREB_PCT', 'DREB_PCT', 'REB_PCT',
    'TS_PCT', 'USG_PCT', 'PACE', 'PIE'
]

def fetch_nba_stats(seasons):
    all_rows = []
    fieldnames = None

    for season in seasons:
        print(f"Fetching {season} stats...")

        base_dict = leaguedashplayerstats.LeagueDashPlayerStats(
            season=season,
            per_mode_detailed='PerGame',
            measure_type_detailed_defense='Base'
        ).get_normalized_dict()['LeagueDashPlayerStats']

        time.sleep(1.5)

        adv_dict = leaguedashplayerstats.LeagueDashPlayerStats(
            season=season,
            per_mode_detailed='PerGame',
            measure_type_detailed_defense='Advanced'
        ).get_normalized_dict()['LeagueDashPlayerStats']

        adv_lookup = {row['PLAYER_ID']: row for row in adv_dict}

        for row in base_dict:
            pid = row['PLAYER_ID']
            adv_row = adv_lookup.get(pid, {})
            for col in ADV_COLS:
                row[col] = adv_row.get(col)
            row['SEASON'] = season
            all_rows.append(row)

        if fieldnames is None and all_rows:
            fieldnames = list(all_rows[0].keys())

        time.sleep(1.5)

    output_path = 'data/raw/nba_player_stats_5yr.csv'
    with open(output_path, mode='w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(all_rows)

    print(f"Saved {len(all_rows)} rows to {output_path}")

if __name__ == "__main__":
    fetch_nba_stats(SEASONS)
