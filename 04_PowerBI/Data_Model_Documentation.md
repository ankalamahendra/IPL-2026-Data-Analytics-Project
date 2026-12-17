# Power BI Data Model Documentation (Star Schema)

**Phase 7: Analytical Data Modeling**  
This document defines the Star Schema relationships, cardinality, filter directions, role-playing dimension strategy, and Power BI Model View configuration for `IPL_Analytics.pbix`.

---

## 1. Model Architecture Overview

We use a **Star Schema** separating transactional events (**Fact Tables**) from descriptive lookup attributes (**Dimension Tables**):

- **Fact Tables (`2`):**
  - `FactMatches` (`74` rows — match-level grain: 1 row per IPL 2026 match)
  - `FactDeliveries` (`17,527` rows — delivery-level grain: 1 row per ball bowled)
- **Dimension Tables (`5`):**
  - `DimPlayer` (`202` rows — 1 row per unique `Player ID`)
  - `DimTeam` (`10` rows — 1 row per IPL 2026 franchise)
  - `DimVenue` (`13` rows — 1 row per standardized stadium)
  - `DimDate` (`65` rows — continuous calendar `2026-03-28` to `2026-05-31`)
  - `DimSeason` (`1` row — `"2026"` / `"IPL 2026"`, ready for multi-season scaling)
- **Helper Tables (`3`):**
  - `_Measures` (dedicated empty table housing all DAX measures in Display Folders)
  - `Min Balls Faced` (What-If Parameter table: `0–400`, step `25`, default `150`)
  - `Min Legal Balls` (What-If Parameter table: `0–300`, step `30`, default `120`)

---

## 2. Star Schema Diagram

```text
   [DimDate] (1) ──────► [*]
   [DimVenue] (1) ─────► [*] [FactMatches] (1) ──────► [*] [FactDeliveries]
   [DimSeason] (1) ────► [*]                                 ▲   ▲   ▲
                                                             │   │   │
        (Inactive role-playing links) ───────────────────────┘   │   │
                                                                 │   │
   [DimPlayer] (1) ──(Active: Batter ID)─────────────────────────┘   │
               (1) ──(Inactive: Bowler ID)───────────────────────────┘
               (1) ──(Inactive: Player Dismissed ID)─────────────────┘

   [DimTeam]   (1) ──(Active: FactDeliveries[Batting Team])
               (1) ──(Inactive: FactDeliveries[Bowling Team])
               (1) ──(Inactive: FactMatches[Team 1], [Team 2], [Winner],
                                [Toss Winner], [Batting First Team], [Batting Second Team])
```

---

## 3. Complete Relationship Table (Model View Setup)

Create these exact relationships in Power BI Desktop **Model View** (all **Single** cross-filter direction):

