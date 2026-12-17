"""Clean and standardize interim IPL match, delivery, and player tables.

Reads from 01_Data/Interim/ and outputs cleaned analytical tables to 01_Data/Processed/:
- matches.csv
- deliveries.csv
And updates:
- 01_Data/Interim/players_registry_clean.csv
- 01_Data/Interim/cleaning_audit_report.json
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

# Historical franchise rebrand mapping (reusable if multi-season data is loaded)
TEAM_NAME_MAP: dict[str, str] = {
    "Delhi Daredevils": "Delhi Capitals",
    "Kings XI Punjab": "Punjab Kings",
    "Royal Challengers Bangalore": "Royal Challengers Bengaluru",
    "Rising Pune Supergiants": "Rising Pune Supergiant",
}

# Venue standardization to consistent "Stadium Name, City" format
VENUE_NAME_MAP: dict[str, str] = {
    "Arun Jaitley Stadium": "Arun Jaitley Stadium, Delhi",
    "Barsapara Cricket Stadium, Guwahati": "Barsapara Cricket Stadium, Guwahati",
    "Bharat Ratna Shri Atal Bihari Vajpayee Ekana Cricket Stadium, Lucknow": "Ekana Cricket Stadium, Lucknow",
    "Eden Gardens, Kolkata": "Eden Gardens, Kolkata",
    "Himachal Pradesh Cricket Association Stadium, Dharamsala": "HPCA Stadium, Dharamsala",
    "M Chinnaswamy Stadium, Bengaluru": "M Chinnaswamy Stadium, Bengaluru",
    "MA Chidambaram Stadium": "MA Chidambaram Stadium, Chennai",
    "Maharaja Yadavindra Singh International Cricket Stadium, New Chandigarh": "Maharaja Yadavindra Singh Stadium, New Chandigarh",
    "Narendra Modi Stadium, Ahmedabad": "Narendra Modi Stadium, Ahmedabad",
    "Rajiv Gandhi International Stadium, Uppal": "Rajiv Gandhi International Stadium, Hyderabad",
    "Sawai Mansingh Stadium, Jaipur": "Sawai Mansingh Stadium, Jaipur",
    "Shaheed Veer Narayan Singh International Stadium, Raipur": "Shaheed Veer Narayan Singh Stadium, Raipur",
    "Wankhede Stadium, Mumbai": "Wankhede Stadium, Mumbai",
}

# Verified Cricsheet registry IDs where the same player appeared under two name strings
PLAYER_ID_TO_CANONICAL_NAME: dict[str, str] = {
    "d7423da1": "Salil Arora",  # Appears as both 'S Arora' and 'Salil Arora'
}


def get_project_root() -> Path:
    """Resolve IPL_Data_Analytics_Project root relative to this script."""
    return Path(__file__).resolve().parents[2]


def assign_match_phase(over_number: int, is_super_over: bool) -> str:
    """Classify delivery into T20 match phase (Powerplay 1-6, Middle 7-15, Death 16-20)."""
    if is_super_over:
        return "Super Over"
    if over_number <= 6:
        return "Powerplay (1-6)"
    if over_number <= 15:
        return "Middle (7-15)"
    return "Death (16-20)"


def classify_win_type(row: pd.Series) -> str:
    """Categorize match result as Defending, Chasing, Super Over Tie, or No Result."""
    if row["outcome_result"] == "no result":
        return "No Result"
    if row["outcome_result"] == "tie":
        return "Super Over (Tie)"
    if pd.notna(row["win_by_runs"]):
        return "Defending (Runs)"
    if pd.notna(row["win_by_wickets"]):
        return "Chasing (Wickets)"
    return "Other"


def standardize_player_column(
    df: pd.DataFrame,
    name_col: str,
    id_col: str,
) -> int:
    """Standardize player names using verified registry IDs; return count of modified cells."""
    changes = 0
    for pid, canonical_name in PLAYER_ID_TO_CANONICAL_NAME.items():
        mask = (df[id_col] == pid) & (df[name_col] != canonical_name)
        count = int(mask.sum())
        if count > 0:
            df.loc[mask, name_col] = canonical_name
            changes += count
    return changes


def clean_matches(matches_df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Clean and standardize matches table."""
    df = matches_df.copy()
    initial_rows = len(df)

    # Strip whitespace on string columns
    str_cols = df.select_dtypes(include="object").columns
    for col in str_cols:
        df[col] = df[col].apply(lambda x: x.strip() if isinstance(x, str) else x)

    # Duplicate check
    duplicate_matches = int(df.duplicated(subset=["match_id"]).sum())
    if duplicate_matches > 0:
        df = df.drop_duplicates(subset=["match_id"], keep="first")

    # Standardize team columns
    team_cols = ["team1", "team2", "toss_winner", "winner", "batting_first_team", "batting_second_team"]
    team_replacements = 0
    for col in team_cols:
        before = df[col].copy()
        df[col] = df[col].replace(TEAM_NAME_MAP)
        team_replacements += int((before.fillna("") != df[col].fillna("")).sum())

    # Standardize venues (keep raw venue for traceability)
    df["venue_raw"] = df["venue"]
    df["venue"] = df["venue"].replace(VENUE_NAME_MAP)
    venue_standardized_rows = int((df["venue_raw"] != df["venue"]).sum())

    # Standardize player_of_match if affected by name variants
    potm_changes = int((df["player_of_match"] == "S Arora").sum())
    df["player_of_match"] = df["player_of_match"].replace({"S Arora": "Salil Arora"})

    # Null & type formatting
    df["match_date"] = pd.to_datetime(df["match_date"], format="%Y-%m-%d")
    df["match_month"] = df["match_date"].dt.month_name()
    df["season"] = df["season"].astype(str)
    df["match_number"] = df["match_number"].astype("Int64")
    df["win_by_runs"] = df["win_by_runs"].astype("Int64")
    df["win_by_wickets"] = df["win_by_wickets"].astype("Int64")
    df["first_innings_runs"] = df["first_innings_runs"].astype("Int64")
    df["first_innings_wickets"] = df["first_innings_wickets"].astype("Int64")
    df["second_innings_runs"] = df["second_innings_runs"].astype("Int64")
    df["second_innings_wickets"] = df["second_innings_wickets"].astype("Int64")
    df["outcome_method"] = df["outcome_method"].fillna("Standard")

    # Derived flags
    df["is_playoff"] = df["stage"] != "League"
    df["win_type"] = df.apply(classify_win_type, axis=1)
    df["toss_winner_won_match"] = df["toss_winner"].notna() & (df["toss_winner"] == df["winner"])

    # Sort chronologically and add tournament match sequence
    df = df.sort_values(["match_date", "match_id"]).reset_index(drop=True)
    df["match_date"] = df["match_date"].dt.strftime("%Y-%m-%d")

    audit = {
        "initial_rows": initial_rows,
        "final_rows": len(df),
        "duplicates_removed": duplicate_matches,
        "team_name_standardizations": team_replacements,
        "venue_rows_standardized": venue_standardized_rows,
        "potm_name_standardizations": potm_changes,
        "remaining_nulls": {k: int(v) for k, v in df.isna().sum().items() if v > 0},
    }
    return df, audit


