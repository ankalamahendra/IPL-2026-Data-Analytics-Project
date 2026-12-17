# Project Requirement Scoping: End-to-End IPL Data Analytics

**Document Version:** 1.0  
**Project Title:** IPL Data Analytics – End-to-End Performance Analysis and Best Playing XI Selection  
**Primary Methodology:** Codebasics End-to-End Cricket Data Analytics Workflow (Data Collection → Python/Pandas Cleaning & Feature Engineering → Pytest Validation → Power Query → Star Schema Data Modeling & DAX → 5-Page Power BI Dashboard → Data-Driven Playing XI Selection)  
**Primary Data Source:** [Cricsheet](https://cricsheet.org/) Official IPL Ball-by-Ball JSON Dataset  

---

## 1. Business Problem

An Indian Premier League (IPL) franchise management and scouting committee wants to transition from intuition-driven player evaluation to **evidence-based squad planning and match strategy**. In high-stakes T20 franchise cricket, auction decisions, batting-order optimization, bowling phase deployment, and venue-specific strategies require historical ball-by-ball proof rather than reputation or raw aggregate totals alone.

Specifically, management needs answers to:
- Which players consistently perform across seasons versus having one-off spikes or small-sample anomalies?
- How do batters and bowlers perform across distinct T20 match phases (**Powerplay: Overs 1–6**, **Middle: Overs 7–15**, **Death: Overs 16–20**)?
- How strongly do **toss decisions**, **chasing vs. defending**, and **venue scoring profiles** affect match outcomes?
- Given a balanced T20 squad template (Openers, Middle-Order, Wicketkeeper, All-Rounders, Fast Bowlers, Spin Bowlers), **which 11 players form the statistically strongest Playing XI** under configurable minimum-sample thresholds?

---

## 2. Project Objectives

1. **Raw Data Acquisition & Preservation:** Collect official Cricsheet IPL JSON match files across all available seasons, preserving original raw files untouched with complete provenance and licensing attribution.
2. **Structured Data Engineering:** Parse nested match, innings, and delivery JSON objects into normalized analytical CSV tables (`matches.csv`, `deliveries.csv`, `player_performance.csv`, `team_performance.csv`).
3. **Rigorous Data Cleaning & Standardization:** Standardize legacy/rebranded franchise names, venue names, player identifiers, dates, and handle missing/edge-case records without arbitrary deletion.
4. **Cricket-Accurate Feature Engineering & Validation:** Implement official cricket scorecard rules (e.g., excluding wides from balls faced, excluding wides/no-balls from legal bowling deliveries, separating bowler-credited wickets from run-outs/retired hurt, isolating Super Overs) and verify them via automated `pytest` suites.
5. **Interactive BI & Star Schema Modeling:** Transform tables via Power Query, design a clean Star Schema (`FactDeliveries`, `FactMatches`, `DimPlayer`, `DimTeam`, `DimVenue`, `DimDate`, `DimSeason`), author beginner-friendly documented DAX measures, and build a 5-page Power BI dashboard.
6. **Best Playing XI Recommendation:** Build a transparent, weighted, threshold-gated selection framework to pick a balanced Best IPL Playing XI and justify inclusions and exclusions quantitatively.
7. **Optional SQL Analytics Layer:** Replicate key analytical queries in MySQL using CTEs, joins, and window functions after the core Python + Power BI pipeline is verified.

---

## 3. Stakeholders

| Stakeholder | Role / Interest | Primary Questions / Needs |
|---|---|---|
| **Franchise Owners & Team Director** | Strategic squad investment & ROI | Long-term player consistency, franchise win trends, championship-caliber core XI |
| **Head Coach & Scouting Team** | Tactical match-ups & auction shortlisting | Phase-wise specialists (Powerplay, Middle, Death), role balance, replacement candidates |
| **Team Captain & Analysts** | In-game & pre-match strategy | Toss strategy (bat vs. field), venue par scores, chasing vs. defending success rates |
| **Recruiters / Portfolio Reviewers** | Technical evaluation (Data Analyst role) | Reproducible pipeline, clean Python/Pandas code, Pytest validation, Star Schema & DAX clarity |

---

## 4. Dataset Requirements

| Requirement | Specification |
|---|---|
| **Source** | Cricsheet IPL JSON archive (`https://cricsheet.org/downloads/`) |
| **Coverage** | Complete **IPL 2026** season (`74` matches, `17,527` deliveries, `2026-03-28` to `2026-05-31`), extracted via `--season 2026` filter in `download_data.py` |
| **Granularity** | Match-level metadata (`info`) + Innings-level & Delivery-level ball-by-ball records (`innings` → `overs` → `deliveries`) |
| **Immutability** | Original JSON files in `01_Data/Raw/IPL_JSON/` must remain unmodified |
| **Separation of Concerns** | Raw (`01_Data/Raw/`), Interim (`01_Data/Interim/`), Processed (`01_Data/Processed/`), and Metadata (`01_Data/Metadata/`) stored separately |
| **Player Roles Metadata** | `01_Data/Metadata/player_roles.csv` mapped from verified cricket metadata; unverified roles explicitly flagged as `Unknown` or `Inferred` |

---

## 5. Important Key Performance Indicators (KPIs)

### A. Batting KPIs
- **Total Runs (`batter_runs`):** Sum of runs scored off the bat (excluding extras like wides/byes/leg-byes).
- **Balls Faced:** Deliveries faced by batter **excluding wides** (no-balls count as balls faced for the batter).
- **Batting Average:** $\text{Total Batter Runs} / \text{Total Dismissals}$ (where dismissals = times that specific batter was out).
- **Batting Strike Rate:** $(\text{Total Batter Runs} / \text{Balls Faced}) \times 100$.
- **Boundary Percentage:** $((\text{Fours} \times 4 + \text{Sixes} \times 6) / \text{Total Batter Runs}) \times 100$.
- **Milestones:** Half-Centuries ($50 \le \text{Innings Runs} < 100$) and Centuries ($\text{Innings Runs} \ge 100$).

### B. Bowling KPIs
- **Legal Balls Bowled:** Deliveries bowled **excluding wides and no-balls**.
- **Overs Bowled:** Displayed in standard cricket `O.B` notation ($\lfloor \text{Legal Balls}/6 \rfloor + (\text{Legal Balls} \bmod 6)/10$) for display, while calculations strictly use $\text{Legal Balls} / 6$.
- **Runs Conceded:** `batter_runs` + `wides` + `noballs` (excluding `byes`, `legbyes`, and `penalty` runs).
- **Bowler-Credited Wickets:** Dismissals excluding `run out`, `retired hurt`, `retired out`, `obstructing the field`, and `timed out` (verified against actual values in data).
- **Economy Rate:** $\text{Runs Conceded} / (\text{Legal Balls} / 6)$.
- **Bowling Average:** $\text{Runs Conceded} / \text{Bowler-Credited Wickets}$.
- **Bowling Strike Rate:** $\text{Legal Balls} / \text{Bowler-Credited Wickets}$.
- **Dot Ball Percentage:** $(\text{Legal Deliveries with 0 Total/Bowler-Conceded Runs} / \text{Legal Balls}) \times 100$ (definition documented precisely in `Metric_Definitions.md`).

### C. Team, Match & Phase KPIs
- **Win Percentage:** $(\text{Matches Won} / \text{Matches with Valid Result}) \times 100$ (excluding No Result matches from denominator, or clearly documenting handling of Ties/Super Overs).
- **Toss Win Advantage:** Percentage of matches where `toss_winner == match_winner`.
- **Chasing vs. Defending Win %:** Share of decisive matches won batting second (`win_by_wickets`) vs. batting first (`win_by_runs`).
- **Average 1st Innings Score:** Mean total runs in regular 1st innings (filtered for completed/standard innings where appropriate).
- **Match Phases (Standard 20-Over Regular Innings):**
  - **Powerplay:** Overs 1–6 (0-indexed overs `0–5` in Cricsheet JSON)
  - **Middle Overs:** Overs 7–15 (0-indexed overs `6–14`)
  - **Death Overs:** Overs 16–20 (0-indexed overs `15–19`)

---

## 6. Business Questions & Analytical Mapping

| # | Business Question | Required Columns | Calculation / KPI | Suitable Visualization | Expected Business Insight |
|---|---|---|---|---|---|
| 1 | Who are the highest run scorers in IPL 2026? | `batter`, `batter_runs`, `is_super_over` | `SUM(batter_runs)` in regular innings | Horizontal Bar Chart (Top 10) | Identifies elite run accumulators across the 2026 season |
| 2 | Which batsmen have the best batting averages? | `batter`, `batter_runs`, `player_dismissed`, `balls_faced` | `SUM(batter_runs) / COUNT(dismissals)` with min balls/innings filter | Ranked Bar Chart / Scatter Plot | Separates consistent wicket-preserving batters from high-risk sloggers |
| 3 | Who has the highest strike rate among players with sufficient balls faced? | `batter`, `batter_runs`, `is_wide`, `balls_faced` | `(SUM(batter_runs) / Balls Faced) * 100` with dynamic min balls slicer | Scatter Plot (Avg vs. SR) & Bar Chart | Surfaces explosive impact batters without small-sample bias |
| 4 | Which bowlers have taken the most wickets? | `bowler`, `is_bowler_wicket`, `wicket_kind` | `SUM(is_bowler_wicket)` in regular innings | Horizontal Bar Chart (Top 10) | Highlights proven strike bowlers and long-term wicket-takers |
| 5 | Which bowlers have the best economy rates? | `bowler`, `runs_conceded`, `is_legal_delivery` | `SUM(runs_conceded) / (SUM(is_legal_delivery)/6)` with min balls slicer | Bar Chart / Avg vs. Economy Scatter | Identifies defensive run-restrictors critical in T20 containment |
| 6 | Which teams won the most matches in IPL 2026? | `winner`, `match_id`, `result` | `COUNT(match_id)` grouped by `winner` | Ranked Bar Chart | Shows top-performing franchises across the 2026 tournament |
| 7 | Which teams have the best win percentages? | `team1`, `team2`, `winner`, `result` | `(Matches Won / Decisive Matches Played) * 100` | Clustered Bar / KPI Matrix | Normalizes success for newer or shorter-lived franchises |
| 8 | Does winning the toss influence the match result? | `toss_winner`, `toss_decision`, `winner` | `% where toss_winner == winner` overall & by decision | Donut Chart + Stacked Column Chart | Quantifies whether toss advantage is statistically real or marginal |
| 9 | Is chasing or defending more successful? | `win_by_runs`, `win_by_wickets`, `innings` | `% wins batting 1st vs. batting 2nd` | 100% Stacked Bar / Donut Chart | Guides captaincy decision at the toss (bat vs. field first) |
| 10 | Which venues have the highest average first-innings scores? | `venue`, `innings_number`, `total_runs`, `is_super_over` | `AVG(1st Innings Score)` by standardized `venue` | Horizontal Bar Chart + Map/Table | Classifies batting paradises vs. bowler-friendly surfaces |
| 11 | Which players performed most consistently across IPL 2026? | `match_id`, `date`, `batter`/`bowler`, `runs`, `wickets`, `player_of_match` | % of innings with impactful runs/wickets, score variance, MOTM awards | Match-by-match Trend / Consistency Table | Distinguishes dependable performers from single-knock spikes |
| 12 | How did teams perform across tournament stages / months in IPL 2026? | `match_date`, `stage`, `team`, `winner`, `match_id` | Stage/month-wise team `Win %` and `Total Wins` | Line Chart / Stage Matrix | Reveals early momentum, late-season surges, and playoff performance |
| 13 | Which batsmen perform best during Powerplay, Middle, and Death overs? | `batter`, `over`, `batter_runs`, `is_wide`, `player_dismissed` | Phase-filtered `Runs`, `Strike Rate`, `Boundary %` | Grouped Bar / Phase Matrix Table | Matches batters to optimal entry points (Openers vs. Anchors vs. Finishers) |
| 14 | Which bowlers perform best in different match phases? | `bowler`, `over`, `runs_conceded`, `is_bowler_wicket`, `is_legal_delivery` | Phase-filtered `Economy`, `Bowling SR`, `Dot Ball %`, `Wickets` | Grouped Bar / Phase Matrix Table | Identifies Powerplay swing bowlers, middle-over spinners, and death yorker specialists |
| 15 | Who should be selected for the best balanced IPL Playing XI? | `player_performance.csv`, `player_roles.csv` | Weighted composite score + role quotas + min sample thresholds | Role Cards + Comparison Matrix + XI Formation Visual | Delivers an objective, defensible, balanced 11-player squad |

---

## 7. Dashboard Requirements (Power BI – 5 Pages)

| Page | Title | Core Visuals & Interactivity |
|---|---|---|
| **Page 1** | **IPL Overview Dashboard** | KPI cards (Matches, Seasons, Teams, Runs, Wickets, Avg 1st Innings Score), Top Teams bar chart, Season-wise trend, Win distribution, Toss impact |
| **Page 2** | **Batting Analysis** | Top 10 Run Scorers, Best Averages, Best Strike Rates, Most Sixes/Fours, 50s/100s, Season trend, Player comparison, **Min Balls Faced What-If Parameter** |
| **Page 3** | **Bowling Analysis** | Top Wicket-Takers, Best Bowling Avg, Best Economy, Best Bowling SR, Most Dot Balls, Phase performance breakdown, Season trend, **Min Legal Balls What-If Parameter** |
| **Page 4** | **Team & Venue Analysis** | Team Wins & Win %, Season-wise team performance, Toss decision breakdown, Chasing vs. Defending, Venue Avg 1st Innings Scores, Team vs. Team matrix |
| **Page 5** | **Player Comparison & Best IPL XI** | Player slicers, Batting & Bowling radar/bar comparisons, All-rounder evaluation, Role-based rankings, Final Balanced Playing XI showcase |

---

## 8. Expected Deliverables

1. **Documentation (`00_Project_Documentation/`):** Overview, Requirement Scoping, Data Source & Attribution, Data Dictionary, Metric Definitions, Data Quality Report, Project Workflow.
2. **Data Layer (`01_Data/`):** Untouched Raw JSONs, clean `matches.csv`, `deliveries.csv`, `player_performance.csv`, `team_performance.csv`, and verified `player_roles.csv`.
3. **Python Pipeline (`02_Python_Analysis/`):** `IPL_Data_Preprocessing.ipynb`, `IPL_Exploratory_Data_Analysis.ipynb`, and modular scripts (`download_data.py`, `process_json.py`, `clean_data.py`, `feature_engineering.py`, `validate_data.py`).
4. **Automated Tests (`06_Tests/`):** `test_data_validation.py` executed via `pytest`.
5. **Power BI Layer (`04_PowerBI/`):** Power Query M script, Data Model documentation, DAX Measures documentation, Dashboard Design guide, and `.pbix` report.
6. **Analytical Insights (`05_Insights_and_Results/`):** Executive Summary, Batting Insights, Bowling Insights, Team & Venue Insights, and `Best_IPL_Playing_XI_Analysis.md`.
7. **Optional SQL Module (`03_SQL_Analysis/`):** `IPL_Analysis_Queries.sql` for MySQL.
8. **Portfolio Assets (`07_Resume_and_GitHub/`):** `Resume_Project_Description.md` and `GitHub_Repository_Guide.md`.

---

## 9. Data Limitations

- **Historical Name & Franchise Changes:** Teams have rebranded or merged/dissolved across seasons (e.g., Delhi Daredevils → Delhi Capitals, Kings XI Punjab → Punjab Kings, Rising Pune Supergiant/Supergiants, Royal Challengers Bangalore → Bengaluru). Aggregation requires explicit standardization mapping while preserving original team names for historical traceability.
- **Venue Name Variations:** Stadium names change over time (e.g., Feroz Shah Kotla → Arun Jaitley Stadium, M Chinnaswamy Stadium variations with city names).
- **Incomplete Role Metadata in Ball-by-Ball Feeds:** Cricsheet JSON provides ball-by-ball actions and `wicket.kind` (like stumping/caught) but does not explicitly label a player's squad role (e.g., "Fast Bowler" vs. "Spin Bowler" or "Primary Wicketkeeper"). Role mapping requires verified external reference or explicit `Inferred`/`Unknown` flagging.
- **Shortened Matches (DLS / Rain):** Rain-affected matches have fewer than 20 overs per innings, making fixed phase boundaries (Overs 16–20) absent or shifted in those innings.
- **Super Overs:** Tied matches with Super Overs add extra deliveries (`super_over: true`); including them in regular career averages/economy would distort standard statistics.
- **Player Name Collisions / Abbreviations:** Cricsheet uses short names (e.g., `V Kohli`), plus a unique `registry.people` ID in newer schemas; disambiguation must rely on registry IDs where available.

---

## 10. Assumptions

1. **Regular Innings Scope:** Career and season batting/bowling averages, strike rates, and economy rates are calculated on **regular innings only**; Super Overs are stored and flagged separately.
2. **Standard 20-Over Phase Boundaries:** Powerplay = Overs 1–6, Middle = Overs 7–15, Death = Overs 16–20. Rain-shortened innings are flagged so analysts can filter or note exceptions.
3. **Minimum Sample Size Thresholds:** Rankings for averages, strike rates, and economy rates require configurable minimum thresholds (e.g., minimum balls faced / legal balls bowled) to prevent 1-ball wonders from skewing leaderboards.
4. **No Result Matches:** Matches ending in `no result` are counted in `Matches Played` where appropriate, but excluded from decisive `Win %` denominators (documented transparently in `Metric_Definitions.md`).
5. **Reproducibility:** All transformations from raw JSON to processed CSVs are deterministic and driven by Python scripts verified by `pytest`.