| # | From Table (Many `*`) | Column | To Table (One `1`) | Column | Cardinality | Cross-Filter | Active? | Purpose |
|---:|---|---|---|---|---|---|---|---|
| 1 | `FactMatches` | `Match Date` | `DimDate` | `Match Date` | Many-to-One (`*:1`) | Single | **Yes** | Date/month filtering across matches & deliveries |
| 2 | `FactMatches` | `Venue` | `DimVenue` | `Venue` | Many-to-One (`*:1`) | Single | **Yes** | Stadium/city slicing across matches & deliveries |
| 3 | `FactMatches` | `Season` | `DimSeason` | `Season` | Many-to-One (`*:1`) | Single | **Yes** | Season slicer across matches & deliveries |
| 4 | `FactDeliveries` | `Match ID` | `FactMatches` | `Match ID` | Many-to-One (`*:1`) | Single | **Yes** | Propagates match, date, venue, and stage filters to deliveries |
| 5 | `FactDeliveries` | `Batter ID` | `DimPlayer` | `Player ID` | Many-to-One (`*:1`) | Single | **Yes** | Default player context for batting visuals |
| 6 | `FactDeliveries` | `Bowler ID` | `DimPlayer` | `Player ID` | Many-to-One (`*:1`) | Single | **No** | Activated in bowling DAX via `USERELATIONSHIP` |
| 7 | `FactDeliveries` | `Player Dismissed ID` | `DimPlayer` | `Player ID` | Many-to-One (`*:1`) | Single | **No** | Activated for batting dismissals (`Batting Average`) via `USERELATIONSHIP` |
| 8 | `FactDeliveries` | `Batting Team` | `DimTeam` | `Team Name` | Many-to-One (`*:1`) | Single | **Yes** | Default team context for delivery-level batting metrics |
| 9 | `FactDeliveries` | `Bowling Team` | `DimTeam` | `Team Name` | Many-to-One (`*:1`) | Single | **No** | Activated for team bowling runs/wickets via `USERELATIONSHIP` |
| 10 | `FactMatches` | `Team 1` | `DimTeam` | `Team Name` | Many-to-One (`*:1`) | Single | **No** | Activated in `Team Matches Played` via `USERELATIONSHIP` |
| 11 | `FactMatches` | `Team 2` | `DimTeam` | `Team Name` | Many-to-One (`*:1`) | Single | **No** | Activated in `Team Matches Played` via `USERELATIONSHIP` |
| 12 | `FactMatches` | `Winner` | `DimTeam` | `Team Name` | Many-to-One (`*:1`) | Single | **No** | Activated in `Team Matches Won` via `USERELATIONSHIP` |
| 13 | `FactMatches` | `Toss Winner` | `DimTeam` | `Team Name` | Many-to-One (`*:1`) | Single | **No** | Activated in `Team Toss Wins` via `USERELATIONSHIP` |
| 14 | `FactMatches` | `Batting First Team` | `DimTeam` | `Team Name` | Many-to-One (`*:1`) | Single | **No** | Activated in `Defending Win %` & `Avg 1st Innings Score` |
| 15 | `FactMatches` | `Batting Second Team` | `DimTeam` | `Team Name` | Many-to-One (`*:1`) | Single | **No** | Activated in `Chasing Win %` via `USERELATIONSHIP` |

---

## 4. Why This Design Avoids Ambiguous Relationships

1. **No Direct `DimDate`/`DimVenue`/`DimSeason` → `FactDeliveries` Links:** Those dimensions filter `FactMatches`, which flows single-direction (`1 → *`) down to `FactDeliveries` via `Match ID`. Connecting them directly to both Fact tables would create multiple filter paths.
2. **Role-Playing `DimPlayer` (`Batter ID` vs. `Bowler ID` vs. `Player Dismissed ID`):** Power BI allows only **one active relationship** between two tables. Keeping `Batter ID` active and `Bowler ID` / `Player Dismissed ID` inactive lets one `DimPlayer` slicer drive Batting, Bowling, and All-Rounder cards simultaneously via `USERELATIONSHIP()`.
3. **Why `Player Dismissed ID` Must Be Separate from `Batter ID`:** If a non-striker is run out, `Batter ID` is the striker while `Player Dismissed ID` is the non-striker! Using `USERELATIONSHIP(FactDeliveries[Player Dismissed ID], DimPlayer[Player ID])` guarantees exact dismissal counts for every batter.
4. **Why All `DimTeam → FactMatches` Links Are Inactive:** Since `DimTeam → FactDeliveries[Batting Team]` is active, leaving all `DimTeam → FactMatches` links inactive prevents circular/ambiguous paths while enabling exact match-level team KPIs via `USERELATIONSHIP()`.

---

## 5. Post-Load Model Settings (Power BI Data View Checklist)
1. **Mark as Date Table:** Select `DimDate` → **Table tools → Mark as date table** → choose `Match Date`.
2. **Sort by Column:**
   - Select `FactMatches[Stage]` → **Column tools → Sort by column** → `Stage Sort Order`.
   - Select `FactDeliveries[Match Phase]` → **Column tools → Sort by column** → `Phase Sort Order`.
   - Select `DimDate[Month Name]` → **Column tools → Sort by column** → `Month Number`.
3. **Disable Auto Date/Time:** **File → Options → Current File → Data Load** → uncheck *Auto date/time*.
4. **Hide Foreign Keys & Sort Columns** in Report View (`Stage Sort Order`, `Phase Sort Order`, `FactDeliveries[Match ID]`, `Batter ID`, `Bowler ID`, `Player Dismissed ID`) to keep the Fields pane clean.
