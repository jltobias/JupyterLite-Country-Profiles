"""Extract a small, attributed country snapshot from UNAIDS AIDSinfo estimates.

Download https://aidsinfo.unaids.org/public/documents/Estimates_2026_en.zip
and pass its path with --archive. The upstream ZIP is not committed to the atlas.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import math
import zipfile
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "site" / "data"
OUTPUT = DATA / "unaids"
SOURCE = "https://aidsinfo.unaids.org/dataset"
ARCHIVE_URL = "https://aidsinfo.unaids.org/public/documents/Estimates_2026_en.zip"

# Exact AIDSinfo indicator and subgroup IDs; no mixing of ages or sexes.
INDICATORS = [
    ("PLWH", "ESTIMATE_ALL_AGES", "People living with HIV", "people"),
    ("NEW_INFECTIONS", "ESTIMATE_ALL_AGES", "New HIV infections", "people"),
    ("AIDS_DEATHS", "ESTIMATE_ALL_AGES", "AIDS-related deaths", "people"),
    ("HIV_PREVALENCE", "ESTIMATE_15_49_MODELLED", "HIV prevalence, adults 15–49", "percent"),
    ("PEOPLE_RECEIVING_ART", "ALL_AGES", "People receiving antiretroviral therapy", "people"),
    ("PERCENT_PLWH", "ESTIMATE_ALL_AGES", "ART coverage among people living with HIV", "percent"),
    ("PLHIV_KNOWLEDGE_OF_STATUS", "ESTIMATE_ALL_AGES", "People living with HIV who know their status", "percent"),
    ("VIRAL_LOAD_SUPPRESSION", "ESTIMATE_ALL_AGES", "People living with HIV with suppressed viral loads", "percent"),
]


def subgroup_roles() -> dict[tuple[str, str], tuple[str, str]]:
    roles = {}
    for code, estimate, _, _ in INDICATORS:
        roles[(code, estimate)] = (code, "estimate")
        if estimate.startswith("ESTIMATE_"):
            suffix = estimate.removeprefix("ESTIMATE_")
            roles[(code, f"LOW_ESTIMATE_{suffix}")] = (code, "lower")
            roles[(code, f"HIGH_ESTIMATE_{suffix}")] = (code, "upper")
    return roles


def build(archive: Path) -> None:
    countries = {country["iso3"]: country["name"] for country in json.loads((DATA / "countries.json").read_text(encoding="utf-8"))["countries"]}
    roles = subgroup_roles()
    latest = defaultdict(lambda: defaultdict(dict))
    trends = defaultdict(dict)
    source_rows = 0
    with zipfile.ZipFile(archive) as package:
        with io.TextIOWrapper(package.open("Estimates_2026_en.csv"), encoding="utf-8-sig", newline="") as file:
            for row in csv.DictReader(file):
                source_rows += 1
                iso = row["Area ID"]
                if row["Area Level"] != "2" or iso not in countries:
                    continue
                identity = (row["Indicator_GId"], row["Subgroup_Val_GId"])
                if identity not in roles:
                    continue
                try:
                    year = int(row["Time Period"])
                    value = float(row["Data value"])
                except (ValueError, TypeError):
                    continue
                if not math.isfinite(value):
                    continue
                code, role = roles[identity]
                record = {"year": year, "value": value, "formatted": row["Formatted"].strip()}
                if row["Footnote"].strip():
                    record["footnote"] = row["Footnote"].strip()
                if record["formatted"]:
                    old = latest[iso][code].get(role)
                    if old is None or year > old["year"]:
                        latest[iso][code][role] = record
                if code == "NEW_INFECTIONS" and role == "estimate" and year >= 2010:
                    trends[iso][year] = value

    OUTPUT.mkdir(parents=True, exist_ok=True)
    index = {}
    extracted = 0
    for iso, name in sorted(countries.items()):
        indicators = []
        for code, _, title, unit in INDICATORS:
            variants = latest[iso].get(code, {})
            estimate = variants.get("estimate")
            if not estimate:
                continue
            item = {"code": code, "label": title, "unit": unit, **estimate}
            for role in ("lower", "upper"):
                bound = variants.get(role)
                if bound and bound["year"] == estimate["year"]:
                    item[role] = bound["formatted"]
            indicators.append(item)
        if not indicators:
            continue
        trend = [{"year": year, "value": value} for year, value in sorted(trends[iso].items())]
        output = {"iso3": iso, "name": name, "publisher": "UNAIDS", "release": 2026,
                  "source": SOURCE, "indicators": indicators, "new_infections_trend": trend}
        (OUTPUT / f"{iso}.json").write_text(json.dumps(output, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        index[iso] = {"indicators": len(indicators), "latest_year": max(item["year"] for item in indicators)}
        extracted += len(indicators) + len(trend)
    for path in OUTPUT.glob("*.json"):
        if path.stem not in index:
            path.unlink()
    with archive.open("rb") as file:
        archive_sha256 = hashlib.file_digest(file, "sha256").hexdigest()
    manifest = {"publisher": "UNAIDS", "title": "AIDSinfo 2026 estimates: selected country indicators",
                "source_page": SOURCE, "source_archive": ARCHIVE_URL, "retrieved": "2026-12-08",
                "source_archive_sha256": archive_sha256,
                "source_rows": source_rows, "selected_values": extracted,
                "selection": "Latest available national value for eight specified all-age or adult 15–49 indicators, plus 2010 onward new-infection trend where available. Official Formatted values are used on cards; unrounded values are retained for the graph.",
                "countries": index}
    (DATA / "unaids_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"Wrote {len(index)} country profiles; {extracted:,} selected values from {source_rows:,} source rows")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--archive", type=Path, default=ROOT / ".build" / "Estimates_2026_en.zip")
    build(parser.parse_args().archive)
