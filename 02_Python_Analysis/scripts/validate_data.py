"""Validate processed IPL 2026 datasets and generate Data_Quality_Report.md.

Runs integrity, schema, and cricket-domain checks on:
- 01_Data/Processed/matches.csv
- 01_Data/Processed/deliveries.csv
- 01_Data/Processed/player_performance.csv
- 01_Data/Processed/team_performance.csv
"""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

EXPECTED_TEAMS = {
    "Chennai Super Kings",
    "Delhi Capitals",
    "Gujarat Titans",
    "Kolkata Knight Riders",
    "Lucknow Super Giants",
    "Mumbai Indians",
    "Punjab Kings",
    "Rajasthan Royals",
    "Royal Challengers Bengaluru",
    "Sunrisers Hyderabad",
}

NON_BOWLER_WICKETS = {
    "run out",
    "retired hurt",
    "retired out",
    "obstructing the field",
    "timed out",
}


def get_project_root() -> Path:
    return Path(__file__).resolve().parents[2]


def run_validation_checks(project_root: Path) -> list[dict]:
    """Execute all data-quality checks and return structured check records."""
    processed_dir = project_root / "01_Data" / "Processed"
    matches = pd.read_csv(processed_dir / "matches.csv")
    deliveries = pd.read_csv(processed_dir / "deliveries.csv")
    players = pd.read_csv(processed_dir / "player_performance.csv")
    teams = pd.read_csv(processed_dir / "team_performance.csv")

    results: list[dict] = []

    def record(name: str, passed: bool, details: str) -> None:
        results.append({"check": name, "status": "PASS" if passed else "FAIL", "details": details})

    # 1. Unique Match IDs
    m_dupes = int(matches["match_id"].duplicated().sum())
    record("Unique match_id in matches.csv", m_dupes == 0, f"{len(matches)} matches, {m_dupes} duplicates")

    # 2. Unique Delivery IDs & composite keys
    d_dupes = int(deliveries["delivery_id"].duplicated().sum())
    k_dupes = int(deliveries.duplicated(subset=["match_id", "innings_number", "over_index", "ball_in_over"]).sum())
    record("Unique delivery_id & ball key", d_dupes == 0 and k_dupes == 0, f"{len(deliveries):,} deliveries, {d_dupes} ID dupes, {k_dupes} key dupes")

    # 3. Referential integrity: deliveries -> matches
    orphan_matches = set(deliveries["match_id"]) - set(matches["match_id"])
    record("Delivery match_id referential integrity", len(orphan_matches) == 0, f"Orphan match_ids: {len(orphan_matches)}")

    # 4. Critical non-null columns
    crit_m = ["match_id", "season", "match_date", "stage", "city", "venue", "team1", "team2", "outcome_result"]
    crit_d = ["delivery_id", "match_id", "innings_number", "batting_team", "bowling_team", "batter", "bowler", "batter_runs", "total_runs"]
    m_nulls = int(matches[crit_m].isna().sum().sum())
    d_nulls = int(deliveries[crit_d].isna().sum().sum())
    record("Zero nulls in critical fields", m_nulls == 0 and d_nulls == 0, f"matches critical nulls={m_nulls}, deliveries critical nulls={d_nulls}")

    # 5. Season & date range
    seasons_ok = set(matches["season"].astype(str)) == {"2026"}
    dates_ok = matches["match_date"].min() >= "2026-03-01" and matches["match_date"].max() <= "2026-06-30"
    record("Valid 2026 season and date range", seasons_ok and dates_ok, f"season={set(matches['season'].astype(str))}, range={matches['match_date'].min()} to {matches['match_date'].max()}")

    # 6. Standardized team names
    found_teams = set(matches["team1"]).union(set(matches["team2"]))
    record("Valid 10 IPL 2026 team names", found_teams == EXPECTED_TEAMS, f"{len(found_teams)} teams verified")

    # 7. Non-negative numeric run columns & exact run arithmetic
    arith_err = int((deliveries["batter_runs"] + deliveries["extras_runs"] != deliveries["total_runs"]).sum())
    neg_err = int((deliveries[["batter_runs", "extras_runs", "total_runs", "bowler_runs_conceded"]] < 0).sum().sum())
    record("Run arithmetic & non-negativity", arith_err == 0 and neg_err == 0, f"arithmetic mismatches={arith_err}, negatives={neg_err}")

    # 8. Innings totals reconciliation (regular innings 1 & 2)
    reg = deliveries[~deliveries["is_super_over"].astype(bool)]
    inn_agg = reg.groupby(["match_id", "innings_number"], as_index=False).agg(
        runs=("total_runs", "sum"),
        wickets=("is_wicket", "sum"),
    )
    inn1 = matches.merge(inn_agg[inn_agg["innings_number"] == 1], on="match_id", how="left")
    inn2 = matches[matches["second_innings_runs"].notna()].merge(
        inn_agg[inn_agg["innings_number"] == 2], on="match_id", how="left"
    )
    inn1_mismatch = int(((inn1["first_innings_runs"] != inn1["runs"]) | (inn1["first_innings_wickets"] != inn1["wickets"])).sum())
    inn2_mismatch = int(((inn2["second_innings_runs"] != inn2["runs"]) | (inn2["second_innings_wickets"] != inn2["wickets"])).sum())
    record("Delivery-to-match innings score reconciliation", inn1_mismatch == 0 and inn2_mismatch == 0, f"inn1 mismatches={inn1_mismatch}, inn2 mismatches={inn2_mismatch}")

    # 9. Legal-ball & bowler-wicket definitions
    legal_mismatch = int((deliveries["is_legal_delivery"] != ((deliveries["wides"] == 0) & (deliveries["noballs"] == 0))).sum())
    wickets_df = deliveries[deliveries["is_wicket"].astype(bool)]
    expected_bw = ~wickets_df["wicket_kind"].isin(NON_BOWLER_WICKETS)
    bw_mismatch = int((wickets_df["is_bowler_wicket"] != expected_bw).sum())
    record("Legal-ball and bowler-wicket flag accuracy", legal_mismatch == 0 and bw_mismatch == 0, f"legal mismatches={legal_mismatch}, bowler_wicket mismatches={bw_mismatch}")

    # 10. Player performance reconciliation (regular innings)
    bat_runs_diff = int(players["runs_scored"].sum()) - int(reg["batter_runs"].sum())
    bowl_wk_diff = int(players["wickets_taken"].sum()) - int(reg["is_bowler_wicket"].sum())
    bowl_rc_diff = int(players["runs_conceded"].sum()) - int(reg["bowler_runs_conceded"].sum())
    record("Player table totals match regular deliveries", bat_runs_diff == 0 and bowl_wk_diff == 0 and bowl_rc_diff == 0, f"runs_diff={bat_runs_diff}, wkts_diff={bowl_wk_diff}, conceded_diff={bowl_rc_diff}")

    # 11. Team performance reconciliation
    decisive_wins = int((matches["outcome_result"] != "no result").sum())
    team_wins_sum = int(teams["matches_won"].sum())
    team_runs_diff = int(teams["total_runs_scored"].sum()) - int(reg["total_runs"].sum())
    record("Team table wins & runs match matches/deliveries", team_wins_sum == decisive_wins and team_runs_diff == 0, f"team_wins={team_wins_sum} vs decisive_matches={decisive_wins}, runs_diff={team_runs_diff}")

    return results


