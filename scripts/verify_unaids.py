"""Validate the small ISO-coded UNAIDS extract served by the country tour."""
import json
import math
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "site" / "data"
manifest = json.loads((DATA / "unaids_manifest.json").read_text(encoding="utf-8"))
countries = manifest["countries"]
known = {country["iso3"] for country in json.loads((DATA / "countries.json").read_text(encoding="utf-8"))["countries"]}
files = {path.stem for path in (DATA / "unaids").glob("*.json")}
assert files == set(countries) and files <= known and len(files) > 100
assert manifest["source_rows"] > 2_000_000
assert len(manifest["source_archive_sha256"]) == 64

selected = 0
for iso in files:
    profile = json.loads((DATA / "unaids" / f"{iso}.json").read_text(encoding="utf-8"))
    assert profile["iso3"] == iso and profile["publisher"] == "UNAIDS"
    indicators = profile["indicators"]
    assert 1 <= len(indicators) <= 8
    assert len({item["code"] for item in indicators}) == len(indicators)
    for item in indicators:
        assert 1990 <= item["year"] <= 2025 and item["formatted"]
        assert math.isfinite(item["value"])
    trend = profile["new_infections_trend"]
    assert [point["year"] for point in trend] == sorted({point["year"] for point in trend})
    assert all(2010 <= point["year"] <= 2025 and math.isfinite(point["value"]) for point in trend)
    selected += len(indicators) + len(trend)
    assert countries[iso]["indicators"] == len(indicators)
    assert countries[iso]["latest_year"] == max(item["year"] for item in indicators)

assert selected == manifest["selected_values"]
print(f"Validated {len(files)} UNAIDS country profiles and {selected:,} selected values.")
