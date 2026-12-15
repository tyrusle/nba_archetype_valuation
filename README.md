# NBA Archetype Valuation Model

A data-driven framework that groups NBA players into six tactical archetypes using unsupervised clustering and evaluates player contracts by comparing on-court output against percentage of the salary cap (`CAP_PCT`) across five seasons (`2021-22` through `2025-26`).

**[👉 Launch the Live Interactive Player Search & Valuation Dashboard]([https://github.io](https://tyrusle.github.io/nba_archetype_valuation/dashboard.html))**

[![Interactive NBA Archetype & Salary Valuation Dashboard](archetype_chart.png)]([https://github.io](https://tyrusle.github.io/nba_archetype_valuation/dashboard.html))
*(Click the chart or link above to launch the live interactive dashboard—search for any 2025–26 player, filter archetypes, and inspect contract surplus values.)*

## Key Findings (2025–26 Season)
* **Rookie-Scale Stars Drive Peak Surplus:** High-usage creators and two-way wings on rookie-scale contracts generate the highest positive surplus value (`SURPLUS_CAP_PCT`), delivering All-Star production at under 10% of the salary cap.
  * **Top Bargain Contracts:** *[Player 1 (+X.X%)]*, *[Player 2 (+X.X%)]*, *[Player 3 (+X.X%)]*
* **Veteran Max Deals Carry the Steepest Overpay Risk:** Aging max-contract players with declining minutes or efficiency show the largest negative surplus gaps relative to archetype peers.
  * **Least Cap-Efficient Contracts:** *[Player 1 (-X.X%)]*, *[Player 2 (-X.X%)]*, *[Player 3 (-X.X%)]*
* **Positionless Clustering Separates True Playmakers:** K-Means cleanly distinguished *Playmaking Hub Bigs* (e.g., Nikola Jokić, Alperen Sengun) from traditional *Rim-Running Bigs* (e.g., Rudy Gobert, Ivica Zubac) based on `AST%`, `USG%`, and `3PA/36` rather than height or listed position.

## Project Structure
```text
nba_archetype_valuation/
├── data/
│   ├── raw/             # 5-year NBA.com player stats and ESPN salary datasets
│   └── processed/       # Cleaned, cap-normalized dataset & final valuation scores
├── notebooks/           # Exploratory data analysis, K-Means clustering, and visualizations
├── src/                 # Modular Python scripts for data collection and cleaning
├── dashboard.html       # Interactive Plotly player-search & valuation dashboard
├── archetype_chart.png  # Static preview of the 2025-26 PCA & salary valuation plots
└── requirements.txt     # Python dependencies
```

## Methodology
1. **Data Collection & Cap Normalization (`src/`):** Collected base and advanced per-game metrics via `nba_api` alongside historical salary data across 5 NBA seasons (1,823 qualifying player-seasons with $\ge 20$ GP and $\ge 12$ MPG). Converted raw salaries into **Salary Cap % (`CAP_PCT`)** to account for multi-year cap inflation.
2. **Archetype Clustering (`K-Means`):** Standardized playstyle rate metrics (`USG%`, `TS%`, `AST%`, `OREB%`, `DREB%`, `STL/36`, `BLK/36`, `3PA/36`) to segment players into 6 distinct roles:
   * **Primary Offensive Engines** (e.g., Luka Dončić, Tyrese Maxey, Kevin Durant)
   * **Playmaking Hub Bigs** (e.g., Nikola Jokić, Alperen Sengun, Scottie Barnes)
   * **Floor-Spacing Scorers** (e.g., Lauri Markkanen, Desmond Bane, Trey Murphy III)
   * **Disruptive Two-Way Wings** (e.g., Amen Thompson, Dyson Daniels, OG Anunoby)
   * **3-and-D Role Wings** (e.g., Mikal Bridges, Jaden McDaniels, Keegan Murray)
   * **Rim-Running Bigs** (e.g., Rudy Gobert, Ivica Zubac, Jalen Duren)
3. **Contract Surplus Valuation (`Ridge Regression`):** Modeled expected `CAP_PCT` within each archetype using minutes, games played, box-score production, `TS%`, `NET_RATING`, and `PIE` to identify positive-surplus bargains and negative-surplus overpays.
