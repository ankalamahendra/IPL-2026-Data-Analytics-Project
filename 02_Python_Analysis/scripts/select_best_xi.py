"""Generate verified player role metadata and select the Best IPL 2026 Playing XI.

Creates:
- 01_Data/Metadata/player_roles.csv (202 players; verified vs. inferred vs. unknown)
- 01_Data/Processed/best_playing_xi.csv (11-player balanced squad for Power BI Page 5)
- 01_Data/Interim/best_xi_candidates_summary.json (ranked candidates & runners-up)

Selection avoids single-metric bias (total runs or wickets alone) by using
normalized multi-metric composite scoring with configurable thresholds and weights.
"""

from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

# Verified bowling styles from official IPL / public cricket profiles
VERIFIED_PACE_BOWLERS = frozenset(
    {
        "K Rabada", "B Kumar", "JC Archer", "A Kamboj", "E Malinga",
        "Mohammed Siraj", "Rasikh Salam", "Kartik Tyagi", "JO Holder",
        "Prince Yadav", "M Prasidh Krishna", "JR Hazlewood", "Brijesh Sharma",
        "N Burger", "Arshdeep Singh", "L Ngidi", "Mohammed Shami", "VG Arora",
        "M Jansen", "Vijaykumar Vyshak", "PJ Cummins", "Mukesh Kumar",
        "T Natarajan", "XC Bartlett", "JJ Bumrah", "C Bosch", "SN Thakur",
        "PP Hinge", "MA Starc", "KK Ahmed", "Mukesh Choudhary", "Sakib Hussain",
        "Akash Deep", "J Overton", "Nithish Kumar Reddy", "C Green", "HH Pandya",
        "MP Stoinis",
    }
)

VERIFIED_SPIN_BOWLERS = frozenset(
    {
        "Rashid Khan", "SP Narine", "Noor Ahmad", "YS Chahal", "CV Varun",
        "Kuldeep Yadav", "Suyash Sharma", "AM Ghazanfar", "Ravi Bishnoi",
        "AJ Hosein", "DS Rathi", "Yash Raj Punja", "Shivang Kumar",
        "KH Pandya", "AR Patel", "RA Jadeja", "Washington Sundar",
        "Abhishek Sharma", "R Parag",
    }
)


@dataclass(frozen=True)
class SelectionConfig:
    """Configurable minimum sample sizes and composite scoring weights."""

    min_bat_balls: int = 150
    min_bat_innings: int = 8
    min_bowl_balls: int = 180  # 30 overs for specialist bowlers
    min_bowl_wickets: int = 10
    min_ar_bat_balls: int = 80
    min_ar_bowl_balls: int = 120  # 20 overs for all-rounders

    # Batter weights (sum = 1.0)
    w_bat_avg: float = 0.25
    w_bat_sr: float = 0.25
    w_bat_runs: float = 0.20
    w_bat_consistency: float = 0.15
    w_bat_phase_sr: float = 0.15

    # Bowler weights (sum = 1.0)
    w_bowl_wkts: float = 0.25
    w_bowl_econ: float = 0.25
    w_bowl_sr: float = 0.20
    w_bowl_avg: float = 0.15
    w_bowl_dots: float = 0.15

    # All-rounder weights (sum = 1.0)
    w_ar_runs: float = 0.20
    w_ar_bat_avg: float = 0.15
    w_ar_bat_sr: float = 0.15
    w_ar_wkts: float = 0.20
    w_ar_econ: float = 0.15
    w_ar_bowl_sr: float = 0.15


def get_project_root() -> Path:
    return Path(__file__).resolve().parents[2]


def min_max_norm(series: pd.Series, invert: bool = False) -> pd.Series:
    """Normalize series to [0, 1] across candidate pool; invert=True when lower is better."""
    s = series.astype(float)
    s_min, s_max = s.min(), s.max()
    if pd.isna(s_min) or pd.isna(s_max) or s_max == s_min:
        return pd.Series(0.5, index=s.index)
    normed = (s - s_min) / (s_max - s_min)
    return 1.0 - normed if invert else normed


