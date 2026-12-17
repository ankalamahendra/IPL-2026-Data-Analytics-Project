# Power BI Dashboard Design Blueprint (`IPL_Analytics.pbix`)

**Phase 8: 5-Page Executive Report Design**  
Designed for `16:9` canvas (`1280 × 720` px) following clean BI visual hierarchy, consistent typography, interactive slicers, and custom tooltips.

---

## 1. Visual Design System (Theme & Layout Standards)

### Color Palette (Cricket-Themed Professional Dark/Light Contrast)
| Role | Hex Code | Usage |
|---|---|---|
| **Primary Navy** | `#0F2942` | Report header bar, primary card titles, top-performer bars |
| **Accent Blue** | `#1E6BB8` | Secondary bars, chasing/batting metrics |
| **Gold / Trophy** | `#D99B26` | Highlighted leader/champion accents, Best XI badges |
| **Emerald Teal** | `#1B7837` | Bowling metrics, positive win-rate indicators |
| **Warm Coral** | `#D95F02` | Defending / opposition / alert contrast |
| **Canvas Background** | `#F5F7FA` | Light neutral background (`0%` visual clutter) |
| **Card Background** | `#FFFFFF` | Visual containers with subtle `1px #E2E8F0` border & `8px` rounded corners |

### Typography & Spacing Rules
- **Page Title:** `DIN` or `Segoe UI Semibold`, `18–20 pt`, left-aligned in top header bar (`height: 56px`).
- **Visual Titles:** `Segoe UI Semibold`, `11–12 pt`, descriptive (e.g., *"Top 10 Run Scorers (Regular Innings)"* instead of *"Batter Runs by Player Name"*).
- **KPI Cards:** New **Card (visual)** or classic Card with `24–28 pt` bold value + `9–10 pt` muted label (`#5A6B7C`).
- **Margins & Grid:** `16 px` outer canvas padding, `12 px` gap between cards/charts, consistent left/top slicer rail (`width: 190 px` or compact horizontal header bar).
- **Tooltips:** Create a dedicated **Tooltip Page** (`Canvas settings → Type: Tooltip`, `320 × 200 px`) showing Player Name, Team, Matches, Runs, Strike Rate, Wickets, Economy, and POTM Awards so hovering over *any* player bar or scatter dot reveals full context!

---

## 2. Optional Page 4 Helper: Team vs. Team Head-to-Head (`DimOpponent`)
Before building Page 4's Team vs. Team Matrix, create **one disconnected calculated table** (*Modeling → New table*):
```dax
DimOpponent =
SELECTCOLUMNS(DimTeam, "Opponent Team", DimTeam[Team Name])
```
And add the `H2H Wins` measure (documented in [`01_Match_and_Team_Measures.dax`](DAX_Scripts/01_Match_and_Team_Measures.dax)) into `_Measures`.

---

## 3. Page-by-Page Specification

### Page 1: `IPL Overview` (Tournament Executive Summary)
**Purpose:** High-level IPL 2026 snapshot—volume, scoring tempo, team dominance, toss & chasing impact.

- **Top Slicers (Compact Horizontal Bar):** `DimDate[Month Name]`, `FactMatches[Stage]`, `DimVenue[City]`
- **Row 1 — 6 KPI Cards:**
  1. `Total Matches` (`74`)
  2. `Total Teams` (`10`)
  3. `Total Runs (Tournament)` (`27,450`)
  4. `Total Wickets (Tournament)` (`880`)
  5. `Average 1st Innings Score` (`195.33`)
  6. `Toss Win Advantage %` (`50.7%`)
- **Row 2 (Main Visuals):**
  - **Most Successful Teams (Clustered Bar Chart):** Y-axis `DimTeam[Team Name]`, X-axis `Team Matches Won`, Tooltips `Team Win %`, `Team Matches Played`. Sort descending.
  - **Tournament Match & Run Trend (Line and Clustered Column Chart):** X-axis `DimDate[Month Name]` (or `FactMatches[Stage]`), Column Y-axis `Total Matches`, Line Y-axis `Average 1st Innings Score`.
- **Row 3 (Bottom Visuals):**
  - **Win Distribution (Donut Chart):** Legend `FactMatches[Win Type]`, Values `Decisive Matches` *(highlights `Chasing (Wickets)` `61.6%` vs `Defending (Runs)` `37.0%`)*.
  - **Toss Impact Breakdown (100% Stacked Bar Chart):** Y-axis `FactMatches[Toss Decision]`, Legend `FactMatches[Toss Winner Won Match]`, Values `Decisive Matches`.
  - **Phase Run Rate Comparison (Clustered Column Chart):** X-axis `FactDeliveries[Match Phase]` (filtered `Is Super Over = FALSE()`), Y-axis or 3-bar visual using `Powerplay Run Rate`, `Middle Overs Run Rate`, `Death Overs Run Rate`.

