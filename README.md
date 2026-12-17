# IPL 2026 Data Analytics – End-to-End Performance Analysis & Best Playing XI Selection

An end-to-end cricket data analytics project built with **Python, Pandas, NumPy, Pytest, Power Query (M), DAX, Power BI, and MySQL**, following the Codebasics T20 Cricket Data Analytics methodology and applied to the complete **IPL 2026 season (`74` matches, `17,527` ball-by-ball deliveries, `202` players, `10` franchises)**.

---

## Business Objective
Acting as a Data Analyst for an IPL franchise, transform raw nested ball-by-ball match JSONs into validated analytical datasets, an interactive **5-page Power BI Star Schema dashboard**, and a statistically balanced **Best IPL 2026 Playing XI**.

---

## Verified IPL 2026 Key Findings
- **Champions:** **Royal Challengers Bengaluru** (`11W–5L`, `68.75%` win rate) defeated **Gujarat Titans** by `5` wickets in the Final (`2026-05-31`, POTM: **V Kohli**).
- **Tournament Scoring:** `27,450` regular-innings runs, `880` wickets, `2,333` fours, `1,426` sixes; Average 1st-innings score = **`195.33`** (Median **`201.0`**).
- **Toss vs. Chasing:** Captains elected to **field first in `82.43%`** of matches; chasing sides won **`61.6%`** (`45/73` decisive matches) vs. `37.0%` defending (`27/73`), while toss winners won `50.68%` overall.
- **Orange Cap / Top Scorer:** **V Suryavanshi** (RR) — `776` runs (`327` balls, Avg `48.50`, SR `237.31`, `72` sixes, `75.0%` 30+ knock rate).
- **Purple Cap / Top Wicket-Taker:** **K Rabada** (GT) — `29` wickets (`64.4` ov, SR `13.38`), closely followed by **B Kumar** (RCB, `28` wkts at `7.95` Econ).
- **Economy Leader:** **SP Narine** (KKR) — `6.65` overall economy (`51.0` ov, `15` wkts) and `5.44` Death-overs economy.

---

## Recommended Best Balanced IPL 2026 Playing XI

| # | Player | Franchise | Squad Role | Score | Key Supporting Stats |
|---:|---|---|---|---:|---|
| 1 | **V Suryavanshi** | RR | Opener | 93.64 | 776 runs, Avg 48.50, SR 237.31 |
| 2 | **V Kohli** | RCB | Opener | 66.53 | 675 runs, Avg 56.25, SR 165.85 |
| 3 | **Ishan Kishan** | SRH | Wicketkeeper / #3 | 69.63 | 602 runs, Avg 40.13, SR 182.42, 8c / 1st |
| 4 | **RM Patidar** | RCB | Middle-Order Batter | 77.29 | 501 runs, Avg 41.75, SR 192.69 |
| 5 | **H Klaasen** | SRH | Middle-Order Batter | 71.81 | 624 runs, Avg 48.00, SR 160.00, 73.3% 30+ |
| 6 | **RA Jadeja** | RR | All-Rounder (Spin) | 66.16 | 266 runs (Avg 66.50) + 10 wkts (8.39 Econ) |
| 7 | **KH Pandya** | RCB | All-Rounder (Spin) | 63.31 | 226 runs (Avg 37.67) + 14 wkts (8.42 Econ) |
| 8 | **SP Narine** | KKR | Spin Bowler | 65.29 | 15 wkts, 6.65 Econ, 42.8% dots |
| 9 | **B Kumar** | RCB | Fast Bowler | 86.43 | 28 wkts, 7.95 Econ, Avg 17.89 |
| 10 | **K Rabada** | GT | Fast Bowler | 76.63 | 29 wkts, 9.68 Econ, SR 13.38 |
| 11 | **JO Holder** | GT | Fast Bowler | 75.31 | 17 wkts, 7.57 Econ, Avg 17.06 + 65 runs |

---

## Power BI Dashboard Preview (5 Interactive Pages)

### 1. IPL 2026 Overview
![IPL Overview](04_PowerBI/screenshots/IPL%20Overview.png)

### 2. Batting Analysis
![Batting Analysis](04_PowerBI/screenshots/Batting%20Analysis.png)