def enrich_player_metrics(
    player_perf: pd.DataFrame, deliveries_reg: pd.DataFrame
) -> pd.DataFrame:
    """Add observed batting entry position and 30+ knock consistency to player metrics."""
    b_entry = (
        deliveries_reg.groupby(["match_id", "innings_number", "batter_id"], as_index=False)[
            "over_number"
        ]
        .min()
        .rename(columns={"batter_id": "player_id", "over_number": "ov_bat"})
    )
    ns_entry = (
        deliveries_reg.groupby(["match_id", "innings_number", "non_striker_id"], as_index=False)[
            "over_number"
        ]
        .min()
        .rename(columns={"non_striker_id": "player_id", "over_number": "ov_ns"})
    )
    entry = b_entry.merge(ns_entry, on=["match_id", "innings_number", "player_id"], how="outer")
    entry["entry_over"] = entry[["ov_bat", "ov_ns"]].min(axis=1)
    entry["is_opener_inn"] = entry["entry_over"] == 1

    pos_stats = entry.groupby("player_id", as_index=False).agg(
        avg_entry_over=("entry_over", "mean"),
        opener_pct=("is_opener_inn", "mean"),
    )

    inn_runs = (
        deliveries_reg.groupby(["batter_id", "match_id", "innings_number"], as_index=False)[
            "batter_runs"
        ]
        .sum()
    )
    cons = (
        inn_runs.groupby("batter_id", as_index=False)
        .agg(knocks_30_plus=("batter_runs", lambda s: int((s >= 30).sum())))
        .rename(columns={"batter_id": "player_id"})
    )

    df = player_perf.merge(pos_stats, on="player_id", how="left").merge(
        cons, on="player_id", how="left"
    )
    df["knocks_30_plus"] = df["knocks_30_plus"].fillna(0).astype(int)
    df["pct_30_plus"] = np.where(
        df["batting_innings"] > 0,
        (df["knocks_30_plus"] / df["batting_innings"] * 100).round(2),
        0.0,
    )
    df["opener_pct"] = df["opener_pct"].fillna(0.0).round(3)
    df["avg_entry_over"] = df["avg_entry_over"].round(2)
    return df


def build_player_roles_table(df: pd.DataFrame, cfg: SelectionConfig) -> pd.DataFrame:
    """Create transparent player role metadata flagging Verified vs. Inferred vs. Unknown."""
    rows: list[dict] = []
    for _, r in df.iterrows():
        name = r["player_name"]
        stumped = int(r["stumpings"])
        balls_f = int(r["balls_faced"])
        balls_b = int(r["legal_balls_bowled"])
        opener_pct = float(r["opener_pct"])

        if r["batting_innings"] == 0:
            bat_slot = "Did Not Bat"
        elif opener_pct >= 0.5:
            bat_slot = "Opener"
        else:
            bat_slot = "Middle Order"

        is_wk_verified = stumped > 0

        if name in VERIFIED_PACE_BOWLERS:
            bowl_style = "Pace"
            style_verified = True
        elif name in VERIFIED_SPIN_BOWLERS:
            bowl_style = "Spin"
            style_verified = True
        elif balls_b == 0:
            bowl_style = "None"
            style_verified = True
        else:
            bowl_style = "Unknown"
            style_verified = False

        # Assign primary squad role transparently
        if balls_f >= cfg.min_ar_bat_balls and balls_b >= cfg.min_ar_bowl_balls:
            role = "All-Rounder"
            status = "Verified (Cricsheet + Public Profile)" if style_verified else "Inferred (Data Workload)"
        elif is_wk_verified:
            role = "Wicketkeeper"
            status = "Verified (Cricsheet Stumping)"
        elif balls_b >= 60 and balls_f < cfg.min_ar_bat_balls:
            if bowl_style == "Pace":
                role = "Fast Bowler"
                status = "Verified (Cricsheet + Public Profile)"
            elif bowl_style == "Spin":
                role = "Spin Bowler"
                status = "Verified (Cricsheet + Public Profile)"
            else:
                role = "Bowler (Unverified Style)"
                status = "Inferred (Data Workload)"
        elif balls_f >= 60:
            role = "Opener" if bat_slot == "Opener" else "Middle Order"
            status = "Verified (Cricsheet Batting Slot)"
        else:
            role = "Unknown"
            status = "Unknown (Low Sample Size)"

        rows.append(
            {
                "player_id": r["player_id"],
                "player_name": name,
                "team": r["teams"],
                "observed_batting_slot": bat_slot,
                "avg_entry_over": r["avg_entry_over"],
                "opener_pct": opener_pct,
                "stumping_verified_wk": is_wk_verified,
                "bowling_style": bowl_style,
                "primary_role": role,
                "role_verification_status": status,
            }
        )

    return pd.DataFrame(rows)


