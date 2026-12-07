"""Small, browser-compatible helpers for the country-profile notebooks.

Data: World Bank WDI snapshot, 2026-12-07, with originating agencies in
data/countries.json. Country codes: datasets/country-codes (ODC-PDDL).
See the repository README.md and REFERENCES.md for full attribution.
"""

import json
from pathlib import Path

import pandas as pd


DATA = Path(__file__).resolve().parent / "data"


def atlas():
    """Return the local ISO country index and WDI indicator metadata."""
    return json.loads((DATA / "countries.json").read_text(encoding="utf-8"))


def countries():
    """Return country metadata without copying the time series into a table."""
    return pd.DataFrame(
        {key: value for key, value in country.items() if key != "indicators"}
        for country in atlas()["countries"]
    )


def observations(iso3):
    """Read one ISO-3 CSV and preserve its observation years and source fields."""
    code = iso3.upper()
    if not (len(code) == 3 and code.isalpha()):
        raise ValueError("Use a three-letter ISO-3 code, for example KEN")
    path = DATA / f"{code}.csv"
    if not path.exists():
        raise FileNotFoundError(f"No bundled data for {code}")
    return pd.read_csv(path, dtype={"iso2": str, "iso3": str, "numeric": str})


def series(iso3, indicator):
    """Return annual, nonmissing observations for one country and indicator."""
    frame = observations(iso3)
    return frame.loc[frame.indicator_code.eq(indicator)].sort_values("year").copy()


def latest(indicator):
    """Return each country's latest available observation, with its year."""
    rows = []
    for country in atlas()["countries"]:
        values = country["indicators"].get(indicator) or []
        if values:
            last = max(values, key=lambda item: item["year"])
            rows.append({
                "country": country["name"], "iso3": country["iso3"],
                "region": country["region"], "year": last["year"],
                "value": last["value"],
            })
    return pd.DataFrame(rows)


def at_year(indicator, year):
    """Return observations for exactly one year, without filling gaps."""
    rows = []
    for country in atlas()["countries"]:
        for value in country["indicators"].get(indicator) or []:
            if value["year"] == year:
                rows.append({
                    "country": country["name"], "iso3": country["iso3"],
                    "region": country["region"], "year": year,
                    "value": value["value"],
                })
    return pd.DataFrame(rows)


def paired(first, second, year):
    """Inner join two indicators for the same country and exact year."""
    left = at_year(first, year).rename(columns={"value": "x"})
    right = at_year(second, year)[["iso3", "value"]].rename(columns={"value": "y"})
    return left.merge(right, on="iso3", validate="one_to_one")


def boundaries(name="tour.geojson"):
    """Load public-domain Natural Earth geometry bundled with the atlas."""
    if name not in ("tour.geojson", "world.geojson"):
        raise ValueError("Choose tour.geojson or world.geojson")
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def source_links():
    """Load links to original country portals; these are not imported data."""
    return json.loads((DATA / "country_sources.json").read_text(encoding="utf-8"))


def geonames_places(iso3):
    """Load selected GeoNames CC BY 4.0 places for one ISO-3 entry."""
    code = iso3.upper()
    if not (len(code) == 3 and code.isalpha()):
        raise ValueError("Use a three-letter ISO-3 code")
    return json.loads((DATA / "geonames" / f"{code}.geojson").read_text(encoding="utf-8"))
