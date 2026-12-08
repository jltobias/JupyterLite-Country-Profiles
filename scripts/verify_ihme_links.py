"""Check the ISO-keyed IHME links used by the country tabs."""
import json
import re
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "site" / "data"
index = json.loads((DATA / "ihme_profiles.json").read_text(encoding="utf-8"))
countries = {entry["iso3"] for entry in json.loads((DATA / "countries.json").read_text(encoding="utf-8"))["countries"]}
links = index["countries"]
assert len(links) == 204, len(links)
assert set(links) <= countries
assert len({entry["url"] for entry in links.values()}) == len(links)
assert all(re.fullmatch(r"https://www\.healthdata\.org/node/\d+", entry["url"]) for entry in links.values())
assert len({entry["visualization_url"] for entry in links.values()}) == len(links)
assert all(re.fullmatch(r"https://vizhub\.healthdata\.org/country-profile/\?location=\d+&language=41", entry["visualization_url"]) for entry in links.values())
assert all(entry["ihme_name"] for entry in links.values())
assert "terms-and-conditions" in index["terms"]
assert index["compare"] == "https://vizhub.healthdata.org/gbd-compare/"
print(f"Validated {len(links)} ISO-to-IHME profile and visualization links")