def score_candidates(df: pd.DataFrame, roles: pd.DataFrame, cfg: SelectionConfig) -> dict:
    """Score candidates within each role using multi-metric weighted normalization."""
    merged = df.merge(
        roles[["player_id", "observed_batting_slot", "stumping_verified_wk", "bowling_style", "primary_role", "role_verification_status"]],
        on="player_id",
        how="left",
    )

    # 1. Openers (batting slot == Opener, min balls & innings)
    openers = merged[
        (merged["observed_batting_slot"] == "Opener")
        & (merged["balls_faced"] >= cfg.min_bat_balls)
        & (merged["batting_innings"] >= cfg.min_bat_innings)
    ].copy()
    openers["role_score"] = (
        cfg.w_bat_avg * min_max_norm(openers["batting_average"])
        + cfg.w_bat_sr * min_max_norm(openers["batting_strike_rate"])
        + cfg.w_bat_runs * min_max_norm(openers["runs_scored"])
        + cfg.w_bat_consistency * min_max_norm(openers["pct_30_plus"])
        + cfg.w_bat_phase_sr * min_max_norm(openers["pp_strike_rate"])
    ).round(4) * 100

    # 2. Middle-Order Batters (batting slot == Middle Order, exclude primary all-rounders)
    middle = merged[
        (merged["observed_batting_slot"] == "Middle Order")
        & (merged["primary_role"] != "All-Rounder")
        & (merged["balls_faced"] >= cfg.min_bat_balls)
        & (merged["batting_innings"] >= cfg.min_bat_innings)
    ].copy()
    middle["mid_death_sr"] = (
        0.5 * middle["mid_strike_rate"].fillna(0)
        + 0.5 * middle["death_strike_rate"].fillna(middle["mid_strike_rate"].fillna(0))
    )
    middle["role_score"] = (
        cfg.w_bat_avg * min_max_norm(middle["batting_average"])
        + cfg.w_bat_sr * min_max_norm(middle["batting_strike_rate"])
        + cfg.w_bat_runs * min_max_norm(middle["runs_scored"])
        + cfg.w_bat_consistency * min_max_norm(middle["pct_30_plus"])
        + cfg.w_bat_phase_sr * min_max_norm(middle["mid_death_sr"])
    ).round(4) * 100

    # 3. Verified Wicketkeepers (stumping_verified_wk == True, min balls)
    wks = merged[
        (merged["stumping_verified_wk"])
        & (merged["balls_faced"] >= cfg.min_bat_balls)
        & (merged["batting_innings"] >= cfg.min_bat_innings)
    ].copy()
    wks["role_score"] = (
        cfg.w_bat_avg * min_max_norm(wks["batting_average"])
        + cfg.w_bat_sr * min_max_norm(wks["batting_strike_rate"])
        + cfg.w_bat_runs * min_max_norm(wks["runs_scored"])
        + cfg.w_bat_consistency * min_max_norm(wks["pct_30_plus"])
        + 0.15 * min_max_norm(wks["catches"] + 2 * wks["stumpings"])
    ).round(4) * 100

    # 4. All-Rounders (min bat & bowl balls)
    ars = merged[
        (merged["balls_faced"] >= cfg.min_ar_bat_balls)
        & (merged["legal_balls_bowled"] >= cfg.min_ar_bowl_balls)
    ].copy()
    ars["role_score"] = (
        cfg.w_ar_runs * min_max_norm(ars["runs_scored"])
        + cfg.w_ar_bat_avg * min_max_norm(ars["batting_average"])
        + cfg.w_ar_bat_sr * min_max_norm(ars["batting_strike_rate"])
        + cfg.w_ar_wkts * min_max_norm(ars["wickets_taken"])
        + cfg.w_ar_econ * min_max_norm(ars["economy_rate"], invert=True)
        + cfg.w_ar_bowl_sr * min_max_norm(ars["bowling_strike_rate"], invert=True)
    ).round(4) * 100

    # 5. Specialist Fast & Spin Bowlers (jointly normalized on overall bowler pool)
    bowlers = merged[
        (merged["legal_balls_bowled"] >= cfg.min_bowl_balls)
        & (merged["wickets_taken"] >= cfg.min_bowl_wickets)
        & (merged["primary_role"].isin(["Fast Bowler", "Spin Bowler"]))
    ].copy()
    bowlers["role_score"] = (
        cfg.w_bowl_wkts * min_max_norm(bowlers["wickets_taken"])
        + cfg.w_bowl_econ * min_max_norm(bowlers["economy_rate"], invert=True)
        + cfg.w_bowl_sr * min_max_norm(bowlers["bowling_strike_rate"], invert=True)
        + cfg.w_bowl_avg * min_max_norm(bowlers["bowling_average"], invert=True)
        + cfg.w_bowl_dots * min_max_norm(bowlers["dot_ball_pct"])
    ).round(4) * 100

    fast_bowlers = bowlers[bowlers["bowling_style"] == "Pace"].sort_values("role_score", ascending=False)
    spin_bowlers = bowlers[bowlers["bowling_style"] == "Spin"].sort_values("role_score", ascending=False)

    return {
        "openers": openers.sort_values("role_score", ascending=False),
        "middle": middle.sort_values("role_score", ascending=False),
        "wicketkeepers": wks.sort_values("role_score", ascending=False),
        "all_rounders": ars.sort_values("role_score", ascending=False),
        "fast_bowlers": fast_bowlers,
        "spin_bowlers": spin_bowlers,
    }


