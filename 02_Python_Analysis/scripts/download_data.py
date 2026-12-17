"""Download and extract official Cricsheet IPL JSON data (filtered to target season).

Cricsheet distributes all IPL seasons in a single archive (ipl_json.zip).
By default this script extracts only the 2026 IPL season JSON files into
01_Data/Raw/IPL_JSON/ without modifying their contents, and records full
provenance metadata in 01_Data/Raw/download_metadata.json.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import zipfile
from datetime import datetime, timezone
from pathlib import Path

import requests

CRICSHEET_IPL_JSON_URL = "https://cricsheet.org/downloads/ipl_json.zip"
DEFAULT_SEASON = "2026"


def get_project_root() -> Path:
    """Resolve IPL_Data_Analytics_Project root relative to this script."""
    return Path(__file__).resolve().parents[2]


def compute_sha256(file_path: Path) -> str:
    """Compute SHA-256 checksum of a file in chunks."""
    digest = hashlib.sha256()
    with file_path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def download_zip(url: str, destination: Path, timeout: int = 60) -> None:
    """Stream-download the Cricsheet IPL JSON archive to destination."""
    destination.parent.mkdir(parents=True, exist_ok=True)
    headers = {"User-Agent": "IPL-Data-Analytics-Portfolio-Project/1.0"}
    with requests.get(url, headers=headers, stream=True, timeout=timeout) as response:
        response.raise_for_status()
        with destination.open("wb") as out_file:
            for chunk in response.iter_content(chunk_size=65536):
                if chunk:
                    out_file.write(chunk)


def clear_existing_json_files(extract_dir: Path) -> int:
    """Remove previously extracted JSON files so extract_dir matches the target season."""
    if not extract_dir.exists():
        return 0
    removed = 0
    for old_json in extract_dir.glob("*.json"):
        old_json.unlink()
        removed += 1
    return removed


def extract_season_from_zip(
    zip_path: Path, extract_dir: Path, target_season: str
) -> tuple[int, int, list[str]]:
    """Extract only JSON files matching target_season (or 'all') unmodified."""
    extract_dir.mkdir(parents=True, exist_ok=True)
    clear_existing_json_files(extract_dir)

    total_json_in_zip = 0
    extracted_json = 0
    non_json_files: list[str] = []

    with zipfile.ZipFile(zip_path, "r") as zf:
        bad_file = zf.testzip()
        if bad_file is not None:
            raise zipfile.BadZipFile(f"Corrupted archive entry detected: {bad_file}")

        for info in zf.infolist():
            if info.is_dir():
                continue
            name = Path(info.filename).name
            raw_bytes = zf.read(info.filename)

            if name.lower().endswith(".json"):
                total_json_in_zip += 1
                if target_season.lower() != "all":
                    parsed = json.loads(raw_bytes.decode("utf-8"))
                    match_season = str(parsed.get("info", {}).get("season", ""))
                    if match_season != target_season:
                        continue
                # Write exact unmodified bytes from the archive
                (extract_dir / name).write_bytes(raw_bytes)
                extracted_json += 1
            else:
                (extract_dir / name).write_bytes(raw_bytes)
                non_json_files.append(name)

    return total_json_in_zip, extracted_json, sorted(non_json_files)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Download and extract Cricsheet IPL JSON data for a target season."
    )
    parser.add_argument(
        "--season",
        default=DEFAULT_SEASON,
        help=f"IPL season to extract (default: {DEFAULT_SEASON}). Pass 'all' for every season.",
    )
    parser.add_argument(
        "--skip-download",
        action="store_true",
        help="Skip HTTP download and re-extract from existing 01_Data/Raw/ipl_json.zip",
    )
    args = parser.parse_args()

    project_root = get_project_root()
    raw_dir = project_root / "01_Data" / "Raw"
    zip_path = raw_dir / "ipl_json.zip"
    extract_dir = raw_dir / "IPL_JSON"
    metadata_path = raw_dir / "download_metadata.json"

    if not args.skip_download:
        print(f"Downloading IPL JSON dataset from {CRICSHEET_IPL_JSON_URL} ...")
        download_zip(CRICSHEET_IPL_JSON_URL, zip_path)
        print(f"Saved archive to: {zip_path} ({zip_path.stat().st_size:,} bytes)")
    else:
        if not zip_path.exists():
            raise FileNotFoundError(f"Cannot skip download; missing archive: {zip_path}")
        print(f"Using existing archive: {zip_path}")

    print(f"Extracting season='{args.season}' files into {extract_dir} ...")
    total_in_zip, extracted_count, other_files = extract_season_from_zip(
        zip_path, extract_dir, args.season
    )

    metadata = {
        "source_name": "Cricsheet",
        "source_url": CRICSHEET_IPL_JSON_URL,
        "downloads_page": "https://cricsheet.org/downloads/",
        "format_docs": "https://cricsheet.org/format/json/",
        "license": "Open Data Commons Attribution License (ODC-By) - https://cricsheet.org/licensing/",
        "retrieved_at_utc": datetime.now(timezone.utc).isoformat(),
        "retrieved_at_local": datetime.now().astimezone().isoformat(),
        "season_filter": args.season,
        "zip_file": str(zip_path.relative_to(project_root)),
        "zip_size_bytes": zip_path.stat().st_size,
        "zip_sha256": compute_sha256(zip_path),
        "total_json_in_archive": total_in_zip,
        "extracted_json_count": extracted_count,
        "non_json_files": other_files,
    }
    metadata_path.write_text(json.dumps(metadata, indent=2), encoding="utf-8")

    print(
        f"Extracted {extracted_count} JSON match files (out of {total_in_zip} total in archive) "
        f"for season='{args.season}'."
    )
    if other_files:
        print(f"Additional non-JSON files in archive: {other_files}")
    print(f"Recorded provenance metadata in: {metadata_path}")


if __name__ == "__main__":
    main()
