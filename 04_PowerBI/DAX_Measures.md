# DAX Measures Documentation — IPL 2026 Analytics

**Phase 7: DAX Calculations & Dynamic Parameters**  
Every measure below is written in its **own individual code block** (1 code block = 1 Power BI `New measure`) so you can copy and paste one by one directly into Power BI Desktop.

Organized `.dax` files by category are also saved in [`04_PowerBI/DAX_Scripts/`](DAX_Scripts/).

> **How to organize Display Folders inside Power BI Desktop:**
> 1. Create a blank table named **`_Measures`** (*Home → Enter Data → Load*).
> 2. Right-click `_Measures` → **New measure** → paste one measure at a time.
> 3. Open **Model View** (3rd icon on left) → expand `_Measures` → select the Batting measures → in the **Properties** pane on the right, type **`02 Batting`** into **Display folder**. Repeat for `01 Match & Team`, `03 Bowling`, `04 Match Phases`, and `05 Rankings & Thresholds`.
> 4. Right-click `_Measures[Column1]` → **Hide in report view** (the table icon automatically turns into a Calculator Measures icon!).

---

## 0. Dynamic What-If Parameters (`Modeling → New parameter → Numeric range`)

1. **`Min Balls Faced`**: Data type `Whole number` | Min `0` | Max `400` | Increment `25` | Default `150`
2. **`Min Legal Balls`**: Data type `Whole number` | Min `0` | Max `300` | Increment `30` | Default `120`

---

## 1. Match & Team Measures (Display Folder: `01 Match & Team`)

### 1.1 `Total Matches`
*Counts unique IPL matches in the current filter context.*
```dax
Total Matches =
DISTINCTCOUNT(FactMatches[Match ID])
```

### 1.2 `Decisive Matches`
*Counts matches with an actual winner (excludes `no result` matches from Win % denominators).*
```dax
Decisive Matches =
CALCULATE(
    DISTINCTCOUNT(FactMatches[Match ID]),
    FactMatches[Outcome Result] <> "no result"
)
```

### 1.3 `Total Teams`
*Counts the distinct franchises (`10` in IPL 2026).*
```dax
Total Teams =
DISTINCTCOUNT(DimTeam[Team Name])
```

### 1.4 `Total Runs (Tournament)`
*Sums all team runs across regular innings (excludes Super Over tie-breakers).*
```dax
Total Runs (Tournament) =
CALCULATE(
    SUM(FactDeliveries[Total Runs]),
    FactDeliveries[Is Super Over] = FALSE()
)
```

### 1.5 `Total Wickets (Tournament)`
*Counts all wickets fallen in regular innings.*
```dax
Total Wickets (Tournament) =
CALCULATE(
    COUNTROWS(FactDeliveries),
    FactDeliveries[Is Wicket] = TRUE(),
    FactDeliveries[Is Super Over] = FALSE()
)
```

### 1.6 `Average 1st Innings Score`
*Averages 1st-innings scores across decisive matches (excludes abandoned 4-over `no result` match).*
```dax
Average 1st Innings Score =
CALCULATE(
    AVERAGE(FactMatches[First Innings Runs]),
    FactMatches[Outcome Result] <> "no result"
)
```

### 1.7 `Toss Win Advantage %`
*Share of decisive matches won by the coin toss winner. Format as `0.0%`.*
```dax
Toss Win Advantage % =
DIVIDE(
    CALCULATE(
        COUNTROWS(FactMatches),
        FactMatches[Outcome Result] <> "no result",
        FactMatches[Toss Winner Won Match] = TRUE()
    ),
    [Decisive Matches],
    0
)
```

### 1.8 `Chasing Win % (Overall)`
*Share of decisive matches won by the team batting second. Format as `0.0%`.*
```dax
Chasing Win % (Overall) =
DIVIDE(
    CALCULATE(
        COUNTROWS(FactMatches),
        FactMatches[Win Type] = "Chasing (Wickets)"
    ),
    [Decisive Matches],
    0
)
```