def assemble_balanced_xi(pools: dict) -> pd.DataFrame:
    """Assemble balanced 11-player squad:
    - 2 Openers
    - 1 Verified Wicketkeeper (in natural slot: Middle Order or Opener)
    - 2 Middle-Order Batters (total 5 core batters incl. WK)
    - 2 All-Rounders (1 Spin + 1 Pace or top 2 overall)
    - 3 Fast Bowlers
    - 1 Specialist Spin Bowler (ensuring >= 6 bowling options total with Spin + Pace variety)
    """
    selected_ids: set[str] = set()
    xi_rows: list[dict] = []

    def add_player(row: pd.Series, xi_role: str, batting_order_hint: float) -> None:
        selected_ids.add(row["player_id"])
        xi_rows.append(
            {
                "player_id": row["player_id"],
                "player_name": row["player_name"],
                "team": row["teams"],
                "xi_role": xi_role,
                "bowling_style": row["bowling_style"],
                "role_verification_status": row["role_verification_status"],
                "composite_score": round(float(row["role_score"]), 2),
                "batting_innings": int(row["batting_innings"]),
                "runs_scored": int(row["runs_scored"]),
                "balls_faced": int(row["balls_faced"]),
                "batting_average": row["batting_average"],
                "batting_strike_rate": row["batting_strike_rate"],
                "pct_30_plus": row["pct_30_plus"],
                "bowling_innings": int(row["bowling_innings"]),
                "overs_bowled_display": row["overs_bowled_display"],
                "wickets_taken": int(row["wickets_taken"]),
                "economy_rate": row["economy_rate"],
                "bowling_strike_rate": row["bowling_strike_rate"],
                "catches": int(row["catches"]),
                "stumpings": int(row["stumpings"]),
                "_sort_order": batting_order_hint,
            }
        )

    # 1. Select top 2 Openers
    for idx, (_, row) in enumerate(pools["openers"].head(2).iterrows(), start=1):
        add_player(row, "Opener", idx)

    # 2. Select top Verified Wicketkeeper matching Middle Order slot (since Openers 1-2 are filled);
    #    fall back to overall verified WK pool if no Middle-Order WK qualifies.
    wk_pool = pools["wicketkeepers"][~pools["wicketkeepers"]["player_id"].isin(selected_ids)]
    mid_wk_pool = wk_pool[wk_pool["observed_batting_slot"] == "Middle Order"]
    best_wk = mid_wk_pool.iloc[0] if not mid_wk_pool.empty else wk_pool.iloc[0]
    add_player(best_wk, "Wicketkeeper / Middle Order", 3 if best_wk["avg_entry_over"] <= 5 else 5)

    # 3. Fill remaining 2 Middle-Order Batters (5 total core batters including WK)
    mid_pool = pools["middle"][~pools["middle"]["player_id"].isin(selected_ids)]
    for idx, (_, row) in enumerate(mid_pool.head(2).iterrows(), start=1):
        slot = 4 if row["avg_entry_over"] <= 7.5 else 5
        add_player(row, "Middle-Order Batter", slot + idx * 0.01)

    # 4. Select top 2 All-Rounders (prioritize best overall; check pace/spin mix)
    ar_pool = pools["all_rounders"][~pools["all_rounders"]["player_id"].isin(selected_ids)]
    selected_ars = ar_pool.head(2)
    spin_ar_count = int((selected_ars["bowling_style"] == "Spin").sum())
    for idx, (_, row) in enumerate(selected_ars.iterrows(), start=6):
        style_tag = "Spin" if row["bowling_style"] == "Spin" else "Pace"
        add_player(row, f"All-Rounder ({style_tag})", idx)

    # 5. Select 4 Specialist Bowlers:
    #    If we already have 1+ Spin All-Rounder, pick 3 Fast Bowlers + 1 Specialist Spinner
    #    (giving 2+ Spin options and 3-4 Pace options); otherwise 2 Fast + 2 Spin.
    fast_quota = 3 if spin_ar_count >= 1 else 2
    spin_quota = 4 - fast_quota

    spin_pool = pools["spin_bowlers"][~pools["spin_bowlers"]["player_id"].isin(selected_ids)]
    for idx, (_, row) in enumerate(spin_pool.head(spin_quota).iterrows(), start=8):
        add_player(row, "Spin Bowler", idx)

    fast_pool = pools["fast_bowlers"][~pools["fast_bowlers"]["player_id"].isin(selected_ids)]
    for idx, (_, row) in enumerate(fast_pool.head(fast_quota).iterrows(), start=8 + spin_quota):
        add_player(row, "Fast Bowler", idx)

    xi_df = pd.DataFrame(xi_rows).sort_values("_sort_order").reset_index(drop=True)
    xi_df["batting_order"] = range(1, len(xi_df) + 1)
    xi_df = xi_df.drop(columns=["_sort_order"])
    cols = ["batting_order"] + [c for c in xi_df.columns if c != "batting_order"]
    return xi_df[cols]


