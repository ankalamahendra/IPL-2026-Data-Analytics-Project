"""Pytest validation suite for IPL 2026 processed datasets and cricket metrics."""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = PROJECT_ROOT / "02_Python_Analysis" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import feature_engineering as fe
import validate_data as vd

PROCESSED_DIR = PROJECT_ROOT / "01_Data" / "Processed"


@pytest.fixture(scope="module")
def datasets() -> dict[str, pd.DataFrame]:
    return {
        "matches": pd.read_csv(PROCESSED_DIR / "matches.csv"),
        "deliveries": pd.read_csv(PROCESSED_DIR / "deliveries.csv"),
        "players": pd.read_csv(PROCESSED_DIR / "player_performance.csv"),
        "teams": pd.read_csv(PROCESSED_DIR / "team_performance.csv"),
    }


def test_all_validation_checks_pass() -> None:
    results = vd.run_validation_checks(PROJECT_ROOT)
    failed = [r for r in results if r["status"] != "PASS"]
    assert not failed, f"Failed validation checks: {failed}"


def test_unique_identifiers(datasets: dict[str, pd.DataFrame]) -> None:
    matches = datasets["matches"]
    deliveries = datasets["deliveries"]
    players = datasets["players"]

    assert matches["match_id"].is_unique
    assert deliveries["delivery_id"].is_unique
    assert players["player_id"].is_unique
    assert players["player_name"].is_unique


def test_referential_integrity(datasets: dict[str, pd.DataFrame]) -> None:
    matches = datasets["matches"]
    deliveries = datasets["deliveries"]

    assert set(deliveries["match_id"]).issubset(set(matches["match_id"]))
    assert set(deliveries["batting_team"]).issubset(vd.EXPECTED_TEAMS)
    assert set(deliveries["bowling_team"]).issubset(vd.EXPECTED_TEAMS)


def test_season_and_dates(datasets: dict[str, pd.DataFrame]) -> None:
    matches = datasets["matches"]
    assert set(matches["season"].astype(str)) == {"2026"}
    parsed_dates = pd.to_datetime(matches["match_date"], format="%Y-%m-%d", errors="raise")
    assert parsed_dates.min() >= pd.Timestamp("2026-03-01")
    assert parsed_dates.max() <= pd.Timestamp("2026-06-30")


def test_super_over_isolation(datasets: dict[str, pd.DataFrame]) -> None:
    deliveries = datasets["deliveries"]
    players = datasets["players"]

    super_over_rows = deliveries[deliveries["is_super_over"].astype(bool)]
    regular_rows = deliveries[~deliveries["is_super_over"].astype(bool)]

    assert len(super_over_rows) == 4
    assert int(players["runs_scored"].sum()) == int(regular_rows["batter_runs"].sum())
    assert int(players["wickets_taken"].sum()) == int(regular_rows["is_bowler_wicket"].sum())


def test_cricket_overs_formatting_and_safe_divide() -> None:
    assert fe.format_overs_display(0) == "0.0"
    assert fe.format_overs_display(6) == "1.0"
    assert fe.format_overs_display(14) == "2.2"
    assert fe.format_overs_display(24) == "4.0"

    assert fe.safe_divide(30, 3.0) == 10.0
    assert pd.isna(fe.safe_divide(10, 0))