### 3. Bowling Analysis
![Bowling Analysis](04_PowerBI/screenshots/Bowling%20Analysis.png)

### 4. Team & Venue Analysis
![Team & Venue Analysis](04_PowerBI/screenshots/Team%20%26%20Venue%20Analysis.png)

### 5. Player Comparison & Best IPL 2026 Playing XI
![Player Comparison & Best Playing XI](04_PowerBI/screenshots/Player%20Comparison%20%26%20Best%20Playing%20%20Xl.png)

---

## Tech Stack & Architecture
- **Python 3.12 (`pandas`, `numpy`, `requests`):** Automated Cricsheet acquisition, JSON flattening, venue/player-ID standardization, cricket-accurate feature engineering.
- **Jupyter Notebook (`matplotlib`, `seaborn`):** Reproducible preprocessing (`IPL_Data_Preprocessing.ipynb`) & visual EDA (`IPL_Exploratory_Data_Analysis.ipynb`).
- **Pytest:** Automated schema, reconciliation, Super Over isolation, and cricket-scorecard unit tests (`11/11` QA checks + `7/7` pytest tests passing).
- **Power Query (M), DAX & Power BI Desktop:** Parameterized Star Schema (`FactMatches`, `FactDeliveries`, `DimPlayer`, `DimTeam`, `DimVenue`, `DimDate`, `DimSeason`, `DimOpponent`, `PlayerRoles`, `BestPlayingXI`), `50+` DAX measures, and a 5-page interactive report (`04_PowerBI/IPL_Analytics.pbix`).
- **MySQL (`03_SQL_Analysis/IPL_Analysis_Queries.sql`):** Optional SQL analytical layer (`CTEs`, `JOINs`, subqueries, `RANK`/`DENSE_RANK`/`ROW_NUMBER` window functions).

---

## Project Structure

```text
IPL_Data_Analytics_Project/
├── README.md
├── PROJECT_PROGRESS.md
├── requirements.txt
├── .gitignore
├── 00_Project_Documentation/   # Scoping, attribution, data dictionary, metrics, QA report
├── 01_Data/                    # Raw (untouched JSON), Interim, Processed CSVs, Metadata
├── 02_Python_Analysis/         # Notebooks + modular ETL, validation & Best XI scripts
├── 03_SQL_Analysis/            # Optional MySQL schema + 10 analytical queries
├── 04_PowerBI/                 # Power Query M, DAX_Scripts/, Star Schema, Design, .pbix
├── 05_Insights_and_Results/    # Executive summary, Batting/Bowling/Team/Best XI reports + charts
├── 06_Tests/                   # Pytest data validation suite
└── 07_Resume_and_GitHub/       # ATS resume bullets & GitHub publishing guide
```

---

## How to Reproduce the Pipeline

```powershell
# 1. Install dependencies
pip install -r requirements.txt

# 2. Download & extract IPL 2026 Cricsheet JSONs (untouched in 01_Data/Raw/IPL_JSON/)
python "02_Python_Analysis\scripts\download_data.py" --season 2026

# 3. Inspect raw files, flatten JSONs, and clean data
python "02_Python_Analysis\scripts\inspect_raw_data.py"
python "02_Python_Analysis\scripts\process_json.py"
python "02_Python_Analysis\scripts\clean_data.py"

# 4. Engineer metrics, validate integrity, and run Pytest
python "02_Python_Analysis\scripts\feature_engineering.py"
python "02_Python_Analysis\scripts\validate_data.py"
python -m pytest -v "06_Tests\test_data_validation.py"

# 5. Select Best Balanced IPL 2026 Playing XI (thresholds are configurable)
python "02_Python_Analysis\scripts\select_best_xi.py" --min-bat-balls 150 --min-bowl-balls 180
```

---

## Data Attribution
Contains information from **[Cricsheet](https://cricsheet.org/)** (`https://cricsheet.org/downloads/ipl_json.zip`), made available under the **[Open Data Commons Attribution License (ODC-By)](https://opendatacommons.org/licenses/by/1-0/)**.  
Full retrieval metadata, SHA-256 checksum, and raw data inventory are recorded in [00_Project_Documentation/Data_Source_and_Attribution.md](00_Project_Documentation/Data_Source_and_Attribution.md).
