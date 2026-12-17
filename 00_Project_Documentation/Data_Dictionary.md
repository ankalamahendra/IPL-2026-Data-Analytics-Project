# Data Dictionary — Processed Analytical Datasets

All processed tables live in `01_Data/Processed/` and cover **IPL 2026 (`74` matches, `17,527` deliveries, `202` unique players, `10` teams)**.

---

## 1. `matches.csv` (`74` rows × `31` columns)
**Grain:** One row per IPL match (`match_id` is the Primary Key).

| Column | Type | Description |
|---|---|---|
| `match_id` | Integer (PK) | Unique Cricsheet match identifier (filename stem) |
| `season` | String/Int | Tournament season (`"2026"`) |
| `match_date` | Date (`YYYY-MM-DD`) | Date the match took place (`2026-03-28` to `2026-05-31`) |
| `match_number` | Nullable Int (`Int64`) | Official league match number (`1–70`; null for the 4 Playoff games) |
| `stage` | String | Tournament stage (`League`, `Qualifier 1`, `Eliminator`, `Qualifier 2`, `Final`) |
| `city` | String | Host city |
| `venue` | String | Standardized stadium name (`Stadium Name, City`) |
| `venue_raw` | String | Original unmodified venue string from Cricsheet |
| `team1` | String | First listed team |
| `team2` | String | Second listed team |
| `toss_winner` | String | Team that won the coin toss |
| `toss_decision` | String | Toss choice (`bat` or `field`) |
| `outcome_result` | String | Result status (`decided`, `tie`, `no result`) |
| `outcome_method` | String | Result calculation method (`Standard` or `D/L`) |
| `winner` | String | Winning franchise (includes `eliminator` winner on Super Over ties; null on `no result`) |
| `win_by_runs` | Nullable Int (`Int64`) | Margin of victory in runs when defending team won |
| `win_by_wickets` | Nullable Int (`Int64`) | Margin of victory in wickets when chasing team won |
| `super_over_flag` | Boolean | `True` if match went to a Super Over |
| `player_of_match` | String | Player of the Match awardee (null on `no result`) |
| `overs_limit` | Integer | Scheduled overs per innings (`20`) |
| `total_innings_played` | Integer | Total innings recorded (`1`, `2`, or `4`) |
| `batting_first_team` | String | Team that batted in Innings 1 |
| `batting_second_team` | String | Team that batted in Innings 2 (null if abandoned in Innings 1) |
| `first_innings_runs` | Nullable Int (`Int64`) | Total runs scored in regular Innings 1 |
| `first_innings_wickets` | Nullable Int (`Int64`) | Total wickets fallen in regular Innings 1 |
| `second_innings_runs` | Nullable Int (`Int64`) | Total runs scored in regular Innings 2 |
| `second_innings_wickets` | Nullable Int (`Int64`) | Total wickets fallen in regular Innings 2 |
| `match_month` | String | Month name (`March`, `April`, `May`) |
| `is_playoff` | Boolean | `True` for Qualifier 1, Eliminator, Qualifier 2, and Final |
| `win_type` | String | `Defending (Runs)`, `Chasing (Wickets)`, `Super Over (Tie)`, or `No Result` |
| `toss_winner_won_match` | Boolean | `True` if `toss_winner == winner` |

---

## 2. `deliveries.csv` (`17,527` rows × `39` columns)
**Grain:** One row per ball bowled (`delivery_id` is the Primary Key; `match_id` is Foreign Key to `matches.csv`).