### 1.9 `Defending Win % (Overall)`
*Share of decisive matches won by the team batting first. Format as `0.0%`.*
```dax
Defending Win % (Overall) =
DIVIDE(
    CALCULATE(
        COUNTROWS(FactMatches),
        FactMatches[Win Type] = "Defending (Runs)"
    ),
    [Decisive Matches],
    0
)
```

### 1.10 `Team Matches Played`
*Activates inactive `Team 1` and `Team 2` relationships to count total games played per franchise.*
```dax
Team Matches Played =
CALCULATE(
    DISTINCTCOUNT(FactMatches[Match ID]),
    USERELATIONSHIP(FactMatches[Team 1], DimTeam[Team Name])
)
+
CALCULATE(
    DISTINCTCOUNT(FactMatches[Match ID]),
    USERELATIONSHIP(FactMatches[Team 2], DimTeam[Team Name])
)
```

### 1.11 `Team Matches Won`
*Activates `FactMatches[Winner] → DimTeam[Team Name]` to count franchise wins.*
```dax
Team Matches Won =
CALCULATE(
    DISTINCTCOUNT(FactMatches[Match ID]),
    USERELATIONSHIP(FactMatches[Winner], DimTeam[Team Name]),
    FactMatches[Outcome Result] <> "no result"
)
```

### 1.12 `Team Matches Lost`
*Subtracts wins from decisive matches played so `no result` matches are not counted as losses.*
```dax
Team Matches Lost =
VAR DecisiveTeamMatches =
    CALCULATE(
        DISTINCTCOUNT(FactMatches[Match ID]),
        USERELATIONSHIP(FactMatches[Team 1], DimTeam[Team Name]),
        FactMatches[Outcome Result] <> "no result"
    )
    +
    CALCULATE(
        DISTINCTCOUNT(FactMatches[Match ID]),
        USERELATIONSHIP(FactMatches[Team 2], DimTeam[Team Name]),
        FactMatches[Outcome Result] <> "no result"
    )
RETURN
    DecisiveTeamMatches - [Team Matches Won]
```

### 1.13 `Team Win %`
*Franchise win percentage across decisive matches. Format as `0.0%`.*
```dax
Team Win % =
DIVIDE(
    [Team Matches Won],
    [Team Matches Won] + [Team Matches Lost],
    0
)
```

### 1.14 `Team Toss Wins`
*Counts tosses won by the selected franchise.*
```dax
Team Toss Wins =
CALCULATE(
    DISTINCTCOUNT(FactMatches[Match ID]),
    USERELATIONSHIP(FactMatches[Toss Winner], DimTeam[Team Name])
)
```

### 1.15 `Team Toss Win %`
*Toss win rate per franchise. Format as `0.0%`.*
```dax
Team Toss Win % =
DIVIDE([Team Toss Wins], [Team Matches Played], 0)
```

### 1.16 `Team Chasing Win %`
*Win rate when batting second for the selected franchise. Format as `0.0%`.*
```dax
Team Chasing Win % =
VAR ChasingMatches =
    CALCULATE(
        DISTINCTCOUNT(FactMatches[Match ID]),
        USERELATIONSHIP(FactMatches[Batting Second Team], DimTeam[Team Name]),
        FactMatches[Outcome Result] <> "no result"
    )
VAR ChasingWins =
    CALCULATE(
        DISTINCTCOUNT(FactMatches[Match ID]),
        USERELATIONSHIP(FactMatches[Batting Second Team], DimTeam[Team Name]),
        FactMatches[Win Type] = "Chasing (Wickets)"
    )
RETURN
    DIVIDE(ChasingWins, ChasingMatches, 0)
```

### 1.17 `Team Defending Win %`
*Win rate when batting first for the selected franchise. Format as `0.0%`.*
```dax
Team Defending Win % =
VAR BattingFirstMatches =
    CALCULATE(
        DISTINCTCOUNT(FactMatches[Match ID]),
        USERELATIONSHIP(FactMatches[Batting First Team], DimTeam[Team Name]),
        FactMatches[Outcome Result] <> "no result"
    )
VAR DefendingWins =
    CALCULATE(
        DISTINCTCOUNT(FactMatches[Match ID]),
        USERELATIONSHIP(FactMatches[Batting First Team], DimTeam[Team Name]),
        FactMatches[Win Type] = "Defending (Runs)"
    )
RETURN
    DIVIDE(DefendingWins, BattingFirstMatches, 0)
```

