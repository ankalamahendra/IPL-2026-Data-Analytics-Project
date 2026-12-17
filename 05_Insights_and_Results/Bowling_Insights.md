# Bowling Insights — IPL 2026

**Source:** [`02_Python_Analysis/IPL_Exploratory_Data_Analysis.ipynb`](../02_Python_Analysis/IPL_Exploratory_Data_Analysis.ipynb)  
**Scope:** Regular innings (`is_super_over == False`) across all `74` IPL 2026 matches (`880` total dismissals; bowler-credited wickets only).  
**Qualification Threshold:** `legal_balls_bowled >= 120` (`20.0` overs — `61` qualified bowlers).

![Bowling Analysis Chart](charts/03_bowling_analysis.png)

---

## 1. Top 10 Wicket-Takers
| Rank | Bowler | Team | Innings | Overs (`O.B`) | Runs Conceded | Wickets | Economy | Bowling Avg | Bowling SR | Dot Ball % |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | **K Rabada** | GT | 17 | 64.4 | 626 | **29** | 9.68 | 21.59 | **13.38** | 43.04% |
| 2 | **B Kumar** | RCB | 16 | 63.0 | 501 | **28** | **7.95** | **17.89** | 13.50 | 39.42% |
| 3 | **JC Archer** | RR | 16 | 60.0 | 559 | **25** | 9.32 | 22.36 | 14.40 | 42.78% |
| 4 | **Rashid Khan** | GT | 17 | 56.5 | 516 | **21** | 9.08 | 24.57 | 16.24 | 31.96% |
| 5 | **A Kamboj** | CSK | 14 | 50.2 | 530 | **21** | 10.53 | 25.24 | 14.38 | 37.09% |
| 6 | **E Malinga** | SRH | 15 | 54.2 | 507 | **20** | 9.33 | 25.35 | 16.30 | 34.97% |
| 7 | **Mohammed Siraj** | GT | 17 | 62.0 | 562 | **19** | 9.06 | 29.58 | 19.58 | **44.09%** |
| 8 | **Rasikh Salam** | RCB | 12 | 42.5 | 405 | **19** | 9.46 | 21.32 | 13.53 | 31.91% |
| 9 | **Kartik Tyagi** | KKR | 13 | 51.0 | 498 | **18** | 9.76 | 27.67 | 17.00 | 34.97% |
| 10 | **JO Holder** | GT | 11 | 38.2 | 290 | **17** | **7.57** | **17.06** | 13.53 | 40.00% |

---

## 2. Key Analytical Findings

### A. Complete All-Phase Impact: Bhuvneshwar Kumar
- **B Kumar (RCB)** delivered arguably the most well-rounded pace campaign of IPL 2026: `28` wickets at an economy of `7.95` and average of `17.89` across `63.0` overs—in a high-scoring season where the average 1st-innings score was `195.33`.
- Notably, he excelled at *both* ends of the innings: **`17` Powerplay wickets at `6.94` economy** and **`10` Death wickets at `9.00` economy**.

### B. Containment & Economy Specialists
- **SP Narine (KKR)** was by far the season's most economical regular bowler (`6.65` economy across `51.0` overs, `15` wickets, `42.81%` dot balls), dominating both the Middle overs (`6.47` Econ) and Death overs (`5.44` Econ, `9` Death wickets!).
- **JO Holder (GT)** combined middle-over control (`7.39` Econ, `13` Middle wickets) with wicket-taking efficiency (`7.57` overall Econ, `17.06` Avg, `13.53` SR).

### C. Strike Bowlers (Wickets per Ball)
Among bowlers with `>= 120` legal balls and `>= 10` wickets:
- **C Bosch (MI)** (`10.08` SR, `12` wkts in `20.1` ov), **SN Thakur (MI)** (`11.00` SR), **PP Hinge (SRH)** (`11.14` SR), **MA Starc (DC)** (`12.00` SR), and **J Overton (CSK)** (`12.00` SR, `8.89` Econ) struck fastest, while **K Rabada** (`13.38` SR across `64.4` ov) sustained elite strike efficiency at full workload.

### D. Phase-Wise Bowling Leaders
- **Powerplay (`>= 60` PP legal balls):** **B Kumar** (`17` wkts, `6.94` Econ), **KK Ahmed** (`7.62` Econ), **Mohammed Shami** (`9` wkts, `7.67` Econ), and **Mohammed Siraj** (`15` wkts, `8.02` Econ).
- **Middle Overs (`>= 90` Mid legal balls):** **SP Narine** (`6.47` Econ), **JO Holder** (`13` wkts, `7.39` Econ), **J Overton** (`9` wkts, `7.56` Econ), **CV Varun** (`9` wkts, `7.60` Econ), and **Noor Ahmad** (`13` wkts, `8.17` Econ).
- **Death Overs (`>= 48` Death legal balls):** **SP Narine** (`9` wkts, `5.44` Econ), **JJ Bumrah** (`8.15` Econ), **L Ngidi** (`7` wkts, `8.31` Econ), **Sakib Hussain** (`7` wkts, `8.92` Econ), and **B Kumar** (`10` wkts, `9.00` Econ).
