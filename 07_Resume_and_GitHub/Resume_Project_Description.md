# ATS-Friendly Resume Project Description & Interview Guide

**Target Roles:** Data Analyst, Business Intelligence (BI) Analyst, Power BI Developer, Junior Analytics Engineer  
**Project Title:** IPL Data Analytics – End-to-End Performance Analysis & Best Playing XI Selection

---

## 1. Ready-to-Use Resume Block (Copy-Paste Format)

### **IPL Data Analytics – End-to-End Performance Analysis & Best Playing XI Selection**
*Python (Pandas, NumPy, Matplotlib, Seaborn, Pytest) | Power Query (M) | Power BI (Star Schema, DAX) | MySQL | Git*

- Built an automated end-to-end ETL pipeline processing **74 official Cricsheet IPL 2026 JSON match files (17,527 ball-by-ball deliveries, 202 players, 10 franchises)** into normalized relational datasets while resolving player registry ID collisions (`155` records standardized) and preserving raw data provenance via SHA-256 metadata.
- Engineered **61 player-level and 26 team-level cricket KPIs** across Powerplay (1–6), Middle (7–15), and Death (16–20) phases—strictly enforcing legal-ball, extras-attribution, non-bowler dismissal, and Super Over isolation rules—and verified **11/11 integrity checks** plus **7/7 automated Pytest unit/regression tests**.
- Designed a **15-relationship Star Schema** (`FactMatches`, `FactDeliveries`, 5 Dimensions, disconnected `DimOpponent`) using **Power Query M** and **50+ DAX measures** (`USERELATIONSHIP`, `SUMMARIZE`, `RANKX`, What-If threshold parameters) powering an interactive **5-page Power BI dashboard** (`IPL_Analytics.pbix`).
- Developed a configurable, multi-metric composite scoring model (`select_best_xi.py`) with role quotas and verified player metadata (`player_roles.csv`) to select a balanced **Best IPL 2026 Playing XI**, plus a **10-query MySQL analytical suite** using CTEs, subqueries, and window functions.

---

## 2. Shorter 3-Bullet Version (For Compact 1-Page Resumes)
- **End-to-End ETL & Data Quality:** Parsed **74 Cricsheet IPL 2026 JSON files (17,527 deliveries)** using Python/Pandas, standardized 13 venues and player-ID collisions, engineered phase-wise batting/bowling KPIs, and validated **100% score reconciliation via 7/7 Pytest tests**.
- **Power BI Star Schema & DAX:** Built an ambiguity-free **Star Schema** (`FactMatches`, `FactDeliveries`, `DimPlayer`, `DimTeam`, `DimVenue`, `DimDate`, `DimSeason`) with **50+ DAX measures**, `USERELATIONSHIP` role-playing links, and dynamic What-If sample-size filters across a **5-page Power BI report**.
- **Actionable Insights & Best XI Model:** Uncovered IPL 2026 chasing dominance (**61.6% chasing wins** vs. 50.7% toss-win rate) and built a weighted multi-metric selection algorithm to recommend a balanced **Best Playing XI** backed by an optional **MySQL** query layer.

---

## 3. High-Value ATS Keywords Included
`End-to-End Data Analytics` • `ETL Pipeline` • `Python` • `Pandas` • `NumPy` • `JSON Parsing` • `Data Cleaning` • `Data Validation` • `Pytest` • `Exploratory Data Analysis (EDA)` • `Power Query (M)` • `Star Schema` • `Data Modeling` • `DAX` • `USERELATIONSHIP` • `Power BI` • `KPI Dashboards` • `MySQL` • `CTEs` • `Window Functions`

---

## 4. 60-Second "Walk Me Through This Project" Interview Pitch
> *"I built an end-to-end cricket analytics project modeled on the Codebasics workflow using official Cricsheet ball-by-ball JSON data for the 2026 IPL season—74 matches and 17,527 deliveries. First, I scoped 15 business questions and wrote modular Python scripts to flatten the nested JSONs, standardize venues, and resolve a real player-ID collision where one player appeared under two spellings. Next, I engineered 61 batting, bowling, and match-phase metrics following official cricket scoring laws—like isolating Super Overs and excluding wides from balls faced while keeping no-balls—and wrote a Pytest suite so every score reconciles to zero error. Then I shaped the tables in Power Query, built an ambiguity-free Star Schema in Power BI using inactive `USERELATIONSHIP` links for batters, bowlers, and dismissed players, and created a 5-page dashboard with dynamic sample-size sliders. Finally, I combined verified player roles with normalized multi-metric scoring to select a balanced Best IPL 2026 Playing XI and replicated the top KPIs in MySQL."*