### 1.18 `Team Avg 1st Innings Score`
*Average 1st-innings total when the selected franchise bats first.*
```dax
Team Avg 1st Innings Score =
CALCULATE(
    AVERAGE(FactMatches[First Innings Runs]),
    USERELATIONSHIP(FactMatches[Batting First Team], DimTeam[Team Name]),
    FactMatches[Outcome Result] <> "no result"
)
```

### 1.19 `H2H Wins` *(Requires disconnected `DimOpponent` table for Page 4 Matrix)*
*Counts head-to-head wins of `DimTeam[Team Name]` against `DimOpponent[Opponent Team]` symmetrically across `Team 1` and `Team 2` using `FILTER` so multi-column `||` conditions evaluate cleanly.*
```dax
H2H Wins =
VAR SelectedTeam = SELECTEDVALUE(DimTeam[Team Name])
VAR SelectedOpp = SELECTEDVALUE(DimOpponent[Opponent Team])
RETURN
IF(
    SelectedTeam = SelectedOpp || ISBLANK(SelectedTeam) || ISBLANK(SelectedOpp),
    BLANK(),
    CALCULATE(
        DISTINCTCOUNT(FactMatches[Match ID]),
        FILTER(
            FactMatches,
            FactMatches[Outcome Result] <> "no result" &&
            FactMatches[Winner] = SelectedTeam &&
            (
                (FactMatches[Team 1] = SelectedTeam && FactMatches[Team 2] = SelectedOpp) ||
                (FactMatches[Team 2] = SelectedTeam && FactMatches[Team 1] = SelectedOpp)
            )
        )
    )
)
```

### 1.20 `Team Toss Bat Count`
*Counts how many times the selected team won the toss and elected to bat first.*
```dax
Team Toss Bat Count =
CALCULATE(
    DISTINCTCOUNT(FactMatches[Match ID]),
    USERELATIONSHIP(FactMatches[Toss Winner], DimTeam[Team Name]),
    FactMatches[Toss Decision] = "bat"
)
```

### 1.21 `Team Toss Field Count`
*Counts how many times the selected team won the toss and elected to field first.*
```dax
Team Toss Field Count =
CALCULATE(
    DISTINCTCOUNT(FactMatches[Match ID]),
    USERELATIONSHIP(FactMatches[Toss Winner], DimTeam[Team Name]),
    FactMatches[Toss Decision] = "field"
)
```

---

## 2. Batting Measures (Display Folder: `02 Batting`)

### 2.1 `Batter Runs`
*Total runs scored off the bat in regular innings (excludes extras & Super Overs).*
```dax
Batter Runs =
CALCULATE(
    SUM(FactDeliveries[Batter Runs]),
    FactDeliveries[Is Super Over] = FALSE()
)
```

### 2.2 `Balls Faced`
*Deliveries faced excluding wides (no-balls count as balls faced).*
```dax
Balls Faced =
CALCULATE(
    COUNTROWS(FactDeliveries),
    FactDeliveries[Is Wide] = FALSE(),
    FactDeliveries[Is Super Over] = FALSE()
)
```

### 2.3 `Batter Dismissals`
*Activates `Player Dismissed ID → DimPlayer[Player ID]` and excludes `retired hurt`.*
```dax
Batter Dismissals =
CALCULATE(
    COUNTROWS(FactDeliveries),
    USERELATIONSHIP(FactDeliveries[Player Dismissed ID], DimPlayer[Player ID]),
    FactDeliveries[Is Wicket] = TRUE(),
    FactDeliveries[Wicket Kind] <> "retired hurt",
    FactDeliveries[Is Super Over] = FALSE()
)
```

### 2.4 `Batting Average`
*Runs scored divided by dismissals (`BLANK()` if never dismissed).*
```dax
Batting Average =
DIVIDE([Batter Runs], [Batter Dismissals])
```

### 2.5 `Batting Strike Rate`
*Runs scored per 100 balls faced.*
```dax
Batting Strike Rate =
DIVIDE([Batter Runs], [Balls Faced]) * 100
```