| Column | Type | Description |
|---|---|---|
| `delivery_id` | String (PK) | Unique deterministic key: `<match_id>_<innings>_<over:02d>_<ball:02d>` |
| `match_id` | Integer (FK) | Reference to `matches.csv` |
| `innings_number` | Integer | Innings sequence (`1`, `2`, or `3`/`4` for Super Over) |
| `is_super_over` | Boolean | `True` for Super Over deliveries |
| `batting_team` | String | Team batting on this delivery |
| `bowling_team` | String | Team bowling on this delivery |
| `over_index` | Integer | Zero-based over number from Cricsheet (`0–19`) |
| `over_number` | Integer | Standard 1-based over number (`1–20`) |
| `ball_in_over` | Integer | Sequential delivery counter within the over (includes wides/no-balls) |
| `actual_delivery` | Float/String | Cricsheet v1.3.0 delivery tag |
| `batter`, `batter_id` | String | Striker's standardized name and Cricsheet registry ID |
| `bowler`, `bowler_id` | String | Bowler's standardized name and Cricsheet registry ID |
| `non_striker`, `non_striker_id` | String | Non-striker's standardized name and Cricsheet registry ID |
| `batter_runs` | Integer | Runs scored off the bat (`0–6`) |
| `extras_runs` | Integer | Total extras on the delivery (`wides + noballs + byes + legbyes + penalty`) |
| `total_runs` | Integer | Total team runs added (`batter_runs + extras_runs`) |
| `wides`, `noballs`, `byes`, `legbyes`, `penalty` | Integer | Individual extra-type run breakdowns |
| `is_wide`, `is_noball` | Boolean | Indicator flags for wide or no-ball deliveries |
| `is_legal_delivery` | Boolean | `True` when `wides == 0` and `noballs == 0` |
| `is_wicket` | Boolean | `True` if a dismissal occurred on this delivery |
| `player_dismissed`, `player_dismissed_id` | String | Dismissed player's standardized name and ID (null if no wicket) |
| `wicket_kind` | String | Dismissal mode (`caught`, `bowled`, `run out`, `lbw`, `stumped`, etc.) |
| `fielder` | String | Involved fielder/keeper name where applicable |
| `is_bowler_wicket` | Boolean | `True` if wicket is credited to the bowler |
| `has_replacement` | Boolean | `True` if Impact Player / substitute replacement metadata is attached |
| `match_phase` | String | `Powerplay (1-6)`, `Middle (7-15)`, `Death (16-20)`, or `Super Over` |
| `is_four`, `is_six` | Boolean | Indicator flags for boundary 4s and 6s off the bat |
| `bowler_runs_conceded` | Integer | `batter_runs + wides + noballs` |
| `is_dot_ball` | Boolean | `True` when `is_legal_delivery == True` and `total_runs == 0` |

---

## 3. `player_performance.csv` (`202` rows × `61` columns)
**Grain:** One row per unique player (`player_id` is Primary Key) aggregated across **regular innings** (`is_super_over == False`).

- **Identity:** `player_id`, `player_name`, `teams`, `matches_in_squad`
- **Overall Batting:** `batting_innings`, `runs_scored`, `balls_faced`, `fours`, `sixes`, `dismissals`, `highest_score`, `fifties`, `hundreds`, `not_outs`, `boundary_runs`, `batting_average`, `batting_strike_rate`, `boundary_pct`
- **Phase Batting (`pp_`, `mid_`, `death_`):** `<phase>_runs`, `<phase>_balls`, `<phase>_strike_rate`, `<phase>_boundary_pct`
- **Overall Bowling:** `bowling_innings`, `legal_balls_bowled`, `runs_conceded`, `wickets_taken`, `dot_balls_bowled`, `fours_conceded`, `sixes_conceded`, `wides_bowled`, `noballs_bowled`, `overs_bowled_display` (`O.B` string), `overs_decimal` (`legal_balls / 6`), `economy_rate`, `bowling_average`, `bowling_strike_rate`, `dot_ball_pct`
- **Phase Bowling (`pp_`, `mid_`, `death_`):** `<phase>_legal_balls`, `<phase>_runs_conceded`, `<phase>_wickets`, `<phase>_economy_rate`
- **Fielding & Awards:** `catches`, `run_outs`, `stumpings`, `player_of_match_awards`

---

## 4. `team_performance.csv` (`10` rows × `26` columns)
**Grain:** One row per IPL franchise (`team` is Primary Key).

- **Match Record:** `team`, `matches_played`, `decisive_matches`, `matches_won`, `matches_lost`, `no_results`, `super_over_wins`, `super_over_losses`, `win_pct`
- **Toss & Strategy:** `toss_wins`, `toss_win_pct`, `toss_bat_count`, `toss_field_count`, `toss_winner_match_wins`, `toss_win_match_win_pct`
- **Innings Split:** `batting_first_matches`, `defending_wins`, `defending_win_pct`, `chasing_matches`, `chasing_wins`, `chasing_win_pct`
- **Aggregates:** `total_runs_scored`, `total_wickets_lost`, `avg_first_innings_score`, `total_runs_conceded`, `total_wickets_taken`
