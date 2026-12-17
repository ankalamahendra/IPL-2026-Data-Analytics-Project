# Best Balanced IPL 2026 Playing XI Analysis

**Script:** [`02_Python_Analysis/scripts/select_best_xi.py`](../02_Python_Analysis/scripts/select_best_xi.py)  
**Verified Role Metadata:** [`01_Data/Metadata/player_roles.csv`](../01_Data/Metadata/player_roles.csv) (`202` players)  
**Output Table:** [`01_Data/Processed/best_playing_xi.csv`](../01_Data/Processed/best_playing_xi.csv) (`11` selected players)

---

## 1. Selection Methodology & Configurable Criteria

Rather than picking top run-scorers or wicket-takers blindly, our franchise selection model enforces **role quotas**, **minimum workload thresholds**, and **normalized multi-metric composite scoring** across regular IPL 2026 innings (`is_super_over == False`).

### A. Minimum Sample Thresholds (Configurable via CLI Flags)
| Pool | Threshold | Qualified Pool |
|---|---|---|
| **Openers & Middle Order** | `balls_faced >= 150` AND `batting_innings >= 8` | Prevents short-cameo SR inflation |
| **Verified Wicketkeepers** | `stumpings > 0` in `deliveries.csv` AND `balls_faced >= 150` | Objectively proves on-field keeping in 2026 |
| **All-Rounders** | `balls_faced >= 80` AND `legal_balls_bowled >= 120` (20+ overs) | Ensures genuine dual-discipline contribution |
| **Specialist Bowlers** | `legal_balls_bowled >= 180` (30+ overs) AND `wickets_taken >= 10` | Filters out part-time/low-sample bowlers |

### B. Composite Scoring Weights (0–100 Scale via Min-Max Normalization)
- **Batters (Openers & Middle Order):** `25%` Batting Avg + `25%` Strike Rate + `20%` Total Runs + `15%` Consistency (`30+` knock %) + `15%` Phase SR (`pp_strike_rate` for Openers; `50/50` Middle + Death SR for Middle Order).
- **Wicketkeepers:** `25%` Batting Avg + `25%` Strike Rate + `20%` Total Runs + `15%` Consistency + `15%` Keeping Dismissals (`catches + 2 × stumpings`).
- **All-Rounders:** `20%` Runs + `15%` Bat Avg + `15%` Bat SR + `20%` Wickets + `15%` Inverse Economy + `15%` Inverse Bowling SR.
- **Specialist Bowlers:** `25%` Wickets + `25%` Inverse Economy + `20%` Inverse Bowling SR + `15%` Inverse Bowling Avg + `15%` Dot Ball %.

### C. Role Verification Transparency (`player_roles.csv`)
Across all `202` players in IPL 2026:
- `61` classified via **Verified (Cricsheet Batting Slot)** (`avg_entry_over` & `opener_pct`)
- `52` classified via **Verified (Cricsheet + Public Profile)** (bowling style verified against official IPL/franchise profiles)
- `10` classified via **Verified (Cricsheet Stumping)** (`stumpings > 0`)
- `29` flagged as **Inferred (Data Workload)**
- `50` flagged as **Unknown (Low Sample Size)**

---

## 2. Final Selected Best IPL 2026 Playing XI

| Order | Player | Franchise | Squad Role | Score | Key Supporting Metrics (Regular Innings) |
|---:|---|---|---|---:|---|
| **1** | **V Suryavanshi** | RR | Opener | **93.64** | `776` runs, Avg `48.50`, SR `237.31`, `75.0%` 30+ knocks, PP SR `233.63` |
| **2** | **V Kohli** | RCB | Opener | **66.53** | `675` runs, Avg `56.25`, SR `165.85`, `56.3%` 30+ knocks, Final POTM |
| **3** | **Ishan Kishan** | SRH | Wicketkeeper / Middle Order | **69.63** | `602` runs, Avg `40.13`, SR `182.42`, `53.3%` 30+ knocks, `8` catches, `1` stumping |
| **4** | **RM Patidar** | RCB | Middle-Order Batter | **77.29** | `501` runs, Avg `41.75`, SR `192.69`, Mid SR `201.25`, Death SR `249.12` |
| **5** | **H Klaasen** | SRH | Middle-Order Batter | **71.81** | `624` runs, Avg `48.00`, SR `160.00`, **`73.3%` 30+ knocks**, Death SR `177.88` |
| **6** | **RA Jadeja** | RR | All-Rounder (Spin) | **66.16** | `266` runs (**Avg `66.50`**, SR `135.03`) + `10` wkts (`33.0` ov, Econ `8.39`) |
| **7** | **KH Pandya** | RCB | All-Rounder (Spin) | **63.31** | `226` runs (Avg `37.67`, SR `145.81`) + `14` wkts (`50.3` ov, Econ `8.42`) |
| **8** | **SP Narine** | KKR | Spin Bowler | **65.29** | `15` wkts (`51.0` ov, **Econ `6.65`**, `42.8%` dots, Death Econ `5.44`) |
| **9** | **B Kumar** | RCB | Fast Bowler | **86.43** | `28` wkts (`63.0` ov, **Econ `7.95`**, Avg `17.89`, SR `13.50`, `17` PP wkts) |
| **10** | **K Rabada** | GT | Fast Bowler | **76.63** | **`29` wkts** (`64.4` ov, Econ `9.68`, **SR `13.38`**, `43.0%` dots) |
| **11** | **JO Holder** | GT | Fast Bowler | **75.31** | `17` wkts (`38.2` ov, **Econ `7.57`**, **Avg `17.06`**, SR `13.53`) + `65` runs |

