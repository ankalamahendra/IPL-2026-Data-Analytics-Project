"""Inspect raw Cricsheet IPL JSON files without modifying them.

Surveys schema keys, available seasons, match counts, teams, venues,
outcome types, extras types, wicket kinds, and cricket edge cases
(Super Overs, DLS/method, replacements, etc.).
"""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path


def get_project_root() -> Path:
    return Path(__file__).resolve().parents[2]


def main() -> None:
    project_root = get_project_root()
    raw_json_dir = project_root / "01_Data" / "Raw" / "IPL_JSON"
    interim_dir = project_root / "01_Data" / "Interim"
    interim_dir.mkdir(parents=True, exist_ok=True)

    json_files = sorted(raw_json_dir.glob("*.json"))
    print(f"Total JSON files found: {len(json_files)}")

    top_keys: Counter[str] = Counter()
    data_versions: Counter[str] = Counter()
    seasons: Counter[str] = Counter()
    teams: Counter[str] = Counter()
    venues: Counter[str] = Counter()
    cities: Counter[str] = Counter()
    missing_city_venues: Counter[str] = Counter()
    outcome_results: Counter[str] = Counter()
    outcome_methods: Counter[str] = Counter()
    innings_counts: Counter[int] = Counter()
    extras_types: Counter[str] = Counter()
    wicket_kinds: Counter[str] = Counter()
    innings_keys: Counter[str] = Counter()
    delivery_keys: Counter[str] = Counter()
    info_keys: Counter[str] = Counter()

    all_dates: list[str] = []
    super_over_matches: list[str] = []
    no_result_matches: list[str] = []
    dls_matches: list[str] = []
    missing_potm_matches: list[str] = []
    replacement_deliveries = 0
    total_deliveries = 0

    sample_file = json_files[0] if json_files else None

    for file_path in json_files:
        with file_path.open("r", encoding="utf-8") as fh:
            data = json.load(fh)

        match_id = file_path.stem
        for k in data.keys():
            top_keys[k] += 1

        meta = data.get("meta", {})
        data_versions[str(meta.get("data_version"))] += 1

        info = data.get("info", {})
        for k in info.keys():
            info_keys[k] += 1

        season_val = str(info.get("season", "MISSING"))
        seasons[season_val] += 1

        for d in info.get("dates", []):
            all_dates.append(str(d))

        for t in info.get("teams", []):
            teams[t] += 1

        venue_val = info.get("venue", "MISSING")
        venues[venue_val] += 1

        city_val = info.get("city")
        if city_val:
            cities[city_val] += 1
        else:
            missing_city_venues[venue_val] += 1

        if not info.get("player_of_match"):
            missing_potm_matches.append(match_id)

        outcome = info.get("outcome", {})
        if "result" in outcome:
            outcome_results[outcome["result"]] += 1
            if outcome["result"] == "no result":
                no_result_matches.append(match_id)
        elif "winner" in outcome:
            outcome_results["decided_winner"] += 1
        else:
            outcome_results["other"] += 1

        if "method" in outcome:
            outcome_methods[outcome["method"]] += 1
            dls_matches.append(match_id)

        innings_list = data.get("innings", [])
        innings_counts[len(innings_list)] += 1

        has_super_over = False
        for inn in innings_list:
            for k in inn.keys():
                innings_keys[k] += 1
            if inn.get("super_over"):
                has_super_over = True
            for over_obj in inn.get("overs", []):
                for delivery in over_obj.get("deliveries", []):
                    total_deliveries += 1
                    for k in delivery.keys():
                        delivery_keys[k] += 1
                    if "replacements" in delivery:
                        replacement_deliveries += 1
                    for ex_k in delivery.get("extras", {}).keys():
                        extras_types[ex_k] += 1
                    for w in delivery.get("wickets", []):
                        wicket_kinds[w.get("kind", "MISSING")] += 1

        if has_super_over:
            super_over_matches.append(match_id)

    summary = {
        "total_match_files": len(json_files),
        "total_deliveries": total_deliveries,
        "date_range": {
            "min_date": min(all_dates) if all_dates else None,
            "max_date": max(all_dates) if all_dates else None,
        },
        "data_versions": dict(data_versions),
        "top_level_keys": dict(top_keys),
        "info_keys": dict(info_keys),
        "innings_keys": dict(innings_keys),
        "delivery_keys": dict(delivery_keys),
        "seasons_match_counts": dict(sorted(seasons.items())),
        "distinct_team_names_count": len(teams),
        "teams_match_counts": dict(sorted(teams.items())),
        "distinct_venue_names_count": len(venues),
        "venues_match_counts": dict(sorted(venues.items())),
        "missing_city_count": sum(missing_city_venues.values()),
        "missing_city_venues": dict(missing_city_venues),
        "innings_per_match_counts": dict(sorted(innings_counts.items())),
        "outcome_results": dict(outcome_results),
        "outcome_methods": dict(outcome_methods),
        "super_over_match_count": len(super_over_matches),
        "super_over_match_ids": super_over_matches,
        "no_result_match_count": len(no_result_matches),
        "dls_or_method_match_count": len(dls_matches),
        "missing_player_of_match_count": len(missing_potm_matches),
        "extras_types": dict(extras_types),
        "wicket_kinds": dict(wicket_kinds),
        "replacement_deliveries_count": replacement_deliveries,
        "sample_file_name": sample_file.name if sample_file else None,
    }

    out_path = interim_dir / "raw_inspection_summary.json"
    out_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    print(f"Total deliveries across all files: {total_deliveries:,}")
    print(f"Date range: {summary['date_range']['min_date']} to {summary['date_range']['max_date']}")
    print(f"Seasons found ({len(seasons)}): {dict(sorted(seasons.items()))}")
    print(f"Distinct raw team names: {len(teams)}")
    print(f"Distinct raw venue names: {len(venues)}")
    print(f"Super Over matches: {len(super_over_matches)}")
    print(f"No Result matches: {len(no_result_matches)}")
    print(f"Method/DLS matches: {len(dls_matches)}")
    print(f"Wicket kinds: {dict(wicket_kinds)}")
    print(f"Extras types: {dict(extras_types)}")
    print(f"Saved detailed inspection report to: {out_path}")


if __name__ == "__main__":
    main()
