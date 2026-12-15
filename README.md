# NBA Archetype Valuation Model

A data-driven framework that groups NBA players into six tactical archetypes using unsupervised clustering and evaluates player contracts by comparing on-court output against percentage of the salary cap (`CAP_PCT`) across five seasons (`2021-22` through `2025-26`).

## Project Structure
```text
nba_archetype_valuation/
├── data/
│   ├── raw/          # 5-year NBA.com player stats and ESPN salary datasets
│   └── processed/    # Cleaned, cap-normalized dataset & final valuation scores
├── notebooks/        # Exploratory data analysis, K-Means clustering, and visualizations
├── src/              # Modular Python scripts for data collection and cleaning
└── requirements.txt  # Python dependencies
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