---

### Page 2: `Batting Analysis`
**Purpose:** Identify top run scorers, efficient anchors, explosive boundary hitters, and milestone makers with sample-size control.

- **Slicers:** `DimPlayer[Team]` *(use `DimPlayer[Team]` so player filters stay clean)*, `FactMatches[Stage]`, `DimVenue[Venue Short Name]`, **`Min Balls Faced` Slider** (default `150`)
- **Row 1 — 5 KPI Cards:** `Batter Runs`, `Balls Faced`, `Batting Average`, `Batting Strike Rate`, `Boundary %` (plus card for `Total Sixes` / `Centuries`)
- **Row 2:**
  - **Top 10 Run Scorers (Clustered Bar Chart):** Y-axis `DimPlayer[Player Name]`, X-axis `Batter Runs`, Visual-level Filter: `Top N = 10` by `Batter Runs`. Data labels ON.
  - **Batting Average vs. Strike Rate (Scatter Chart):** Values `DimPlayer[Player Name]`, X-axis `Qualified Batting Average`, Y-axis `Qualified Batting Strike Rate`, Size `Batter Runs`, Legend `DimPlayer[Team]`. Add median reference lines on X & Y axes!
- **Row 3:**
  - **Most Sixes & Fours (Clustered Bar Chart):** Y-axis `DimPlayer[Player Name]`, X-axis `Total Sixes` & `Total Fours`, Top `10` by `Total Sixes`.
  - **Detailed Batting Leaderboard (Table Visual):** Columns: `DimPlayer[Player Name]`, `DimPlayer[Team]`, `Batter Runs`, `Balls Faced`, `Batting Average`, `Batting Strike Rate`, `Total Fours`, `Total Sixes`, `Half-Centuries`, `Centuries`, `Boundary %`. Conditional formatting data bars on `Batter Runs`.
- **Row 4 / Toggle Visual:** **Monthly / Stage Batting Trend (Line Chart):** X-axis `DimDate[Month Name]` (or `FactMatches[Stage]`), Y-axis `Batter Runs` & `Batting Strike Rate`.

---

### Page 3: `Bowling Analysis`
**Purpose:** Evaluate wicket-takers, economical containment bowlers, strike bowlers, and phase specialists.

- **Slicers:** `DimPlayer[Team]`, `FactMatches[Stage]`, `FactDeliveries[Match Phase]` *(filtered `Is Super Over = FALSE()`)*, **`Min Legal Balls` Slider** (default `120`)
- **Row 1 — 5 KPI Cards:** `Bowler Wickets`, `Bowling Overs (Display)`, `Economy Rate`, `Bowling Average`, `Dot Ball %`
- **Row 2:**
  - **Top 10 Wicket-Takers (Clustered Bar Chart):** Y-axis `DimPlayer[Player Name]`, X-axis `Bowler Wickets`, Top `10` by `Bowler Wickets`. Color: Emerald Teal (`#1B7837`).
  - **Economy Rate vs. Bowling Strike Rate (Scatter Chart):** Values `DimPlayer[Player Name]`, X-axis `Qualified Economy Rate`, Y-axis `Qualified Bowling Strike Rate`, Size `Bowler Wickets`, Legend `DimPlayer[Team]`. *(Bottom-left quadrant = elite wicket-taking + economical bowlers!)*
- **Row 3:**
  - **Most Dot Balls Bowled (Clustered Bar Chart):** Y-axis `DimPlayer[Player Name]`, X-axis `Dot Balls Bowled`, Top `10` by `Dot Balls Bowled`, Tooltip `Dot Ball %`.
  - **Bowling Performance by Match Phase (Matrix / Clustered Column):** Rows `DimPlayer[Player Name]` (Top 10 by `Bowler Wickets`), Columns `FactDeliveries[Match Phase]`, Values `Economy Rate` and `Bowler Wickets`.
- **Row 4 / Card:** **Stage / Monthly Bowling Trend (Line Chart):** X-axis `DimDate[Month Name]`, Y-axis `Economy Rate` & `Bowler Wickets`.

---

### Page 4: `Team & Venue Analysis`
**Purpose:** Compare franchise win profiles, chasing vs. defending strengths, stadium scoring conditions, and head-to-head records.

