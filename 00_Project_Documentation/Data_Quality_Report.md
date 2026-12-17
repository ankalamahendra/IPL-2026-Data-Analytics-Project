# Data Quality Report — IPL 2026 Dataset

**Validation Summary:** `11/11` automated integrity checks passed.

---

## 1. Pipeline Record Counts & Cleaning Audit

| Table | Initial Rows | Duplicates Removed | Final Rows | Key Cleaning Actions |
|---|---:|---:|---:|---|
| `matches.csv` | 74 | 0 | 74 | Standardized `40` venue rows to canonical `Stadium, City`; formatted `match_date`; added `win_type`, `is_playoff`, `Int64` nullable integers |
| `deliveries.csv` | 17,527 | 0 | 17,527 | Standardized `155` player-name cells (`d7423da1`: `S Arora` → `Salil Arora`); added `delivery_id`, `match_phase`, `bowler_runs_conceded`, `is_dot_ball` |
| `players_registry_clean.csv` | 1,772 | N/A (aggregated) | 202 | Deduplicated to `202` unique `player_id`s and `202` unique canonical names |

---

## 2. Structural Nulls & Special Match Conditions (Documented, Not Deleted)

### `matches.csv` Nulls
- `match_number` (`4` nulls): Playoff fixtures (`Qualifier 1`, `Eliminator`, `Qualifier 2`, `Final`) use `stage` instead of a league `match_number`.
- `winner` (`1` null) & `player_of_match` (`1` null): Match `1527685` (`KKR` vs `PBKS`) ended in `no result` after 4 overs of Innings 1.
- `batting_second_team` / `second_innings_runs` / `second_innings_wickets` (`1` null): Same abandoned match `1527685`.
- `win_by_runs` (`47` nulls) & `win_by_wickets` (`29` nulls): Mutually exclusive margin columns plus `1` Super Over tie (`1529281`) and `1` No Result (`1527685`).

### `deliveries.csv` Nulls & Edge Cases
- `player_dismissed` / `wicket_kind` (`16,645` nulls): Non-wicket deliveries (`17,527 - 882` wickets).
- `fielder` (`16,819` nulls): Non-wicket balls plus unassisted dismissals (`bowled`, `lbw`, `caught and bowled`, `hit wicket`, `retired hurt`, `retired out`, `obstructing the field`).
- **Super Over deliveries:** `4` deliveries in match `1529281` (`is_super_over == True`), excluded from regular batting/bowling averages and economy rates.
- **D/L Method:** `1` match (`1529293`, reduced to 19 overs each).
- **Valid Extreme Deliveries Verified:** `1` delivery with `7` total runs (`6` batter runs + `1` no-ball) and `22` deliveries with `5` extras (`5` wides) — retained as valid cricket events.
- **Raw Data Scope:** `74` matches, `17,527` deliveries (`2026-03-28` to `2026-05-31`).

---

## 3. Automated Validation Results

| Check | Status | Verified Details |
|---|---|---|
| Unique match_id in matches.csv | **PASS** | 74 matches, 0 duplicates |
| Unique delivery_id & ball key | **PASS** | 17,527 deliveries, 0 ID dupes, 0 key dupes |
| Delivery match_id referential integrity | **PASS** | Orphan match_ids: 0 |
| Zero nulls in critical fields | **PASS** | matches critical nulls=0, deliveries critical nulls=0 |
| Valid 2026 season and date range | **PASS** | season={'2026'}, range=2026-03-28 to 2026-05-31 |
| Valid 10 IPL 2026 team names | **PASS** | 10 teams verified |
| Run arithmetic & non-negativity | **PASS** | arithmetic mismatches=0, negatives=0 |
| Delivery-to-match innings score reconciliation | **PASS** | inn1 mismatches=0, inn2 mismatches=0 |
| Legal-ball and bowler-wicket flag accuracy | **PASS** | legal mismatches=0, bowler_wicket mismatches=0 |
| Player table totals match regular deliveries | **PASS** | runs_diff=0, wkts_diff=0, conceded_diff=0 |
| Team table wins & runs match matches/deliveries | **PASS** | team_wins=73 vs decisive_matches=73, runs_diff=0 |
