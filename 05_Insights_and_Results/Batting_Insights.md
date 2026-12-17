# Batting Insights — IPL 2026

**Source:** [`02_Python_Analysis/IPL_Exploratory_Data_Analysis.ipynb`](../02_Python_Analysis/IPL_Exploratory_Data_Analysis.ipynb)  
**Scope:** Regular innings (`is_super_over == False`) across all `74` IPL 2026 matches (`27,450` total runs, `2,333` fours, `1,426` sixes).  
**Qualification Threshold:** `balls_faced >= 150` (`46` qualified batters) for averages, strike rates, and consistency rankings.

![Batting Analysis Chart](charts/02_batting_analysis.png)

---

## 1. Overall Run-Scoring Leaders
| Rank | Player | Team | Innings | Runs | Balls | Average | Strike Rate | 4s | 6s | 50s/100s | Boundary % |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | **V Suryavanshi** | RR | 16 | **776** | 327 | 48.50 | **237.31** | 63 | **72** | 5 / 1 | **88.14%** |
| 2 | **Shubman Gill** | GT | 16 | **732** | 449 | 45.75 | 163.03 | 74 | 33 | 6 / 1 | 67.49% |
| 3 | **B Sai Sudharsan** | GT | 17 | **722** | 457 | 45.12 | 157.99 | **75** | 30 | 8 / 1 | 66.48% |
| 4 | **V Kohli** | RCB | 16 | **675** | 407 | **56.25** | 165.85 | 73 | 25 | 5 / 1 | 65.48% |
| 5 | **H Klaasen** | SRH | 15 | **624** | 390 | 48.00 | 160.00 | 48 | 31 | 6 / 0 | 60.58% |
| 6 | **Ishan Kishan** | SRH | 15 | **602** | 330 | 40.13 | 182.42 | 60 | 32 | 6 / 0 | 71.76% |
| 7 | **KL Rahul** | DC | 14 | **593** | 340 | 45.62 | 174.41 | 56 | 31 | 5 / 1 | 69.14% |
| 8 | **Abhishek Sharma** | SRH | 15 | **563** | 275 | 40.21 | 204.73 | 50 | 43 | 4 / 1 | 81.35% |
| 9 | **MR Marsh** | LSG | 13 | **563** | 345 | 43.31 | 163.19 | 51 | 36 | 3 / 1 | 74.60% |
| 10 | **JC Buttler** | GT | 17 | **526** | 345 | 37.57 | 152.46 | 51 | 26 | 4 / 0 | 68.44% |

---

## 2. Key Analytical Findings

### A. Historic Power-Hitting Combined with Volume
- **V Suryavanshi (RR)** posted an extraordinary combination of volume and tempo: `776` runs at a `237.31` strike rate with `72` sixes (`88.14%` of runs from boundaries) and a `75.0%` 30+ knock consistency rate (`12` of `16` innings).
- **Abhishek Sharma (SRH)** (`563` runs, SR `204.73`, `81.35%` boundary %) and **FH Allen (KKR)** (`349` runs, SR `214.11`, `85.96%` boundary %) provided top-order acceleration above `200` SR.

### B. Average vs. Strike Rate Balance (Anchors & Finishers)
- **V Kohli (RCB)** led top-order volume anchors with a `56.25` batting average alongside a `165.85` strike rate (`675` runs, `4` not outs), including Player of the Match in the Final.
- **SS Iyer (PBKS)** (`498` runs, Avg `55.33`, SR `168.81`) and **KL Rahul (DC)** (`593` runs, Avg `45.62`, SR `174.41`) combined high wicket preservation with rapid scoring.
- **RA Jadeja (RR)** (`66.50` Avg, `7` not outs) and **RK Singh (KKR)** (`59.00` Avg, `6` not outs) topped raw batting averages primarily due to lower-order not-out finishes.

### C. Consistency Leaders (`30+` Knock Rate)
Among batters facing `>= 150` balls:
1. **V Suryavanshi:** `75.0%` (`12/16` innings >= 30)
2. **H Klaasen:** `73.3%` (`11/15` innings >= 30)
3. **Shubman Gill:** `68.8%` (`11/16` innings >= 30)
4. **MR Marsh & P Simran Singh:** `61.5%` (`8/13` innings >= 30)

### D. Match-Phase Specialists
- **Powerplay (`1–6`, `>= 80` PP balls):** **V Suryavanshi** (`521` runs, SR `233.63`), **Priyansh Arya** (`294` runs, SR `214.60`), and **Abhishek Sharma** (`369` runs, SR `214.53`) dominated the field restrictions.
- **Middle Overs (`7–15`, `>= 80` Mid balls):** **V Suryavanshi** (`240.43` SR), **Abhishek Sharma** (`202.33` SR), **RM Patidar** (`322` runs, `201.25` SR), and **KL Rahul** (`284` runs, `189.33` SR) kept scoring rates high against spin.
- **Death Overs (`16–20`, `>= 50` Death balls):** **Tilak Varma** (`154` runs, `256.67` SR), **RM Patidar** (`142` runs, `249.12` SR), **D Ferreira** (`184` runs, `221.69` SR), and **TH David** (`167` runs, `214.10` SR) excelled as finishers.