- **Slicers (Dropdowns):** `DimTeam[Team Name]`, `FactMatches[Stage]`, `DimVenue[City]`
- **Row 1 — 4 KPI Cards:** `Team Matches Played`, `Team Matches Won`, `Team Win %`, `Team Avg 1st Innings Score`
- **Row 2:**
  - **Team Win % & Matches Won (Clustered Bar Chart):** Y-axis `DimTeam[Team Name]`, X-axis `Team Win %`, Tooltip `Team Matches Won`, `Team Matches Lost`.
  - **Chasing vs. Defending Win % by Team (Clustered Bar Chart):** Y-axis `DimTeam[Team Name]`, X-axis `Team Chasing Win %` and `Team Defending Win %`.
- **Row 3:**
  - **Venue Average 1st-Innings Score (Horizontal Bar Chart):** Y-axis `DimVenue[Venue Short Name]`, X-axis `Average 1st Innings Score`, Tooltip `Total Matches`, `Chasing Win % (Overall)`. *(Turn off `DimTeam` slicer interaction on this chart via Format → Edit interactions so venue benchmarks stay tournament-wide!)*
  - **Team vs. Team Head-to-Head Matrix (Matrix Visual):** Rows `DimTeam[Team Name]`, Columns `DimOpponent[Opponent Team]`, Values `H2H Wins`. Apply subtle green conditional background shading.
- **Row 4:**
  - **Team Toss Decision Analysis (100% Stacked Bar Chart):** Y-axis `DimTeam[Team Name]`, X-axis `Team Toss Field Count` & `Team Toss Bat Count`, Data labels ON.
  - **Stage-Wise Team Wins (Matrix Visual):** Rows `DimTeam[Team Name]`, Columns `FactMatches[Stage]`, Values `Team Matches Won`.

---

### Page 5: `Player Comparison & Best IPL XI`
**Purpose:** Interactive scouting comparison across roles and presentation of the data-driven **Best IPL 2026 Playing XI** (populated with verified role metadata in Phase 9).

- **Page-Level Filter:** `FactDeliveries[Is Super Over]` = `False`
- **Slicers (Dropdowns):** `DimPlayer[Player Name]` (multi-select for head-to-head comparison), `DimPlayer[Team]`, `DimPlayer[Workload Profile]` *(and `Player Role` once Phase 9 `player_roles.csv` is loaded)*
- **Row 1 — Comparison KPI Cards (Reacts to Selected Player(s)):** `Batter Runs`, `Batting Average`, `Batting Strike Rate`, `Bowler Wickets`, `Economy Rate`, `POTM Awards`
- **Row 2:**
  - **All-Rounder Impact Scatter (Scatter Chart):** Values `DimPlayer[Player Name]`, X-axis `Batter Runs (Scatter)`, Y-axis `Bowler Wickets (Scatter)`, Size `Player Workload Balls` *(prevents pure bowlers/batters with 0 in one discipline from disappearing!)*, Legend `PlayerRoles[primary_role]`.
  - **Selected Player Phase Split (Line and Clustered Column Chart):** X-axis `FactDeliveries[Match Phase]`, Column Y-axis `Batting Strike Rate`, Line Y-axis `Economy Rate` with **Secondary y-axis = ON** *(prevents `8.0` economy from looking flat next to `180` strike rate!)*.
- **Row 3:**
  - **Role-Based Candidate Leaderboard (Table Visual):** Columns: `DimPlayer[Player Name]`, `DimPlayer[Team]`, `DimPlayer[Workload Profile]`, `Batter Runs`, `Batting Average`, `Batting Strike Rate`, `Bowler Wickets`, `Economy Rate`, `Bowling Strike Rate`, `DimPlayer[Catches]`, `DimPlayer[Stumpings]`.
  - **Best Balanced IPL 2026 Playing XI Showcase (Card / Table Visual):** Displays the final 11 selected players grouped by Batting Order (`1–11`) and Role (`Openers`, `Middle Order`, `Wicketkeeper`, `All-Rounders`, `Fast Bowlers`, `Spinners`)—finalized in Phase 9 (`Best_IPL_Playing_XI_Analysis.md`).

---

## 4. Navigation & Final Polish Checklist
1. Add a clean left or top **Page Navigator** (*Insert → Buttons → Navigator → Page navigator*) styled consistently across all 5 pages.
2. Disable visual header icons that clutter cards, and enable **Focus Mode** only on dense scatter plots/matrices.
3. Verify every slicer interaction (*Format → Edit interactions*) so Page 1 KPIs and Page 2/3 Top-10 charts filter predictably without double-filtering.
4. Save the completed Power BI file as `04_PowerBI/IPL_Analytics.pbix`.