### 2.6 `Total Fours`
*Counts boundary 4s off the bat in regular innings.*
```dax
Total Fours =
CALCULATE(
    COUNTROWS(FactDeliveries),
    FactDeliveries[Is Four] = TRUE(),
    FactDeliveries[Is Super Over] = FALSE()
)
```

### 2.7 `Total Sixes`
*Counts boundary 6s off the bat in regular innings.*
```dax
Total Sixes =
CALCULATE(
    COUNTROWS(FactDeliveries),
    FactDeliveries[Is Six] = TRUE(),
    FactDeliveries[Is Super Over] = FALSE()
)
```

### 2.8 `Boundary %`
*Percentage of a batter's runs scored via 4s and 6s. Format as `0.0%`.*
```dax
Boundary % =
DIVIDE(
    ([Total Fours] * 4) + ([Total Sixes] * 6),
    [Batter Runs],
    0
)
```

### 2.9 `Half-Centuries`
*Dynamically counts regular innings with scores between `50` and `99`.*
```dax
Half-Centuries =
VAR InningsScores =
    SUMMARIZE(
        FILTER(FactDeliveries, FactDeliveries[Is Super Over] = FALSE()),
        FactDeliveries[Match ID],
        FactDeliveries[Innings Number],
        FactDeliveries[Batter ID],
        "InnRuns", SUM(FactDeliveries[Batter Runs])
    )
RETURN
    COUNTROWS(FILTER(InningsScores, [InnRuns] >= 50 && [InnRuns] < 100))
```

### 2.10 `Centuries`
*Dynamically counts regular innings with scores of `100` or more.*
```dax
Centuries =
VAR InningsScores =
    SUMMARIZE(
        FILTER(FactDeliveries, FactDeliveries[Is Super Over] = FALSE()),
        FactDeliveries[Match ID],
        FactDeliveries[Innings Number],
        FactDeliveries[Batter ID],
        "InnRuns", SUM(FactDeliveries[Batter Runs])
    )
RETURN
    COUNTROWS(FILTER(InningsScores, [InnRuns] >= 100))
```

---

## 3. Bowling Measures (Display Folder: `03 Bowling`)

### 3.1 `Bowler Wickets`
*Activates `Bowler ID` and counts only bowler-credited wickets.*
```dax
Bowler Wickets =
CALCULATE(
    COUNTROWS(FactDeliveries),
    USERELATIONSHIP(FactDeliveries[Bowler ID], DimPlayer[Player ID]),
    FactDeliveries[Is Bowler Wicket] = TRUE(),
    FactDeliveries[Is Super Over] = FALSE()
)
```

### 3.2 `Legal Balls Bowled`
*Counts legal deliveries (excludes wides and no-balls).*
```dax
Legal Balls Bowled =
CALCULATE(
    COUNTROWS(FactDeliveries),
    USERELATIONSHIP(FactDeliveries[Bowler ID], DimPlayer[Player ID]),
    FactDeliveries[Is Legal Delivery] = TRUE(),
    FactDeliveries[Is Super Over] = FALSE()
)
```

### 3.3 `Bowling Overs (Decimal)`
*Exact `Legal Balls / 6` used for Economy Rate math.*
```dax
Bowling Overs (Decimal) =
DIVIDE([Legal Balls Bowled], 6)
```

### 3.4 `Bowling Overs (Display)`
*Cricket `O.B` string format (e.g., `38` balls = `"6.2"` overs).*
```dax
Bowling Overs (Display) =
VAR Balls = [Legal Balls Bowled]
VAR CompletedOvers = QUOTIENT(Balls, 6)
VAR RemainingBalls = MOD(Balls, 6)
RETURN
    IF(Balls > 0, CompletedOvers & "." & RemainingBalls, "0.0")
```

### 3.5 `Runs Conceded`
*Sums `Batter Runs + Wides + No Balls` (excludes byes & leg-byes).*
```dax
Runs Conceded =
CALCULATE(
    SUM(FactDeliveries[Bowler Runs Conceded]),
    USERELATIONSHIP(FactDeliveries[Bowler ID], DimPlayer[Player ID]),
    FactDeliveries[Is Super Over] = FALSE()
)
```

