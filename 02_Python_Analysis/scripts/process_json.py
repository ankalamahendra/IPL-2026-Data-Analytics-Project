"""Flatten raw Cricsheet IPL JSON files into structured interim CSV tables.

Reads untouched JSON files from 01_Data/Raw/IPL_JSON/ and produces:
1. 01_Data/Interim/matches_interim.csv
2. 01_Data/Interim/deliveries_interim.csv
3. 01_Data/Interim/players_registry_interim.csv
"""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

NON_BOWLER_WICKET_KINDS = frozenset(
    {
        "run out",
        "retired hurt",
        "retired out",
        "obstructing the field",
        "timed out",
    }
)


def get_project_root() -> Path:
    """Resolve IPL_Data_Analytics_Project root relative to this script."""
    return Path(__file__).resolve().parents[2]


def resolve_bowling_team(batting_team: str, teams: list[str]) -> str:
    """Return the opposing team for a given batting_team in a two-team match."""
    for team in teams:
        if team != batting_team:
            return team
    return "Unknown"


def parse_match_file(
    file_path: Path,
) -> tuple[dict, list[dict], list[dict]]:
    """Parse one Cricsheet JSON file into match, delivery, and player-team records."""
    data = json.loads(file_path.read_text(encoding="utf-8"))
    match_id = int(file_path.stem) if file_path.stem.isdigit() else file_path.stem

    info = data["info"]
    innings_list = data.get("innings", [])
    registry_people: dict[str, str] = info.get("registry", {}).get("people", {})
    teams: list[str] = info.get("teams", [])
    event: dict = info.get("event", {})
    toss: dict = info.get("toss", {})
    outcome: dict = info.get("outcome", {})
    by_margin: dict = outcome.get("by", {})

    if "winner" in outcome:
        outcome_result = "decided"
        winner = outcome.get("winner")
    elif "result" in outcome:
        outcome_result = outcome["result"]
        winner = outcome.get("eliminator")  # Populated on Super Over tie
    else:
        outcome_result = "unknown"
        winner = None

    has_super_over = any(bool(inn.get("super_over", False)) for inn in innings_list)

    # Regular innings (1 and 2) score summaries
    inn_totals = {1: 0, 2: 0}
    inn_wickets = {1: 0, 2: 0}

    delivery_rows: list[dict] = []

    for inn_idx, inn in enumerate(innings_list, start=1):
        batting_team = inn["team"]
        bowling_team = resolve_bowling_team(batting_team, teams)
        is_super_over = bool(inn.get("super_over", False))

        for over_obj in inn.get("overs", []):
            over_zero_idx = int(over_obj["over"])
            over_number = over_zero_idx + 1  # Human-readable 1-20 over numbering

            for ball_idx, delivery in enumerate(over_obj.get("deliveries", []), start=1):
                runs = delivery.get("runs", {})
                batter_runs = int(runs.get("batter", 0))
                extras_runs = int(runs.get("extras", 0))
                total_runs = int(runs.get("total", 0))

                extras = delivery.get("extras", {})
                wides = int(extras.get("wides", 0))
                noballs = int(extras.get("noballs", 0))
                byes = int(extras.get("byes", 0))
                legbyes = int(extras.get("legbyes", 0))
                penalty = int(extras.get("penalty", 0))

                is_wide = wides > 0
                is_noball = noballs > 0
                is_legal_delivery = (not is_wide) and (not is_noball)

                wickets = delivery.get("wickets", [])
                is_wicket = len(wickets) > 0
                if is_wicket:
                    w_obj = wickets[0]
                    wicket_kind = w_obj.get("kind")
                    player_dismissed = w_obj.get("player_out")
                    player_dismissed_id = registry_people.get(player_dismissed)
                    fielders = w_obj.get("fielders", [])
                    fielder_name = fielders[0].get("name") if fielders else None
                    is_bowler_wicket = wicket_kind not in NON_BOWLER_WICKET_KINDS
                else:
                    wicket_kind = None
                    player_dismissed = None
                    player_dismissed_id = None
                    fielder_name = None
                    is_bowler_wicket = False

                if not is_super_over and inn_idx in (1, 2):
                    inn_totals[inn_idx] += total_runs
                    if is_wicket:
                        inn_wickets[inn_idx] += 1

                batter = delivery["batter"]
                bowler = delivery["bowler"]
                non_striker = delivery["non_striker"]

                delivery_rows.append(
                    {
                        "match_id": match_id,
                        "innings_number": inn_idx,
                        "is_super_over": is_super_over,
                        "batting_team": batting_team,
                        "bowling_team": bowling_team,
                        "over_index": over_zero_idx,
                        "over_number": over_number,
                        "ball_in_over": ball_idx,
                        "actual_delivery": delivery.get("actual_delivery"),
                        "batter": batter,
                        "batter_id": registry_people.get(batter),
                        "bowler": bowler,
                        "bowler_id": registry_people.get(bowler),
                        "non_striker": non_striker,
                        "non_striker_id": registry_people.get(non_striker),
                        "batter_runs": batter_runs,
                        "extras_runs": extras_runs,
                        "total_runs": total_runs,
                        "wides": wides,
                        "noballs": noballs,
                        "byes": byes,
                        "legbyes": legbyes,
                        "penalty": penalty,
                        "is_wide": is_wide,
                        "is_noball": is_noball,
                        "is_legal_delivery": is_legal_delivery,
                        "is_wicket": is_wicket,
                        "player_dismissed": player_dismissed,
                        "player_dismissed_id": player_dismissed_id,
                        "wicket_kind": wicket_kind,
                        "fielder": fielder_name,
                        "is_bowler_wicket": is_bowler_wicket,
                        "has_replacement": "replacements" in delivery,
                    }
                )

    potm_list = info.get("player_of_match", [])
    match_row = {
        "match_id": match_id,
        "season": str(info.get("season", "")),
        "match_date": info["dates"][0] if info.get("dates") else None,
        "match_number": event.get("match_number"),
        "stage": event.get("stage", "League"),
        "city": info.get("city"),
        "venue": info.get("venue"),
        "team1": teams[0] if len(teams) > 0 else None,
        "team2": teams[1] if len(teams) > 1 else None,
        "toss_winner": toss.get("winner"),
        "toss_decision": toss.get("decision"),
        "outcome_result": outcome_result,
        "outcome_method": outcome.get("method"),
        "winner": winner,
        "win_by_runs": by_margin.get("runs"),
        "win_by_wickets": by_margin.get("wickets"),
        "super_over_flag": has_super_over,
        "player_of_match": potm_list[0] if potm_list else None,
        "overs_limit": int(info.get("overs", 20)),
        "total_innings_played": len(innings_list),
        "batting_first_team": innings_list[0]["team"] if len(innings_list) >= 1 else None,
        "batting_second_team": innings_list[1]["team"] if len(innings_list) >= 2 else None,
        "first_innings_runs": inn_totals[1] if len(innings_list) >= 1 else None,
        "first_innings_wickets": inn_wickets[1] if len(innings_list) >= 1 else None,
        "second_innings_runs": inn_totals[2] if len(innings_list) >= 2 else None,
        "second_innings_wickets": inn_wickets[2] if len(innings_list) >= 2 else None,
    }

    player_rows: list[dict] = []
    for team_name, squad in info.get("players", {}).items():
        for player_name in squad:
            player_rows.append(
                {
                    "match_id": match_id,
                    "player_name": player_name,
                    "player_id": registry_people.get(player_name),
                    "team": team_name,
                }
            )

    return match_row, delivery_rows, player_rows


