"""Build a compact, ISO-keyed Natural Earth layer for the country map tour.

Run after build_data.py: python scripts/build_tour_map.py
Requires requests and shapely. Natural Earth geometry is public domain.
"""
from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path

import requests
from shapely.geometry import mapping, shape
from shapely.ops import unary_union

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "site" / "data"
BASE = "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/"
MAP_UNITS = BASE + "ne_10m_admin_0_map_units.geojson"
COUNTRIES = BASE + "ne_10m_admin_0_countries.geojson"


def fetch(url: str) -> dict:
    response = requests.get(url, timeout=90)
    response.raise_for_status()
    return response.json()


def rounded(value):
    if isinstance(value, float):
        return round(value, 6)
    if isinstance(value, (list, tuple)):
        return [rounded(item) for item in value]
    if isinstance(value, dict):
        return {key: rounded(item) for key, item in value.items()}
    return value


def main() -> None:
    countries = json.loads((DATA / "countries.json").read_text(encoding="utf-8"))["countries"]
    valid = {item["iso3"] for item in countries}
    features = defaultdict(list)

    # Map units give overseas territories their own geometry and ISO code.
    for feature in fetch(MAP_UNITS)["features"]:
        props = feature["properties"]
        code = next((props.get(key) for key in ("ISO_A3", "GU_A3", "SU_A3", "ADM0_A3") if props.get(key) in valid), None)
        if code and feature.get("geometry"):
            features[code].append(shape(feature["geometry"]))

    # Palestine is present in the countries layer but not under PSE in map units.
    if "PSE" not in features:
        for feature in fetch(COUNTRIES)["features"]:
            props = feature["properties"]
            if "PSE" in (props.get("ISO_A3"), props.get("ADM0_A3")):
                features["PSE"].append(shape(feature["geometry"]))

    missing = valid - features.keys()
    if missing:
        raise RuntimeError(f"Missing map outlines for: {sorted(missing)}")

    output = {"type": "FeatureCollection", "features": []}
    for country in countries:
        source = unary_union(features[country["iso3"]])
        if not source.is_valid:
            source = source.buffer(0)
        # Keep microstates and small islands detailed even when zoomed closely.
        tolerance = min(0.025, max(0.0002, source.area ** 0.5 / 80))
        geometry = source.simplify(tolerance, preserve_topology=True)
        marker = geometry.representative_point()
        output["features"].append({
            "type": "Feature",
            "properties": {"iso3": country["iso3"], "name": country["name"], "lon": round(marker.x, 4), "lat": round(marker.y, 4)},
            "geometry": rounded(mapping(geometry)),
        })

    path = DATA / "tour.geojson"
    path.write_text(json.dumps(output, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    boundaries = DATA / "boundaries"
    boundaries.mkdir(exist_ok=True)
    for feature in output["features"]:
        country_path = boundaries / f"{feature['properties']['iso3']}.geojson"
        country_path.write_text(json.dumps({"type": "FeatureCollection", "features": [feature]}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"Built {len(output['features'])} country and territory outlines ({path.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
