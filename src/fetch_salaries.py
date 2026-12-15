import csv
import html
import re
import time
import urllib.request

# ESPN uses the ending year of the season (e.g., 2022 = 2021-22 season)
SEASONS = {
    2022: '2021-22',
    2023: '2022-23',
    2024: '2023-24',
    2025: '2024-25',
    2026: '2025-26',
}

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
}

def clean_html(text):
    text = re.sub(r'<[^>]+>', '', text)
    return html.unescape(text).strip()

def fetch_espn_salaries():
    all_rows = []

    for year, season_label in SEASONS.items():
        print(f"Fetching {season_label} salaries...")
        page = 1
        season_count = 0

        while True:
            url = f"https://www.espn.com/nba/salaries/_/year/{year}/page/{page}"
            req = urllib.request.Request(url, headers=HEADERS)

            try:
                with urllib.request.urlopen(req, timeout=15) as resp:
                    page_html = resp.read().decode('utf-8', errors='ignore')
            except Exception as e:
                print(f"Stopped at page {page} ({e})")
                break

            rows = re.findall(r'<tr[^>]*>(.*?)</tr>', page_html, re.DOTALL)
            added_on_page = 0

            for tr in rows:
                if 'class="colhead"' in tr:
                    continue
                cols = re.findall(r'<td[^>]*>(.*?)</td>', tr, re.DOTALL)
                if len(cols) == 4:
                    rank = clean_html(cols[0])
                    name_pos = clean_html(cols[1])
                    team = clean_html(cols[2])
                    salary_raw = clean_html(cols[3])

                    # Skip repeated header rows
                    if rank == 'RK' or not salary_raw.startswith('$'):
                        continue

                    # Separate "LeBron James, SF" into name and position
                    if ',' in name_pos:
                        player_name, pos = [x.strip() for x in name_pos.rsplit(',', 1)]
                    else:
                        player_name, pos = name_pos, ''

                    salary_num = re.sub(r'[^\d]', '', salary_raw)

                    all_rows.append({
                        'SEASON': season_label,
                        'PLAYER_NAME': player_name,
                        'POSITION': pos,
                        'TEAM': team,
                        'SALARY': int(salary_num) if salary_num else 0
                    })
                    added_on_page += 1

            if added_on_page == 0:
                break

            season_count += added_on_page
            page += 1
            time.sleep(0.8)

        print(f"  -> Collected {season_count} contracts for {season_label}")

    output_path = 'data/raw/nba_player_salaries_5yr.csv'
    with open(output_path, mode='w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=['SEASON', 'PLAYER_NAME', 'POSITION', 'TEAM', 'SALARY'])
        writer.writeheader()
        writer.writerows(all_rows)

    print(f"\nSaved {len(all_rows)} total salary rows to {output_path}")

if __name__ == "__main__":
    fetch_espn_salaries()
