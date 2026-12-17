"""Compute cricket-accurate batting, bowling, phase, and team performance tables.

Reads cleaned datasets from 01_Data/Processed/ (matches.csv, deliveries.csv)
and 01_Data/Interim/players_registry_clean.csv, and writes:
- 01_Data/Processed/player_performance.csv
- 01_Data/Processed/team_performance.csv

All career/season batting and bowling rates strictly isolate regular innings
(is_super_over == False) and follow official cricket scorecard rules.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

PHASE_PREFIX_MAP = {
    "Powerplay (1-6)": "pp",
    "Middle (7-15)": "mid",
    "Death (16-20)": "death",
}


def get_project_root() -> Path:
    """Resolve IPL_Data_Analytics_Project root relative to this script."""
    return Path(__file__).resolve().parents[2]


def format_overs_display(legal_balls: int) -> str:
    """Format legal balls in cricket O.B notation (e.g., 14 balls -> '2.2')."""
    if legal_balls <= 0:
        return "0.0"
    completed_overs = legal_balls // 6
    remaining_balls = legal_balls % 6
    return f"{completed_overs}.{remaining_balls}"


def safe_divide(numerator: float, denominator: float, scale: float = 1.0) -> float:
    """Divide numerator by denominator * scale; return NaN if denominator <= 0."""
    if pd.isna(denominator) or denominator <= 0:
        return float("nan")
    return round(float(numerator) / float(denominator) * scale, 2)


def compute_batting_stats(deliveries_reg: pd.DataFrame) -> pd.DataFrame:
    """Compute overall and phase-wise batting statistics on regular innings."""
    df = deliveries_reg.copy()
    # Batters face every delivery except wides (no-balls count as balls faced)
    df["is_ball_faced"] = ~df["is_wide"].astype(bool)

    # All innings appearances (batter, non_striker, or dismissed player)
    app_batter = df[["match_id", "innings_number", "batter_id", "batter"]].rename(
        columns={"batter_id": "player_id", "batter": "player_name"}
    )
    app_ns = df[["match_id", "innings_number", "non_striker_id", "non_striker"]].rename(
        columns={"non_striker_id": "player_id", "non_striker": "player_name"}
    )
    app_out = df[df["player_dismissed_id"].notna()][
        ["match_id", "innings_number", "player_dismissed_id", "player_dismissed"]
    ].rename(columns={"player_dismissed_id": "player_id", "player_dismissed": "player_name"})

    appearances = pd.concat([app_batter, app_ns, app_out], ignore_index=True).drop_duplicates()
    innings_counts = (
        appearances.groupby(["player_id", "player_name"], as_index=False)
        .agg(batting_innings=("match_id", "count"))
    )

    # Runs per innings for HS, 50s, 100s
    innings_runs = (
        df.groupby(["batter_id", "match_id", "innings_number"], as_index=False)["batter_runs"]
        .sum()
        .rename(columns={"batter_id": "player_id", "batter_runs": "innings_runs"})
    )
    # Include 0-run innings where batter only stood at non-striker end
    all_inn_runs = appearances.merge(innings_runs, on=["player_id", "match_id", "innings_number"], how="left")
    all_inn_runs["innings_runs"] = all_inn_runs["innings_runs"].fillna(0).astype(int)

    milestone_stats = (
        all_inn_runs.groupby("player_id", as_index=False)
        .agg(
            highest_score=("innings_runs", "max"),
            fifties=("innings_runs", lambda s: int(((s >= 50) & (s < 100)).sum())),
            hundreds=("innings_runs", lambda s: int((s >= 100).sum())),
        )
    )

    # Dismissals: exclude 'retired hurt' per official cricket scoring rules
    dismissal_rows = df[
        df["player_dismissed_id"].notna() & (df["wicket_kind"] != "retired hurt")
    ]
    dismissal_counts = (
        dismissal_rows.groupby("player_dismissed_id", as_index=False)
        .agg(dismissals=("delivery_id", "count"))
        .rename(columns={"player_dismissed_id": "player_id"})
    )

    # Ball-by-ball batting aggregates
    bat_agg = (
        df.groupby("batter_id", as_index=False)
        .agg(
            runs_scored=("batter_runs", "sum"),
            balls_faced=("is_ball_faced", "sum"),
            fours=("is_four", "sum"),
            sixes=("is_six", "sum"),
        )
        .rename(columns={"batter_id": "player_id"})
    )

    batting = innings_counts.merge(bat_agg, on="player_id", how="left")
    batting = batting.merge(dismissal_counts, on="player_id", how="left")
    batting = batting.merge(milestone_stats, on="player_id", how="left")

    for col in ["runs_scored", "balls_faced", "fours", "sixes", "dismissals", "highest_score", "fifties", "hundreds"]:
        batting[col] = batting[col].fillna(0).astype(int)

    batting["not_outs"] = (batting["batting_innings"] - batting["dismissals"]).clip(lower=0)
    batting["boundary_runs"] = batting["fours"] * 4 + batting["sixes"] * 6
    batting["batting_average"] = [
        safe_divide(r, d) for r, d in zip(batting["runs_scored"], batting["dismissals"])
    ]
    batting["batting_strike_rate"] = [
        safe_divide(r, b, 100.0) for r, b in zip(batting["runs_scored"], batting["balls_faced"])
    ]
    batting["boundary_pct"] = [
        safe_divide(br, r, 100.0) for br, r in zip(batting["boundary_runs"], batting["runs_scored"])
    ]

    # Phase-wise batting metrics
    for phase_label, prefix in PHASE_PREFIX_MAP.items():
        phase_df = df[df["match_phase"] == phase_label]
        p_agg = (
            phase_df.groupby("batter_id", as_index=False)
            .agg(
                **{
                    f"{prefix}_runs": ("batter_runs", "sum"),
                    f"{prefix}_balls": ("is_ball_faced", "sum"),
                    f"{prefix}_fours": ("is_four", "sum"),
                    f"{prefix}_sixes": ("is_six", "sum"),
                }
            )
            .rename(columns={"batter_id": "player_id"})
        )
        batting = batting.merge(p_agg, on="player_id", how="left")
        for c in [f"{prefix}_runs", f"{prefix}_balls", f"{prefix}_fours", f"{prefix}_sixes"]:
            batting[c] = batting[c].fillna(0).astype(int)
        batting[f"{prefix}_strike_rate"] = [
            safe_divide(r, b, 100.0)
            for r, b in zip(batting[f"{prefix}_runs"], batting[f"{prefix}_balls"])
        ]
        b_runs = batting[f"{prefix}_fours"] * 4 + batting[f"{prefix}_sixes"] * 6
        batting[f"{prefix}_boundary_pct"] = [
            safe_divide(br, r, 100.0) for br, r in zip(b_runs, batting[f"{prefix}_runs"])
        ]
        batting = batting.drop(columns=[f"{prefix}_fours", f"{prefix}_sixes"])

    return batting


def compute_bowling_stats(deliveries_reg: pd.DataFrame) -> pd.DataFrame:
    """Compute overall and phase-wise bowling statistics on regular innings."""
    df = deliveries_reg.copy()

    bowl_innings = (
        df[["bowler_id", "match_id", "innings_number"]]
        .drop_duplicates()
        .groupby("bowler_id", as_index=False)
        .agg(bowling_innings=("match_id", "count"))
        .rename(columns={"bowler_id": "player_id"})
    )

    bowl_agg = (
        df.groupby("bowler_id", as_index=False)
        .agg(
            legal_balls_bowled=("is_legal_delivery", "sum"),
            runs_conceded=("bowler_runs_conceded", "sum"),
            wickets_taken=("is_bowler_wicket", "sum"),
            dot_balls_bowled=("is_dot_ball", "sum"),
            fours_conceded=("is_four", "sum"),
            sixes_conceded=("is_six", "sum"),
            wides_bowled=("is_wide", "sum"),
            noballs_bowled=("is_noball", "sum"),
        )
        .rename(columns={"bowler_id": "player_id"})
    )

    bowling = bowl_innings.merge(bowl_agg, on="player_id", how="left")
    int_cols = [
        "bowling_innings", "legal_balls_bowled", "runs_conceded", "wickets_taken",
        "dot_balls_bowled", "fours_conceded", "sixes_conceded", "wides_bowled", "noballs_bowled",
    ]
    for col in int_cols:
        bowling[col] = bowling[col].fillna(0).astype(int)

    bowling["overs_bowled_display"] = [
        format_overs_display(lb) for lb in bowling["legal_balls_bowled"]
    ]
    bowling["overs_decimal"] = [
        round(lb / 6.0, 2) if lb > 0 else 0.0 for lb in bowling["legal_balls_bowled"]
    ]
    bowling["economy_rate"] = [
        safe_divide(rc, lb / 6.0)
        for rc, lb in zip(bowling["runs_conceded"], bowling["legal_balls_bowled"])
    ]
    bowling["bowling_average"] = [
        safe_divide(rc, wk)
        for rc, wk in zip(bowling["runs_conceded"], bowling["wickets_taken"])
    ]
    bowling["bowling_strike_rate"] = [
        safe_divide(lb, wk)
        for lb, wk in zip(bowling["legal_balls_bowled"], bowling["wickets_taken"])
    ]
    bowling["dot_ball_pct"] = [
        safe_divide(db, lb, 100.0)
        for db, lb in zip(bowling["dot_balls_bowled"], bowling["legal_balls_bowled"])
    ]

    # Phase-wise bowling metrics
    for phase_label, prefix in PHASE_PREFIX_MAP.items():
        phase_df = df[df["match_phase"] == phase_label]
        p_agg = (
            phase_df.groupby("bowler_id", as_index=False)
            .agg(
                **{
                    f"{prefix}_legal_balls": ("is_legal_delivery", "sum"),
                    f"{prefix}_runs_conceded": ("bowler_runs_conceded", "sum"),
                    f"{prefix}_wickets": ("is_bowler_wicket", "sum"),
                }
            )
            .rename(columns={"bowler_id": "player_id"})
        )
        bowling = bowling.merge(p_agg, on="player_id", how="left")
        for c in [f"{prefix}_legal_balls", f"{prefix}_runs_conceded", f"{prefix}_wickets"]:
            bowling[c] = bowling[c].fillna(0).astype(int)
        bowling[f"{prefix}_economy_rate"] = [
            safe_divide(rc, lb / 6.0)
            for rc, lb in zip(bowling[f"{prefix}_runs_conceded"], bowling[f"{prefix}_legal_balls"])
        ]

    return bowling


def compute_fielding_and_awards(
    deliveries_reg: pd.DataFrame,
    matches_df: pd.DataFrame,
    players_reg: pd.DataFrame,
) -> pd.DataFrame:
    """Compute catches, run_outs, stumpings, and Player of the Match award counts."""
    name_to_id = dict(zip(players_reg["player_name"], players_reg["player_id"]))

    field_df = deliveries_reg[deliveries_reg["fielder"].notna()].copy()
    field_df["fielder_id"] = field_df["fielder"].map(name_to_id)

    catches = field_df[field_df["wicket_kind"] == "caught"].groupby("fielder_id").size()
    run_outs = field_df[field_df["wicket_kind"] == "run out"].groupby("fielder_id").size()
    stumpings = field_df[field_df["wicket_kind"] == "stumped"].groupby("fielder_id").size()

    potm_df = matches_df[matches_df["player_of_match"].notna()].copy()
    potm_df["player_id"] = potm_df["player_of_match"].map(name_to_id)
    potm = potm_df.groupby("player_id").size()

    summary = pd.DataFrame({"player_id": players_reg["player_id"]})
    summary["catches"] = summary["player_id"].map(catches).fillna(0).astype(int)
    summary["run_outs"] = summary["player_id"].map(run_outs).fillna(0).astype(int)
    summary["stumpings"] = summary["player_id"].map(stumpings).fillna(0).astype(int)
    summary["player_of_match_awards"] = summary["player_id"].map(potm).fillna(0).astype(int)
    return summary


def build_player_performance(
    matches_df: pd.DataFrame,
    deliveries_df: pd.DataFrame,
    players_reg: pd.DataFrame,
) -> pd.DataFrame:
    """Combine registry, batting, bowling, and fielding metrics into player_performance."""
    deliveries_reg = deliveries_df[~deliveries_df["is_super_over"].astype(bool)].copy()

    batting = compute_batting_stats(deliveries_reg)
    bowling = compute_bowling_stats(deliveries_reg)
    fielding = compute_fielding_and_awards(deliveries_reg, matches_df, players_reg)

    df = players_reg.merge(
        batting.drop(columns=["player_name"]), on="player_id", how="left"
    )
    df = df.merge(bowling, on="player_id", how="left")
    df = df.merge(fielding, on="player_id", how="left")

    # Fill integer count columns for players who only batted or only bowled
    zero_fill_int_cols = [
        "batting_innings", "not_outs", "dismissals", "runs_scored", "balls_faced",
        "highest_score", "fours", "sixes", "boundary_runs", "fifties", "hundreds",
        "pp_runs", "pp_balls", "mid_runs", "mid_balls", "death_runs", "death_balls",
        "bowling_innings", "legal_balls_bowled", "runs_conceded", "wickets_taken",
        "dot_balls_bowled", "fours_conceded", "sixes_conceded", "wides_bowled", "noballs_bowled",
        "pp_legal_balls", "pp_runs_conceded", "pp_wickets",
        "mid_legal_balls", "mid_runs_conceded", "mid_wickets",
        "death_legal_balls", "death_runs_conceded", "death_wickets",
        "catches", "run_outs", "stumpings", "player_of_match_awards",
    ]
    for col in zero_fill_int_cols:
        df[col] = df[col].fillna(0).astype(int)

    df["overs_bowled_display"] = df["overs_bowled_display"].fillna("0.0")
    df["overs_decimal"] = df["overs_decimal"].fillna(0.0)

    df = df.sort_values(
        ["runs_scored", "wickets_taken", "player_name"],
        ascending=[False, False, True],
    ).reset_index(drop=True)
    return df


def build_team_performance(
    matches_df: pd.DataFrame,
    deliveries_df: pd.DataFrame,
) -> pd.DataFrame:
    """Build franchise-level performance table across all IPL 2026 matches."""
    deliveries_reg = deliveries_df[~deliveries_df["is_super_over"].astype(bool)].copy()
    teams = sorted(set(matches_df["team1"]).union(set(matches_df["team2"])))

    rows: list[dict] = []
    for team in teams:
        t_matches = matches_df[(matches_df["team1"] == team) | (matches_df["team2"] == team)]
        matches_played = len(t_matches)
        no_results = int((t_matches["outcome_result"] == "no result").sum())
        decisive = matches_played - no_results
        matches_won = int((t_matches["winner"] == team).sum())
        matches_lost = decisive - matches_won

        super_over_wins = int(
            ((t_matches["outcome_result"] == "tie") & (t_matches["winner"] == team)).sum()
        )
        super_over_losses = int(
            ((t_matches["outcome_result"] == "tie") & (t_matches["winner"].notna()) & (t_matches["winner"] != team)).sum()
        )

        toss_wins = int((t_matches["toss_winner"] == team).sum())
        toss_bat = int(((t_matches["toss_winner"] == team) & (t_matches["toss_decision"] == "bat")).sum())
        toss_field = int(((t_matches["toss_winner"] == team) & (t_matches["toss_decision"] == "field")).sum())
        toss_and_match_wins = int(
            ((t_matches["toss_winner"] == team) & (t_matches["winner"] == team)).sum()
        )

        # Batting first (defending) vs chasing (excluding No Result)
        decisive_df = t_matches[t_matches["outcome_result"] != "no result"]
        bat_first_df = decisive_df[decisive_df["batting_first_team"] == team]
        chasing_df = decisive_df[decisive_df["batting_second_team"] == team]

        defending_wins = int((bat_first_df["winner"] == team).sum())
        chasing_wins = int((chasing_df["winner"] == team).sum())

        # Exclude No Result match when computing average 1st innings score
        avg_1st_inn = (
            round(float(bat_first_df["first_innings_runs"].mean()), 2)
            if len(bat_first_df) > 0
            else float("nan")
        )

        # Regular innings delivery totals
        t_bat_del = deliveries_reg[deliveries_reg["batting_team"] == team]
        t_bowl_del = deliveries_reg[deliveries_reg["bowling_team"] == team]

        rows.append(
            {
                "team": team,
                "matches_played": matches_played,
                "decisive_matches": decisive,
                "matches_won": matches_won,
                "matches_lost": matches_lost,
                "no_results": no_results,
                "super_over_wins": super_over_wins,
                "super_over_losses": super_over_losses,
                "win_pct": safe_divide(matches_won, decisive, 100.0),
                "toss_wins": toss_wins,
                "toss_win_pct": safe_divide(toss_wins, matches_played, 100.0),
                "toss_bat_count": toss_bat,
                "toss_field_count": toss_field,
                "toss_winner_match_wins": toss_and_match_wins,
                "toss_win_match_win_pct": safe_divide(toss_and_match_wins, toss_wins, 100.0),
                "batting_first_matches": len(bat_first_df),
                "defending_wins": defending_wins,
                "defending_win_pct": safe_divide(defending_wins, len(bat_first_df), 100.0),
                "chasing_matches": len(chasing_df),
                "chasing_wins": chasing_wins,
                "chasing_win_pct": safe_divide(chasing_wins, len(chasing_df), 100.0),
                "total_runs_scored": int(t_bat_del["total_runs"].sum()),
                "total_wickets_lost": int(t_bat_del["is_wicket"].sum()),
                "avg_first_innings_score": avg_1st_inn,
                "total_runs_conceded": int(t_bowl_del["total_runs"].sum()),
                "total_wickets_taken": int(t_bowl_del["is_bowler_wicket"].sum()),
            }
        )

    team_df = pd.DataFrame(rows).sort_values(
        ["matches_won", "win_pct", "total_runs_scored"],
        ascending=[False, False, False],
    ).reset_index(drop=True)
    return team_df


def main() -> None:
    project_root = get_project_root()
    processed_dir = project_root / "01_Data" / "Processed"
    interim_dir = project_root / "01_Data" / "Interim"

    matches_df = pd.read_csv(processed_dir / "matches.csv")
    deliveries_df = pd.read_csv(processed_dir / "deliveries.csv")
    players_reg = pd.read_csv(interim_dir / "players_registry_clean.csv")

    player_perf = build_player_performance(matches_df, deliveries_df, players_reg)
    team_perf = build_team_performance(matches_df, deliveries_df)

    player_out = processed_dir / "player_performance.csv"
    team_out = processed_dir / "team_performance.csv"

    player_perf.to_csv(player_out, index=False)
    team_perf.to_csv(team_out, index=False)

    print(f"Generated {player_out.name}: {len(player_perf):,} players x {player_perf.shape[1]} cols")
    print(f"Generated {team_out.name}: {len(team_perf):,} teams x {team_perf.shape[1]} cols")
    print("\nTop 5 Run Scorers (IPL 2026 regular innings):")
    print(
        player_perf[
            ["player_name", "teams", "batting_innings", "runs_scored", "balls_faced", "batting_average", "batting_strike_rate"]
        ].head(5).to_string(index=False)
    )
    print("\nTop 5 Wicket Takers (IPL 2026 regular innings):")
    print(
        player_perf.sort_values(["wickets_taken", "economy_rate"], ascending=[False, True])[
            ["player_name", "teams", "bowling_innings", "overs_bowled_display", "runs_conceded", "wickets_taken", "economy_rate"]
        ].head(5).to_string(index=False)
    )
    print("\nTeam Standings Summary (IPL 2026):")
    print(
        team_perf[
            ["team", "matches_played", "matches_won", "matches_lost", "no_results", "win_pct", "avg_first_innings_score"]
        ].to_string(index=False)
    )


if __name__ == "__main__":
    main()