### 3.6 `Economy Rate`
*Runs conceded per over (lower is better).*
```dax
Economy Rate =
DIVIDE([Runs Conceded], [Bowling Overs (Decimal)])
```

### 3.7 `Bowling Average`
*Runs conceded per wicket taken (lower is better).*
```dax
Bowling Average =
DIVIDE([Runs Conceded], [Bowler Wickets])
```

### 3.8 `Bowling Strike Rate`
*Legal balls bowled per wicket taken (lower is better).*
```dax
Bowling Strike Rate =
DIVIDE([Legal Balls Bowled], [Bowler Wickets])
```

### 3.9 `Dot Balls Bowled`
*Counts legal deliveries where zero total runs were scored.*
```dax
Dot Balls Bowled =
CALCULATE(
    COUNTROWS(FactDeliveries),
    USERELATIONSHIP(FactDeliveries[Bowler ID], DimPlayer[Player ID]),
    FactDeliveries[Is Dot Ball] = TRUE(),
    FactDeliveries[Is Super Over] = FALSE()
)
```

### 3.10 `Dot Ball %`
*Percentage of legal balls bowled that were dots. Format as `0.0%`.*
```dax
Dot Ball % =
DIVIDE([Dot Balls Bowled], [Legal Balls Bowled], 0)
```

---

## 4. Match-Phase Measures (Display Folder: `04 Match Phases`)

### 4.1 `Powerplay Run Rate`
*Team scoring rate in Overs `1–6`.*
```dax
Powerplay Run Rate =
VAR PPRuns =
    CALCULATE(
        SUM(FactDeliveries[Total Runs]),
        FactDeliveries[Match Phase] = "Powerplay (1-6)",
        FactDeliveries[Is Super Over] = FALSE()
    )
VAR PPLegalBalls =
    CALCULATE(
        COUNTROWS(FactDeliveries),
        FactDeliveries[Match Phase] = "Powerplay (1-6)",
        FactDeliveries[Is Legal Delivery] = TRUE(),
        FactDeliveries[Is Super Over] = FALSE()
    )
RETURN
    DIVIDE(PPRuns, DIVIDE(PPLegalBalls, 6))
```

### 4.2 `Middle Overs Run Rate`
*Team scoring rate in Overs `7–15`.*
```dax
Middle Overs Run Rate =
VAR MidRuns =
    CALCULATE(
        SUM(FactDeliveries[Total Runs]),
        FactDeliveries[Match Phase] = "Middle (7-15)",
        FactDeliveries[Is Super Over] = FALSE()
    )
VAR MidLegalBalls =
    CALCULATE(
        COUNTROWS(FactDeliveries),
        FactDeliveries[Match Phase] = "Middle (7-15)",
        FactDeliveries[Is Legal Delivery] = TRUE(),
        FactDeliveries[Is Super Over] = FALSE()
    )
RETURN
    DIVIDE(MidRuns, DIVIDE(MidLegalBalls, 6))
```

### 4.3 `Death Overs Run Rate`
*Team scoring rate in Overs `16–20`.*
```dax
Death Overs Run Rate =
VAR DeathRuns =
    CALCULATE(
        SUM(FactDeliveries[Total Runs]),
        FactDeliveries[Match Phase] = "Death (16-20)",
        FactDeliveries[Is Super Over] = FALSE()
    )
VAR DeathLegalBalls =
    CALCULATE(
        COUNTROWS(FactDeliveries),
        FactDeliveries[Match Phase] = "Death (16-20)",
        FactDeliveries[Is Legal Delivery] = TRUE(),
        FactDeliveries[Is Super Over] = FALSE()
    )
RETURN
    DIVIDE(DeathRuns, DIVIDE(DeathLegalBalls, 6))
```

### 4.4 `Powerplay Economy`
*Bowler economy rate during Overs `1–6`.*
```dax
Powerplay Economy =
CALCULATE(
    [Economy Rate],
    FactDeliveries[Match Phase] = "Powerplay (1-6)"
)
```