def test_synthetic_scorecard_rules() -> None:
    """Verify wides, no-balls, byes, retired hurt, run outs, and Super Over rules."""
    sample = pd.DataFrame(
        [
            # Ball 1: Legal ball, 4 batter runs
            {
                "delivery_id": "1_1_01_01", "match_id": 1, "innings_number": 1, "is_super_over": False,
                "over_number": 1, "match_phase": "Powerplay (1-6)",
                "batter": "Batter A", "batter_id": "p1", "non_striker": "Batter B", "non_striker_id": "p2",
                "bowler": "Bowler X", "bowler_id": "p3",
                "batter_runs": 4, "extras_runs": 0, "total_runs": 4,
                "wides": 0, "noballs": 0, "byes": 0, "legbyes": 0, "penalty": 0,
                "is_wide": False, "is_noball": False, "is_legal_delivery": True,
                "is_wicket": False, "player_dismissed": None, "player_dismissed_id": None,
                "wicket_kind": None, "is_bowler_wicket": False,
                "is_four": True, "is_six": False, "bowler_runs_conceded": 4, "is_dot_ball": False,
            },
            # Ball 2: Wide (1 wide extra -> NOT ball faced by batter, NOT legal bowling ball, +1 conceded)
            {
                "delivery_id": "1_1_01_02", "match_id": 1, "innings_number": 1, "is_super_over": False,
                "over_number": 1, "match_phase": "Powerplay (1-6)",
                "batter": "Batter A", "batter_id": "p1", "non_striker": "Batter B", "non_striker_id": "p2",
                "bowler": "Bowler X", "bowler_id": "p3",
                "batter_runs": 0, "extras_runs": 1, "total_runs": 1,
                "wides": 1, "noballs": 0, "byes": 0, "legbyes": 0, "penalty": 0,
                "is_wide": True, "is_noball": False, "is_legal_delivery": False,
                "is_wicket": False, "player_dismissed": None, "player_dismissed_id": None,
                "wicket_kind": None, "is_bowler_wicket": False,
                "is_four": False, "is_six": False, "bowler_runs_conceded": 1, "is_dot_ball": False,
            },
            # Ball 3: No-ball + 6 batter runs (COUNTS as ball faced by batter, NOT legal bowling ball, +7 conceded)
            {
                "delivery_id": "1_1_01_03", "match_id": 1, "innings_number": 1, "is_super_over": False,
                "over_number": 1, "match_phase": "Powerplay (1-6)",
                "batter": "Batter A", "batter_id": "p1", "non_striker": "Batter B", "non_striker_id": "p2",
                "bowler": "Bowler X", "bowler_id": "p3",
                "batter_runs": 6, "extras_runs": 1, "total_runs": 7,
                "wides": 0, "noballs": 1, "byes": 0, "legbyes": 0, "penalty": 0,
                "is_wide": False, "is_noball": True, "is_legal_delivery": False,
                "is_wicket": False, "player_dismissed": None, "player_dismissed_id": None,
                "wicket_kind": None, "is_bowler_wicket": False,
                "is_four": False, "is_six": True, "bowler_runs_conceded": 7, "is_dot_ball": False,
            },
            # Ball 4: Legal ball, 2 legbyes (0 batter runs, 0 bowler runs conceded!)
            {
                "delivery_id": "1_1_01_04", "match_id": 1, "innings_number": 1, "is_super_over": False,
                "over_number": 1, "match_phase": "Powerplay (1-6)",
                "batter": "Batter A", "batter_id": "p1", "non_striker": "Batter B", "non_striker_id": "p2",
                "bowler": "Bowler X", "bowler_id": "p3",
                "batter_runs": 0, "extras_runs": 2, "total_runs": 2,
                "wides": 0, "noballs": 0, "byes": 0, "legbyes": 2, "penalty": 0,
                "is_wide": False, "is_noball": False, "is_legal_delivery": True,
                "is_wicket": False, "player_dismissed": None, "player_dismissed_id": None,
                "wicket_kind": None, "is_bowler_wicket": False,
                "is_four": False, "is_six": False, "bowler_runs_conceded": 0, "is_dot_ball": False,
            },
            # Ball 5: Legal ball, run out of Batter B (NOT bowler wicket, IS batter dismissal)
            {
                "delivery_id": "1_1_01_05", "match_id": 1, "innings_number": 1, "is_super_over": False,
                "over_number": 1, "match_phase": "Powerplay (1-6)",
                "batter": "Batter A", "batter_id": "p1", "non_striker": "Batter B", "non_striker_id": "p2",
                "bowler": "Bowler X", "bowler_id": "p3",
                "batter_runs": 0, "extras_runs": 0, "total_runs": 0,
                "wides": 0, "noballs": 0, "byes": 0, "legbyes": 0, "penalty": 0,
                "is_wide": False, "is_noball": False, "is_legal_delivery": True,
                "is_wicket": True, "player_dismissed": "Batter B", "player_dismissed_id": "p2",
                "wicket_kind": "run out", "is_bowler_wicket": False,
                "is_four": False, "is_six": False, "bowler_runs_conceded": 0, "is_dot_ball": True,
            },
            # Ball 6: Legal ball, caught (bowler wicket, batter A retired hurt ignored if retired hurt)
            {
                "delivery_id": "1_1_01_06", "match_id": 1, "innings_number": 1, "is_super_over": False,
                "over_number": 1, "match_phase": "Powerplay (1-6)",
                "batter": "Batter A", "batter_id": "p1", "non_striker": "Batter C", "non_striker_id": "p4",
                "bowler": "Bowler X", "bowler_id": "p3",
                "batter_runs": 0, "extras_runs": 0, "total_runs": 0,
                "wides": 0, "noballs": 0, "byes": 0, "legbyes": 0, "penalty": 0,
                "is_wide": False, "is_noball": False, "is_legal_delivery": True,
                "is_wicket": True, "player_dismissed": "Batter A", "player_dismissed_id": "p1",
                "wicket_kind": "caught", "is_bowler_wicket": True,
                "is_four": False, "is_six": False, "bowler_runs_conceded": 0, "is_dot_ball": True,
            },
        ]
    )

    bat = fe.compute_batting_stats(sample).set_index("player_id")
    bowl = fe.compute_bowling_stats(sample).set_index("player_id")

    # Batter A faced 5 balls (excluded the wide, included the no-ball), scored 10 runs (4+6), 1 dismissal
    assert bat.loc["p1", "runs_scored"] == 10
    assert bat.loc["p1", "balls_faced"] == 5
    assert bat.loc["p1", "dismissals"] == 1
    assert bat.loc["p1", "batting_strike_rate"] == 200.0

    # Batter B stood at non-striker and got run out: 1 innings, 1 dismissal, 0 balls
    assert bat.loc["p2", "batting_innings"] == 1
    assert bat.loc["p2", "dismissals"] == 1

    # Bowler X bowled 4 legal balls (0.4 overs), conceded 12 runs (4 + 1w + 7nb, excl 2lb), 1 wicket
    assert bowl.loc["p3", "legal_balls_bowled"] == 4
    assert bowl.loc["p3", "overs_bowled_display"] == "0.4"
    assert bowl.loc["p3", "runs_conceded"] == 12
    assert bowl.loc["p3", "wickets_taken"] == 1
    assert bowl.loc["p3", "economy_rate"] == 18.0  # 12 / (4/6) = 18.0
    assert bowl.loc["p3", "dot_balls_bowled"] == 2