**Team Balance Check:**
- **Batting Depth:** Explosive Powerplay (`V Suryavanshi` + `V Kohli`), elite spin-hitting middle order (`Ishan Kishan` + `RM Patidar` + `H Klaasen`), proven finishers (`RA Jadeja` + `KH Pandya`), and lower-order hitting from `SP Narine` & `JO Holder`.
- **Bowling Options (`6` Full-Workload Bowlers):** `3` Pace (`B Kumar` new-ball & death, `K Rabada` strike pace, `JO Holder` middle & death) + `3` Spin (`SP Narine` mystery containment, `RA Jadeja` & `KH Pandya` left-arm spin).

---

## 3. Why Top Alternative Candidates Were Not Selected

| Candidate | Role | Score | Why They Missed the Final XI |
|---|---|---:|---|
| **Abhishek Sharma** (SRH) | Opener | 62.32 | Explosive (`563` runs, SR `204.73`), but trailed `V Suryavanshi` (`93.64`) and `V Kohli` (`66.53` on Avg `56.25` vs `40.21`). |
| **Shubman Gill** (GT) | Opener | 60.66 | Scored `732` runs (`68.8%` consistency), but lower SR (`163.03`) and PP SR (`157.89`) placed him 4th behind Kohli (`66.53`) & Suryavanshi (`93.64`). |
| **KL Rahul** (DC) | Opener / WK | 73.17 | Highest raw WK score (`593` runs, `45.62` Avg), but opened 100% of his innings (`avg_entry_over = 1.0`). Selecting natural #3 WK **Ishan Kishan** (`69.63`, `182.42` SR) kept both Openers and #3–5 in their true positions. |
| **SS Iyer** (PBKS) | Middle Order | 71.14 | Outstanding `55.33` average (`498` runs), narrowly edged by `RM Patidar` (`77.29`, SR `192.69`) and `H Klaasen` (`71.81`, `624` runs, `73.3%` consistency). |
| **J Overton** (CSK) | All-Rounder (Pace) | 59.28 | Best bowling SR (`12.00`, `14` wkts), but smaller workload (`28.0` ov, `136` runs) than `RA Jadeja` (`66.16`) and `KH Pandya` (`63.31`, `50.3` ov). |
| **JC Archer** (RR) | Fast Bowler | 71.29 | `25` wickets at `42.78%` dots, narrowly edged for the 3rd pace spot by `JO Holder` (`75.31`) due to Holder's much lower economy (`7.57` vs `9.32`) and bowling average (`17.06` vs `22.36`). |
| **Rashid Khan** (GT) | Spin Bowler | 55.81 | Top spin wicket-taker (`21` wkts), but `SP Narine` (`65.29`) beat him strongly on economy (`6.65` vs `9.08`) and dot ball % (`42.81%` vs `31.96%`). |

---

## 4. Selection Limitations & Assumptions
1. **Overseas Player Cap Note:** This purely statistical XI selects the top performers irrespective of franchise nationality rules (`H Klaasen`, `SP Narine`, `K Rabada`, `JO Holder` = `4` overseas players, which actually *satisfies* the IPL's 4-overseas-player rule!). *(Note: Nationality is not stored in Cricsheet JSON and is noted purely as a cricket domain verification check.)*
2. **Single-Season Snapshot (`2026`):** Reflects peak IPL 2026 tournament form across `74` matches rather than multi-year career longevity.
3. **Configurable Sensitivity:** Tightening `--min-bowl-balls` to `240` (40+ overs) would remove `JO Holder` (`38.2` ov) and promote `JC Archer` (`60.0` ov) into the XI—demonstrating why transparent thresholds matter.