### 4.5 `Death Overs Economy`
*Bowler economy rate during Overs `16–20`.*
```dax
Death Overs Economy =
CALCULATE(
    [Economy Rate],
    FactDeliveries[Match Phase] = "Death (16-20)"
)
```

---

## 5. Rankings & Dynamic Threshold Measures (Display Folder: `05 Rankings & Thresholds`)

### 5.1 `Qualified Batting Average`
*Shows Batting Average only when `Balls Faced >= Min Balls Faced Value`.*
```dax
Qualified Batting Average =
IF([Balls Faced] >= [Min Balls Faced Value], [Batting Average], BLANK())
```

### 5.2 `Qualified Batting Strike Rate`
*Shows Batting Strike Rate only when `Balls Faced >= Min Balls Faced Value`.*
```dax
Qualified Batting Strike Rate =
IF([Balls Faced] >= [Min Balls Faced Value], [Batting Strike Rate], BLANK())
```

### 5.3 `Qualified Economy Rate`
*Shows Economy Rate only when `Legal Balls Bowled >= Min Legal Balls Value`.*
```dax
Qualified Economy Rate =
IF([Legal Balls Bowled] >= [Min Legal Balls Value], [Economy Rate], BLANK())
```

### 5.4 `Qualified Bowling Strike Rate`
*Shows Bowling Strike Rate only when `Legal Balls Bowled >= Min Legal Balls Value` and `Bowler Wickets >= 5`.*
```dax
Qualified Bowling Strike Rate =
IF(
    [Legal Balls Bowled] >= [Min Legal Balls Value] && [Bowler Wickets] >= 5,
    [Bowling Strike Rate],
    BLANK()
)
```

### 5.5 `Batter Runs Rank`
*Dynamic rank by `Batter Runs` within active slicers.*
```dax
Batter Runs Rank =
IF(
    [Batter Runs] > 0,
    RANKX(ALLSELECTED(DimPlayer[Player Name]), [Batter Runs], , DESC, Dense)
)
```

### 5.6 `Bowler Wickets Rank`
*Dynamic rank by `Bowler Wickets` within active slicers.*
```dax
Bowler Wickets Rank =
IF(
    [Bowler Wickets] > 0,
    RANKX(ALLSELECTED(DimPlayer[Player Name]), [Bowler Wickets], , DESC, Dense)
)
```

### 5.7 `Qualified Economy Rank`
*Dynamic rank by lowest `Qualified Economy Rate` (Rank #1 = lowest economy).*
```dax
Qualified Economy Rank =
IF(
    NOT ISBLANK([Qualified Economy Rate]),
    RANKX(
        FILTER(ALLSELECTED(DimPlayer[Player Name]), NOT ISBLANK([Qualified Economy Rate])),
        [Qualified Economy Rate],
        ,
        ASC,
        Dense
    )
)
```

### 5.8 `Team Win % Rank`
*Dynamic franchise rank by `Team Win %`.*
```dax
Team Win % Rank =
RANKX(ALLSELECTED(DimTeam[Team Name]), [Team Win %], , DESC, Dense)
```

### 5.9 `Player Workload Balls`
*Combines batting balls faced and legal balls bowled so Page 5's All-Rounder Scatter sizes both batters and bowlers cleanly (no 0-size hidden bowlers).*
```dax
Player Workload Balls =
[Balls Faced] + [Legal Balls Bowled]
```

### 5.10 `POTM Awards`
*Explicit sum of Player of the Match awards for Page 5 comparison KPI cards.*
```dax
POTM Awards =
SUM(DimPlayer[POTM Awards])
```

### 5.11 `Batter Runs (Scatter)`
*Forces `0` instead of `BLANK()` so pure bowlers with 0 runs still appear on Page 5's Scatter Chart.*
```dax
Batter Runs (Scatter) =
[Batter Runs] + 0
```

### 5.12 `Bowler Wickets (Scatter)`
*Forces `0` instead of `BLANK()` so pure batters with 0 wickets still appear on Page 5's Scatter Chart.*
```dax
Bowler Wickets (Scatter) =
[Bowler Wickets] + 0
```
