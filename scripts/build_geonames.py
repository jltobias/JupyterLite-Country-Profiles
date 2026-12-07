"""Build country-specific, attributed GeoNames place layers for the map tour.

Source: https://download.geonames.org/export/dump/cities1000.zip
GeoNames gazetteer extract: CC BY 4.0. Up to 80 places per ISO entry are
retained, prioritizing the capital and then the largest population fields.
Run: python scripts/build_geonames.py (requires requests and network access).
"""

from __future__ import annotations

import io
import json
import zipfile
import argparse
from collections import defaultdict
from datetime import date
from pathlib import Path

import requests


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "site" / "data"
OUTPUT = DATA / "geonames"
SOURCE = "https://download.geonames.org/export/dump/cities1000.zip"
MAX_PLACES = 80


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, help="Previously downloaded official cities1000.zip")
    args = parser.parse_args()
    countries = json.loads((DATA / "countries.json").read_text(encoding="utf-8"))["countries"]
    by_iso2 = {country["iso2"]: country["iso3"] for country in countries}
    if args.archive:
        archive_bytes = args.archive.read_bytes()
    else:
        response = requests.get(SOURCE, timeout=180, headers={"User-Agent": "JupyterLite-Country-Profiles/1.0 (CC-BY gazetteer build)"})
        response.raise_for_status()
        archive_bytes = response.content
    by_country = defaultdict(list)
    with zipfile.ZipFile(io.BytesIO(archive_bytes)) as archive:
        with archive.open("cities1000.txt") as data:
            for raw_line in data:
                fields = raw_line.decode("utf-8").rstrip("\n").split("\t")
                if len(fields) < 19 or fields[8] not in by_iso2:
                    continue
                try:
                    geoname_id = int(fields[0])
                    latitude = float(fields[4])
                    longitude = float(fields[5])
                    population = int(fields[14] or 0)
                except ValueError:
                    continue
                iso3 = by_iso2[fields[8]]
                by_country[iso3].append({
                    "id": geoname_id, "name": fields[1], "lat": latitude, "lon": longitude,
                    "feature_code": fields[7], "population": population,
                })

    OUTPUT.mkdir(parents=True, exist_ok=True)
    counts = {}
    for country in countries:
        iso3 = country["iso3"]
        places = sorted(by_country[iso3],
                        key=lambda place: (place["feature_code"] == "PPLC", place["population"], -place["id"]),
                        reverse=True)[:MAX_PLACES]
        features = [{
            "type": "Feature", "id": place["id"],
            "properties": {"geonameid": place["id"], "name": place["name"],
                           "feature_code": place["feature_code"], "population": place["population"]},
            "geometry": {"type": "Point", "coordinates": [place["lon"], place["lat"]]},
        } for place in places]
        payload = {"type": "FeatureCollection", "iso3": iso3, "country": country["name"],
                   "features": features,
                   "source": SOURCE, "license": "CC BY 4.0",
                   "attribution": "GeoNames (geonames.org)",
                   "selection": "Capital plus highest-population places, up to 80 per ISO entry"}
        (OUTPUT / f"{iso3}.geojson").write_text(
            json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
        counts[iso3] = len(features)
    manifest = {"source": SOURCE, "license": "CC BY 4.0", "attribution": "GeoNames (geonames.org)",
                "generated": date.today().isoformat(), "selection": "Capital plus highest-population places, up to 80 per ISO entry, from cities1000.zip",
                "counts": counts}
    (DATA / "geonames_manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"GeoNames: {sum(counts.values())} places in {sum(bool(n) for n in counts.values())} of {len(counts)} ISO layers")


if __name__ == "__main__":
    main()
