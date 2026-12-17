# Cricket Metric Definitions & Calculation Rules

All derived metrics in `player_performance.csv`, `team_performance.csv`, Power BI DAX measures, and SQL queries follow these standardized cricket scorecard formulas.

---

## 1. Scope & Isolation Rules
1. **Regular Innings Only (`is_super_over == False`):** Career/season batting, bowling, phase, and team run/wicket totals exclude Super Over deliveries so 1-over tie-breakers do not distort season averages or economy rates. Super Over outcomes are tracked separately at the match/team level (`super_over_flag`, `super_over_wins`, `super_over_losses`).
2. **Shortened-Match Exceptions:**
   - **No Result Match (`match_id = 1527685`):** Abandoned after 4 overs in Innings 1 (`KKR` vs `PBKS`). Excluded from `decisive_matches` and `avg_first_innings_score` denominators; deliveries played are still preserved in `deliveries.csv` and player ball-by-ball totals per official cricket practice.
   - **D/L Method Match (`match_id = 1529293`):** Reduced to 19 overs per side (`LSG` vs `RCB`). Flagged via `outcome_method = 'D/L'`.
   - **All-Out Innings Under 20 Overs:** Matches where Innings 1 ended before 20 overs due to losing 10 wickets (not rain) are included in `avg_first_innings_score`.

---

## 2. Ball-by-Ball Delivery Rules
| Concept | Formula / Rule | Why It Matters |
|---|---|---|
| **Batter Balls Faced** | `NOT is_wide` (`wides == 0`) | Wides do not count against a batter's balls faced; **no-balls DO count** as balls faced. |
| **Legal Bowling Delivery** | `(wides == 0) AND (noballs == 0)` | Both wides and no-balls must be re-bowled and do not count toward an over's 6 legal balls. |
| **Bowler Runs Conceded** | `batter_runs + wides + noballs` | Byes, leg-byes, and penalty runs are team extras, **not** charged to the bowler. |
| **Bowler-Credited Wicket** | `is_wicket == True` AND `wicket_kind NOT IN ('run out', 'retired hurt', 'retired out', 'obstructing the field', 'timed out')` | Only `caught`, `bowled`, `lbw`, `caught and bowled`, `stumped`, and `hit wicket` credit the bowler. |
| **Batter Dismissal** | `player_dismissed` present AND `wicket_kind != 'retired hurt'` | `retired hurt` batters are treated as Not Out for Batting Average; `retired out` counts as a dismissal. |
| **Dot Ball** | `is_legal_delivery == True` AND `total_runs == 0` | Legal delivery where zero total runs are scored. |
| **Match Phase** | `Over 1–6`: Powerplay<br>`Over 7–15`: Middle<br>`Over 16–20`: Death | Applied to regular innings (`is_super_over == False`). |

---

## 3. Batting Metrics
- **Batting Innings:** Distinct `(match_id, innings_number)` where the player appeared as `batter`, `non_striker`, or `player_dismissed` in regular innings.
- **Not Outs:** `batting_innings - dismissals`
- **Total Runs:** `SUM(batter_runs)`
- **Highest Score (`HS`):** `MAX(innings_runs)`
- **Batting Average:**
  $$\text{Batting Average} = \frac{\text{Total Batter Runs}}{\text{Dismissals}}$$
  *(Undefined / `NaN` when `dismissals == 0`)*
- **Batting Strike Rate (`SR`):**
  $$\text{Batting Strike Rate} = \frac{\text{Total Batter Runs}}{\text{Balls Faced}} \times 100$$
- **Boundary Percentage:**
  $$\text{Boundary \%} = \frac{(\text{Fours} \times 4) + (\text{Sixes} \times 6)}{\text{Total Batter Runs}} \times 100$$
- **Milestones:** Half-Centuries (`50 <= innings_runs < 100`), Centuries (`innings_runs >= 100`).

---

## 4. Bowling Metrics
- **Overs Bowled (Display `O.B`):** `f"{legal_balls // 6}.{legal_balls % 6}"` (e.g., `38` legal balls = `6.2` overs, meaning 6 overs and 2 balls).
- **Overs Decimal (For Math):** $\text{Overs}_{\text{calc}} = \frac{\text{Legal Balls Bowled}}{6}$
- **Economy Rate:**
  $$\text{Economy Rate} = \frac{\text{Runs Conceded}}{\text{Legal Balls Bowled} / 6}$$
- **Bowling Average:**
  $$\text{Bowling Average} = \frac{\text{Runs Conceded}}{\text{Bowler-Credited Wickets}}$$
- **Bowling Strike Rate:**
  $$\text{Bowling Strike Rate} = \frac{\text{Legal Balls Bowled}}{\text{Bowler-Credited Wickets}}$$
- **Dot Ball Percentage:**
  $$\text{Dot Ball \%} = \frac{\text{Dot Balls Bowled}}{\text{Legal Balls Bowled}} \times 100$$

---

## 5. Team & Match Metrics
- **Decisive Matches:** `matches_played - no_results`
- **Win Percentage:** `(matches_won / decisive_matches) * 100`
- **Toss Win Advantage %:** `(toss_winner_match_wins / toss_wins) * 100`
- **Defending Win %:** `(wins when batting_first_team == team) / (decisive matches batting first) * 100`
- **Chasing Win %:** `(wins when batting_second_team == team) / (decisive matches batting second) * 100`
- **Average 1st Innings Score:** Mean `first_innings_runs` across decisive matches (`outcome_result != 'no result'`).