def main() -> None:
    parser = argparse.ArgumentParser(description="Select Best IPL 2026 Playing XI.")
    parser.add_argument("--min-bat-balls", type=int, default=150)
    parser.add_argument("--min-bowl-balls", type=int, default=180)
    parser.add_argument("--min-ar-bat-balls", type=int, default=80)
    parser.add_argument("--min-ar-bowl-balls", type=int, default=120)
    args = parser.parse_args()

    cfg = SelectionConfig(
        min_bat_balls=args.min_bat_balls,
        min_bowl_balls=args.min_bowl_balls,
        min_ar_bat_balls=args.min_ar_bat_balls,
        min_ar_bowl_balls=args.min_ar_bowl_balls,
    )

    root = get_project_root()
    processed_dir = root / "01_Data" / "Processed"
    metadata_dir = root / "01_Data" / "Metadata"
    interim_dir = root / "01_Data" / "Interim"
    metadata_dir.mkdir(parents=True, exist_ok=True)

    deliveries = pd.read_csv(processed_dir / "deliveries.csv")
    player_perf = pd.read_csv(processed_dir / "player_performance.csv")
    reg_deliveries = deliveries[~deliveries["is_super_over"].astype(bool)].copy()

    enriched = enrich_player_metrics(player_perf, reg_deliveries)
    roles_df = build_player_roles_table(enriched, cfg)
    pools = score_candidates(enriched, roles_df, cfg)
    best_xi = assemble_balanced_xi(pools)

    roles_out = metadata_dir / "player_roles.csv"
    xi_out = processed_dir / "best_playing_xi.csv"
    summary_out = interim_dir / "best_xi_candidates_summary.json"

    roles_df.to_csv(roles_out, index=False)
    best_xi.to_csv(xi_out, index=False)

    # Save top 6 candidates per role for transparent comparison
    candidates_summary = {
        "config": cfg.__dict__,
        "role_verification_counts": roles_df["role_verification_status"].value_counts().to_dict(),
        "pools": {
            role_key: pool[
                [
                    "player_name", "teams", "role_score", "runs_scored", "balls_faced",
                    "batting_average", "batting_strike_rate", "pct_30_plus",
                    "overs_bowled_display", "wickets_taken", "economy_rate",
                    "bowling_strike_rate", "dot_ball_pct", "stumpings", "catches",
                ]
            ]
            .head(6)
            .to_dict(orient="records")
            for role_key, pool in pools.items()
        },
        "selected_xi": best_xi.to_dict(orient="records"),
    }
    summary_out.write_text(json.dumps(candidates_summary, indent=2), encoding="utf-8")

    print(f"Saved {roles_out} ({len(roles_df)} players)")
    print("Role verification breakdown:", candidates_summary["role_verification_counts"])
    print(f"\n=== BEST BALANCED IPL 2026 PLAYING XI ({len(best_xi)} Players) ===")
    print(
        best_xi[
            [
                "batting_order", "player_name", "team", "xi_role", "composite_score",
                "runs_scored", "batting_average", "batting_strike_rate",
                "wickets_taken", "economy_rate",
            ]
        ].to_string(index=False)
    )


if __name__ == "__main__":
    main()