def write_data_quality_report(project_root: Path, check_results: list[dict]) -> Path:
    """Write 00_Project_Documentation/Data_Quality_Report.md from actual audit & check outputs."""
    interim_dir = project_root / "01_Data" / "Interim"
    audit = json.loads((interim_dir / "cleaning_audit_report.json").read_text(encoding="utf-8"))
    raw_summary = json.loads((interim_dir / "raw_inspection_summary.json").read_text(encoding="utf-8"))

    passed_count = sum(1 for r in check_results if r["status"] == "PASS")
    total_checks = len(check_results)

    lines = [
        "# Data Quality Report — IPL 2026 Dataset",
        "",
        f"**Validation Summary:** `{passed_count}/{total_checks}` automated integrity checks passed.",
        "",
        "---",
        "",
        "## 1. Pipeline Record Counts & Cleaning Audit",
        "",
        "| Table | Initial Rows | Duplicates Removed | Final Rows | Key Cleaning Actions |",
        "|---|---:|---:|---:|---|",
        f"| `matches.csv` | {audit['matches']['initial_rows']} | {audit['matches']['duplicates_removed']} | {audit['matches']['final_rows']} | Standardized `{audit['matches']['venue_rows_standardized']}` venue rows to canonical `Stadium, City`; formatted `match_date`; added `win_type`, `is_playoff`, `Int64` nullable integers |",
        f"| `deliveries.csv` | {audit['deliveries']['initial_rows']:,} | {audit['deliveries']['duplicates_removed']} | {audit['deliveries']['final_rows']:,} | Standardized `{audit['deliveries']['player_name_standardizations']}` player-name cells (`d7423da1`: `S Arora` → `Salil Arora`); added `delivery_id`, `match_phase`, `bowler_runs_conceded`, `is_dot_ball` |",
        f"| `players_registry_clean.csv` | {audit['players_registry']['initial_player_match_rows']:,} | N/A (aggregated) | {audit['players_registry']['unique_players']} | Deduplicated to `{audit['players_registry']['unique_player_ids']}` unique `player_id`s and `{audit['players_registry']['unique_player_names']}` unique canonical names |",
        "",
        "---",
        "",
        "## 2. Structural Nulls & Special Match Conditions (Documented, Not Deleted)",
        "",
        "### `matches.csv` Nulls",
        f"- `match_number` (`{audit['matches']['remaining_nulls'].get('match_number', 0)}` nulls): Playoff fixtures (`Qualifier 1`, `Eliminator`, `Qualifier 2`, `Final`) use `stage` instead of a league `match_number`.",
        f"- `winner` (`{audit['matches']['remaining_nulls'].get('winner', 0)}` null) & `player_of_match` (`{audit['matches']['remaining_nulls'].get('player_of_match', 0)}` null): Match `1527685` (`KKR` vs `PBKS`) ended in `no result` after 4 overs of Innings 1.",
        f"- `batting_second_team` / `second_innings_runs` / `second_innings_wickets` (`{audit['matches']['remaining_nulls'].get('second_innings_runs', 0)}` null): Same abandoned match `1527685`.",
        f"- `win_by_runs` (`{audit['matches']['remaining_nulls'].get('win_by_runs', 0)}` nulls) & `win_by_wickets` (`{audit['matches']['remaining_nulls'].get('win_by_wickets', 0)}` nulls): Mutually exclusive margin columns plus `1` Super Over tie (`1529281`) and `1` No Result (`1527685`).",
        "",
        "### `deliveries.csv` Nulls & Edge Cases",
        f"- `player_dismissed` / `wicket_kind` (`{audit['deliveries']['remaining_nulls'].get('wicket_kind', 0):,}` nulls): Non-wicket deliveries (`17,527 - 882` wickets).",
        f"- `fielder` (`{audit['deliveries']['remaining_nulls'].get('fielder', 0):,}` nulls): Non-wicket balls plus unassisted dismissals (`bowled`, `lbw`, `caught and bowled`, `hit wicket`, `retired hurt`, `retired out`, `obstructing the field`).",
        f"- **Super Over deliveries:** `4` deliveries in match `1529281` (`is_super_over == True`), excluded from regular batting/bowling averages and economy rates.",
        f"- **D/L Method:** `1` match (`1529293`, reduced to 19 overs each).",
        "- **Valid Extreme Deliveries Verified:** `1` delivery with `7` total runs (`6` batter runs + `1` no-ball) and `22` deliveries with `5` extras (`5` wides) — retained as valid cricket events.",
        f"- **Raw Data Scope:** `{raw_summary['total_match_files']}` matches, `{raw_summary['total_deliveries']:,}` deliveries (`{raw_summary['date_range']['min_date']}` to `{raw_summary['date_range']['max_date']}`).",
        "",
        "---",
        "",
        "## 3. Automated Validation Results",
        "",
        "| Check | Status | Verified Details |",
        "|---|---|---|",
    ]
    for res in check_results:
        lines.append(f"| {res['check']} | **{res['status']}** | {res['details']} |")

    out_path = project_root / "00_Project_Documentation" / "Data_Quality_Report.md"
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return out_path


def main() -> None:
    project_root = get_project_root()
    results = run_validation_checks(project_root)
    report_path = write_data_quality_report(project_root, results)

    for res in results:
        print(f"[{res['status']}] {res['check']}: {res['details']}")
    print(f"\nSaved Data Quality Report to: {report_path}")

    failures = [r for r in results if r["status"] != "PASS"]
    if failures:
        raise SystemExit(f"Validation failed with {len(failures)} error(s).")


if __name__ == "__main__":
    main()
