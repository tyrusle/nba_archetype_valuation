import csv
import re
import unicodedata

# Official NBA Salary Cap by season (used to normalize salaries across years)
SALARY_CAP = {
    '2021-22': 112414000,
    '2022-23': 123655000,
    '2023-24': 136021000,
    '2024-25': 140588000,
    '2025-26': 154647000,
}

# Manual overrides for nicknames / legal name differences between NBA.com and ESPN
NAME_OVERRIDES = {
    'nicolas claxton': 'nic claxton',
    'herb jones': 'herbert jones',
    'cam thomas': 'cameron thomas',
    'gg jackson': 'gregory jackson',
    'moe wagner': 'moritz wagner',
    'kenyon martin': 'kj martin',
    'xavier tillman sr': 'xavier tillman',
    'alex sarr': 'alexandre sarr',
    'carlton carrington': 'bub carrington',
    'ron holland': 'ronald holland',
}

def normalize_name(name):
    # Remove accents (e.g., Jokić -> Jokic, Dončić -> Doncic)
    name = unicodedata.normalize('NFKD', name).encode('ASCII', 'ignore').decode('utf-8')
    name = name.lower().strip()
    # Remove periods, apostrophes, and hyphens
    name = re.sub(r"[.'\-]", "", name)
    # Remove suffixes (Jr, Sr, II, III, IV)
    name = re.sub(r"\b(jr|sr|ii|iii|iv)\b", "", name)
    # Collapse extra spaces
    name = re.sub(r"\s+", " ", name).strip()
    return NAME_OVERRIDES.get(name, name)

def clean_and_merge():
    # 1. Load and aggregate salaries by (SEASON, normalized_name)
    salary_lookup = {}
    with open('data/raw/nba_player_salaries_5yr.csv', mode='r', encoding='utf-8') as f:
        for row in csv.DictReader(f):
            season = row['SEASON']
            norm_name = normalize_name(row['PLAYER_NAME'])
            sal = int(float(row['SALARY']))
            pos = row['POSITION']

            key = (season, norm_name)
            if key not in salary_lookup:
                salary_lookup[key] = {'SALARY': 0, 'POSITION': pos}
            # Sum salary in case a player has multiple entries in the same season
            salary_lookup[key]['SALARY'] += sal
            if not salary_lookup[key]['POSITION'] and pos:
                salary_lookup[key]['POSITION'] = pos

    # 2. Load stats, filter low-minute noise, and join salaries
    merged_rows = []
    unmatched = []

    with open('data/raw/nba_player_stats_5yr.csv', mode='r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        stat_fields = reader.fieldnames

        for row in reader:
            gp = int(float(row['GP']))
            mpg = float(row['MIN'])

            # Filter out tiny sample sizes (< 20 games or < 12 mins/game)
            if gp < 20 or mpg < 12.0:
                continue

            season = row['SEASON']
            norm_name = normalize_name(row['PLAYER_NAME'])
            key = (season, norm_name)

            if key in salary_lookup:
                sal = salary_lookup[key]['SALARY']
                cap = SALARY_CAP.get(season, 154647000)
                row['POSITION'] = salary_lookup[key]['POSITION']
                row['SALARY'] = sal
                row['CAP_PCT'] = round((sal / cap) * 100, 3)
                merged_rows.append(row)
            else:
                unmatched.append((season, row['PLAYER_NAME'], gp, mpg))

    # 3. Write clean merged dataset to data/processed/
    output_path = 'data/processed/nba_merged_5yr.csv'
    out_fields = stat_fields + ['POSITION', 'SALARY', 'CAP_PCT']

    with open(output_path, mode='w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=out_fields)
        writer.writeheader()
        writer.writerows(merged_rows)

    print(f"Successfully merged {len(merged_rows)} player-seasons into {output_path}")
    print(f"Unmatched qualifying player-seasons: {len(unmatched)}")
    if unmatched:
        print("\nTop unmatched players (by MPG) to inspect:")
        for item in sorted(unmatched, key=lambda x: x[3], reverse=True)[:15]:
            print(f"  {item[0]} | {item[1]} ({item[2]} GP, {item[3]} MPG)")

if __name__ == "__main__":
    clean_and_merge()
