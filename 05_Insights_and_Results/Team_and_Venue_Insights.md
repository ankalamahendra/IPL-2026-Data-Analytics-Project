# Team & Venue Insights — IPL 2026

**Source:** [`02_Python_Analysis/IPL_Exploratory_Data_Analysis.ipynb`](../02_Python_Analysis/IPL_Exploratory_Data_Analysis.ipynb)  
**Scope:** All `74` IPL 2026 matches (`73` decisive matches + `1` No Result).

![Tournament Scores and Toss](charts/01_tournament_scores_and_toss.png)
![Team and Venue Analysis](charts/04_team_and_venue_analysis.png)

---

## 1. Franchise Standings & Win Patterns
| Team | Matches | Won | Lost | NR | Win % | Defending Win % | Chasing Win % | Avg 1st Inn Score |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Royal Challengers Bengaluru** | 16 | **11** | 5 | 0 | **68.75%** | 57.14% | **77.78%** | **213.86** |
| **Sunrisers Hyderabad** | 15 | 9 | 6 | 0 | **60.00%** | **60.00%** | 60.00% | 210.90 |
| **Gujarat Titans** | 17 | 10 | 7 | 0 | **58.82%** | 57.14% | 60.00% | 194.00 |
| **Rajasthan Royals** | 16 | 9 | 7 | 0 | **56.25%** | 50.00% | 66.67% | 198.20 |
| **Punjab Kings** | 14 | 7 | 6 | 1 | **53.85%** | 20.00% | 75.00% | 209.80 |
| **Delhi Capitals** | 14 | 7 | 7 | 0 | **50.00%** | 20.00% | 66.67% | 167.80 |
| **Kolkata Knight Riders** | 14 | 6 | 7 | 1 | **46.15%** | 33.33% | 57.14% | 195.83 |
| **Chennai Super Kings** | 14 | 6 | 8 | 0 | **42.86%** | 37.50% | 50.00% | 184.00 |
| **Mumbai Indians** | 14 | 4 | 10 | 0 | **28.57%** | 14.29% | 42.86% | 181.57 |
| **Lucknow Super Giants** | 14 | 4 | 10 | 0 | **28.57%** | 12.50% | 50.00% | 188.38 |

### Playoff Recap
- **Qualifier 1 (2026-05-26):** **RCB** beat **GT** by `92` runs (POTM: **RM Patidar**)
- **Eliminator (2026-05-27):** **RR** beat **SRH** by `47` runs (POTM: **V Suryavanshi**)
- **Qualifier 2 (2026-05-29):** **GT** beat **RR** by `7` wickets (POTM: **Shubman Gill**)
- **Final (2026-05-31):** **RCB** beat **GT** by `5` wickets (POTM: **V Kohli**) — **RCB Crowned IPL 2026 Champions**

---

## 2. Toss & Chasing vs. Defending Dynamics
- **Heavy Field-First Preference:** Captains elected to **field first in `82.43%` of matches**, reflecting high confidence in chasing on flat Indian pitches.
- **Chasing Dominated Outcomes:** Across `73` decisive matches, chasing teams won **`45` matches (`61.6%`)** versus **`27` defending wins (`37.0%`)** and **`1` Super Over tie** (`KKR` defeated `LSG`).
- **Toss Win ≠ Automatic Match Win:** Despite the field-first bias, teams winning the toss won the match **`50.68%`** of the time—meaning toss advantage itself was near 50/50, while **chasing efficiency** (regardless of who won the toss) drove victory!
- **Why Bottom Teams Struggled:** Both **Mumbai Indians** (`14.29%` defending win %) and **Lucknow Super Giants** (`12.50%` defending win %) could not defend totals, winning only `4` of `14` games each.

---

## 3. Venue Scoring Profiles (`13` Stadiums)
- **Highest-Scoring Grounds (Avg 1st-Innings Runs):**
  1. **Sawai Mansingh Stadium, Jaipur:** `225.50` (`4` matches, `75.0%` chasing wins)
  2. **HPCA Stadium, Dharamsala:** `221.50` (`4` matches, `50.0%` chasing wins)
  3. **Wankhede Stadium, Mumbai:** `219.71` (`7` matches, `57.1%` chasing wins)
  4. **Maharaja Yadavindra Singh Stadium, New Chandigarh:** `219.00` (`6` matches, `66.7%` chasing wins)
  5. **Rajiv Gandhi International Stadium, Hyderabad:** `209.00` (`7` matches, **`28.6%` chasing wins — `5/7` defending wins!**)
- **Strongest Chasing Venues (`>= 5` matches):**
  - **Arun Jaitley Stadium, Delhi:** `85.7%` chasing wins (`6/7`), despite housing the tournament's highest 1st-innings total (`264`).
  - **M Chinnaswamy Stadium, Bengaluru:** `80.0%` chasing wins (`4/5`).
  - **MA Chidambaram Stadium, Chennai:** `71.4%` chasing wins (`5/7`).
- **Lowest-Scoring Grounds:** **Barsapara Cricket Stadium, Guwahati** (`159.33` avg), **Arun Jaitley Stadium, Delhi** (`171.57` avg), and **Ekana Cricket Stadium, Lucknow** (`173.00` avg).