def main() -> None:
    project_root = get_project_root()
    raw_json_dir = project_root / "01_Data" / "Raw" / "IPL_JSON"
    interim_dir = project_root / "01_Data" / "Interim"
    interim_dir.mkdir(parents=True, exist_ok=True)

    json_files = sorted(raw_json_dir.glob("*.json"))
    if not json_files:
        raise FileNotFoundError(f"No JSON files found in {raw_json_dir}")

    matches: list[dict] = []
    deliveries: list[dict] = []
    players: list[dict] = []

    for json_path in json_files:
        m_row, d_rows, p_rows = parse_match_file(json_path)
        matches.append(m_row)
        deliveries.extend(d_rows)
        players.extend(p_rows)

    matches_df = pd.DataFrame(matches).sort_values(["match_date", "match_id"]).reset_index(drop=True)
    deliveries_df = pd.DataFrame(deliveries)
    players_df = pd.DataFrame(players)

    matches_out = interim_dir / "matches_interim.csv"
    deliveries_out = interim_dir / "deliveries_interim.csv"
    players_out = interim_dir / "players_registry_interim.csv"

    matches_df.to_csv(matches_out, index=False)
    deliveries_df.to_csv(deliveries_out, index=False)
    players_df.to_csv(players_out, index=False)

    print(f"Processed {len(json_files)} JSON files:")
    print(f"  - {matches_out.name}: {len(matches_df):,} rows, {matches_df.shape[1]} columns")
    print(f"  - {deliveries_out.name}: {len(deliveries_df):,} rows, {deliveries_df.shape[1]} columns")
    print(f"  - {players_out.name}: {len(players_df):,} player-match rows ({players_df['player_id'].nunique()} unique player IDs)")


if __name__ == "__main__":
    main()