def clean_deliveries(deliveries_df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Clean and enrich ball-by-ball deliveries table."""
    df = deliveries_df.copy()
    initial_rows = len(df)

    # Strip whitespace
    str_cols = df.select_dtypes(include="object").columns
    for col in str_cols:
        df[col] = df[col].apply(lambda x: x.strip() if isinstance(x, str) else x)

    # Check exact & key duplicates
    key_cols = ["match_id", "innings_number", "over_index", "ball_in_over"]
    duplicate_deliveries = int(df.duplicated(subset=key_cols).sum())
    if duplicate_deliveries > 0:
        df = df.drop_duplicates(subset=key_cols, keep="first")

    # Standardize team names
    team_replacements = 0
    for col in ["batting_team", "bowling_team"]:
        before = df[col].copy()
        df[col] = df[col].replace(TEAM_NAME_MAP)
        team_replacements += int((before != df[col]).sum())

    # Standardize player names using verified registry IDs
    player_changes = 0
    player_changes += standardize_player_column(df, "batter", "batter_id")
    player_changes += standardize_player_column(df, "bowler", "bowler_id")
    player_changes += standardize_player_column(df, "non_striker", "non_striker_id")
    player_changes += standardize_player_column(df, "player_dismissed", "player_dismissed_id")
    fielder_changes = int((df["fielder"] == "S Arora").sum())
    df["fielder"] = df["fielder"].replace({"S Arora": "Salil Arora"})
    player_changes += fielder_changes

    # Ensure integer types on run/extra counts
    int_cols = [
        "match_id", "innings_number", "over_index", "over_number", "ball_in_over",
        "batter_runs", "extras_runs", "total_runs",
        "wides", "noballs", "byes", "legbyes", "penalty",
    ]
    for col in int_cols:
        df[col] = df[col].astype(int)

    # Deterministic unique delivery identifier
    df["delivery_id"] = (
        df["match_id"].astype(str)
        + "_"
        + df["innings_number"].astype(str)
        + "_"
        + df["over_number"].astype(str).str.zfill(2)
        + "_"
        + df["ball_in_over"].astype(str).str.zfill(2)
    )

    # Cricket-accurate delivery flags
    df["match_phase"] = [
        assign_match_phase(ov, so)
        for ov, so in zip(df["over_number"], df["is_super_over"])
    ]
    df["is_four"] = df["batter_runs"] == 4
    df["is_six"] = df["batter_runs"] == 6
    df["bowler_runs_conceded"] = df["batter_runs"] + df["wides"] + df["noballs"]
    df["is_dot_ball"] = df["is_legal_delivery"] & (df["total_runs"] == 0)

    # Reorder delivery_id to front
    cols = ["delivery_id"] + [c for c in df.columns if c != "delivery_id"]
    df = df[cols]

    audit = {
        "initial_rows": initial_rows,
        "final_rows": len(df),
        "duplicates_removed": duplicate_deliveries,
        "team_name_standardizations": team_replacements,
        "player_name_standardizations": player_changes,
        "remaining_nulls": {k: int(v) for k, v in df.isna().sum().items() if v > 0},
    }
    return df, audit


def clean_players_registry(players_df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Build deduplicated player-team registry with canonical player names."""
    df = players_df.copy()
    initial_rows = len(df)
    df["team"] = df["team"].replace(TEAM_NAME_MAP)
    changes = standardize_player_column(df, "player_name", "player_id")

    unique_players = (
        df.groupby(["player_id", "player_name"], as_index=False)
        .agg(
            teams=("team", lambda s: " | ".join(sorted(set(s)))),
            matches_in_squad=("match_id", "nunique"),
        )
        .sort_values(["player_name", "player_id"])
        .reset_index(drop=True)
    )

    audit = {
        "initial_player_match_rows": initial_rows,
        "unique_players": len(unique_players),
        "unique_player_ids": int(unique_players["player_id"].nunique()),
        "unique_player_names": int(unique_players["player_name"].nunique()),
        "player_name_standardizations": changes,
    }
    return unique_players, audit


def main() -> None:
    project_root = get_project_root()
    interim_dir = project_root / "01_Data" / "Interim"
    processed_dir = project_root / "01_Data" / "Processed"
    processed_dir.mkdir(parents=True, exist_ok=True)

    matches_raw = pd.read_csv(interim_dir / "matches_interim.csv")
    deliveries_raw = pd.read_csv(interim_dir / "deliveries_interim.csv")
    players_raw = pd.read_csv(interim_dir / "players_registry_interim.csv")

    matches_clean, matches_audit = clean_matches(matches_raw)
    deliveries_clean, deliveries_audit = clean_deliveries(deliveries_raw)
    players_clean, players_audit = clean_players_registry(players_raw)

    matches_out = processed_dir / "matches.csv"
    deliveries_out = processed_dir / "deliveries.csv"
    players_out = interim_dir / "players_registry_clean.csv"
    audit_out = interim_dir / "cleaning_audit_report.json"

    matches_clean.to_csv(matches_out, index=False)
    deliveries_clean.to_csv(deliveries_out, index=False)
    players_clean.to_csv(players_out, index=False)

    audit_report = {
        "matches": matches_audit,
        "deliveries": deliveries_audit,
        "players_registry": players_audit,
    }
    audit_out.write_text(json.dumps(audit_report, indent=2), encoding="utf-8")

    print("Data cleaning completed:")
    print(f"  - {matches_out}: {len(matches_clean):,} rows x {matches_clean.shape[1]} cols")
    print(f"  - {deliveries_out}: {len(deliveries_clean):,} rows x {deliveries_clean.shape[1]} cols")
    print(f"  - {players_out}: {len(players_clean):,} unique players")
    print(f"  - Cleaning audit saved to: {audit_out}")


if __name__ == "__main__":
    main()
