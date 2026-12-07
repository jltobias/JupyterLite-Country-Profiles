"""Build a reproducible, attributed snapshot of public country data.

Run: python scripts/build_data.py
Requires: requests (pip install requests). Network access is needed only for refreshes.
"""
from __future__ import annotations

import csv
import io
import json
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import date
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "site" / "data"
COUNTRY_SOURCE = "https://raw.githubusercontent.com/datasets/country-codes/master/data/country-codes.csv"
GEO_SOURCE = "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_110m_admin_0_countries.geojson"
WB = "https://api.worldbank.org/v2"
NAME_OVERRIDES = {"USA": "United States", "GBR": "United Kingdom"}

# WDI indicator identifiers. Labels and units are displayed with each value.
INDICATORS = {
    "SP.POP.TOTL": ("Population", "people", "Population & demographics"),
    "SP.POP.0014.TO.ZS": ("Ages 0–14", "% of population", "Population & demographics"),
    "SP.POP.65UP.TO.ZS": ("Ages 65+", "% of population", "Population & demographics"),
    "SP.URB.TOTL.IN.ZS": ("Urban population", "% of population", "Population & demographics"),
    "SP.DYN.LE00.IN": ("Life expectancy at birth", "years", "Health outcomes"),
    "SH.DYN.MORT": ("Under-five mortality", "per 1,000 live births", "Health burden"),
    "SH.STA.MMRT": ("Maternal mortality ratio", "per 100,000 live births", "Health burden"),
    "SH.TBS.INCD": ("Tuberculosis incidence", "per 100,000 people", "Health burden"),
    "SH.HIV.INCD.TL.P3": ("New HIV infections", "per 1,000 uninfected population", "Health burden"),
    "SH.MED.BEDS.ZS": ("Hospital beds", "per 1,000 people", "Health system & assets"),
    "SH.MED.PHYS.ZS": ("Physicians", "per 1,000 people", "Health system & assets"),
    "SH.XPD.CHEX.GD.ZS": ("Current health expenditure", "% of GDP", "Health system & assets"),
    "SH.STA.BASS.ZS": ("Basic sanitation access", "% of population", "Health system & assets"),
}


def get(url: str):
    response = requests.get(url, timeout=90, headers={"User-Agent": "JupyterLite-Country-Profiles/1.0 (public-data build)"})
    response.raise_for_status()
    return response


def world_bank_indicator(code: str):
    # The 2000:2026 window supports recent trends while keeping the snapshot small.
    url = f"{WB}/country/all/indicator/{code}?format=json&per_page=20000&date=2000:2026"
    payload = get(url).json()
    if not isinstance(payload, list) or len(payload) != 2 or not isinstance(payload[1], list):
        raise RuntimeError(f"Unexpected World Bank response for {code}: {payload!r}")
    if payload[0].get("pages", 1) != 1:
        raise RuntimeError(f"World Bank response truncated for {code}")
    return code, payload[1], payload[0].get("lastupdated")


def world_bank_metadata(code: str):
    payload = get(f"{WB}/indicator/{code}?format=json").json()
    if not isinstance(payload, list) or len(payload) != 2 or not payload[1]:
        raise RuntimeError(f"Missing World Bank metadata for {code}")
    item = payload[1][0]
    return code, {
        "source_organization": item.get("sourceOrganization") or "World Bank World Development Indicators",
        "definition": item.get("sourceNote") or "See indicator page for definition.",
    }


def main():
    DATA.mkdir(parents=True, exist_ok=True)
    raw = list(csv.DictReader(io.StringIO(get(COUNTRY_SOURCE).text)))
    countries = []
    for row in raw:
        a2 = row.get("ISO3166-1-Alpha-2", "").strip()
        a3 = row.get("ISO3166-1-Alpha-3", "").strip()
        numeric = row.get("ISO3166-1-numeric", "").strip()
        if len(a2) == 2 and len(a3) == 3 and numeric.isdigit():
            countries.append({
                "name": NAME_OVERRIDES.get(a3) or row.get("CLDR display name") or row.get("official_name_en") or a3,
                "iso2": a2, "iso3": a3, "numeric": numeric.zfill(3),
                "region": row.get("Region Name") or row.get("Continent") or "Unspecified",
                "subregion": row.get("Sub-region Name") or "",
            })
    countries.sort(key=lambda c: c["name"].casefold())
    if len(countries) != 249 or len({c["iso3"] for c in countries}) != 249:
        raise RuntimeError(f"Expected 249 unique ISO entries, got {len(countries)}")
    lookup = {c["iso3"]: c for c in countries}
    by_iso2 = {c["iso2"]: c for c in countries}

    geo = get(GEO_SOURCE).json()
    (DATA / "world.geojson").write_text(json.dumps(geo, separators=(",", ":")), encoding="utf-8")
    geo_codes = set()
    for feature in geo.get("features", []):
        props = feature.get("properties", {})
        for key in ("ADM0_A3", "ISO_A3"):
            code = props.get(key)
            if code in lookup:
                geo_codes.add(code)
                break

    values = {c["iso3"]: {} for c in countries}
    last_updated = {}
    metadata = {}
    with ThreadPoolExecutor(max_workers=4) as pool:
        futures = [pool.submit(world_bank_indicator, code) for code in INDICATORS]
        metadata_futures = [pool.submit(world_bank_metadata, code) for code in INDICATORS]
        for future in as_completed(futures):
            code, records, updated = future.result()
            last_updated[code] = updated
            for record in records:
                wb_country = record.get("country", {})
                iso3 = record.get("countryiso3code") or wb_country.get("id")
                country = lookup.get(iso3) or by_iso2.get(record.get("country", {}).get("id", ""))
                if not country or record.get("value") is None:
                    continue
                year = record.get("date", "")
                if not year.isdigit():
                    continue
                bucket = values[country["iso3"]].setdefault(code, [])
                bucket.append({"year": int(year), "value": record["value"]})
        for future in as_completed(metadata_futures):
            code, item = future.result()
            metadata[code] = item

    for country in countries:
        code = country["iso3"]
        country["has_overview_geometry"] = code in geo_codes
        country["indicators"] = {}
        for indicator in INDICATORS:
            series = sorted(values[code].get(indicator, []), key=lambda v: v["year"])
            country["indicators"][indicator] = series
        # A complete, ISO-keyed CSV, including explicit missing rows.
        with (DATA / f"{code}.csv").open("w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(["iso2", "iso3", "numeric", "country", "indicator_code", "indicator", "year", "value", "unit", "source"])
            for indicator, (label, unit, _) in INDICATORS.items():
                series = country["indicators"][indicator]
                if not series:
                    writer.writerow([country["iso2"], code, country["numeric"], country["name"], indicator, label, "", "", unit, "World Bank WDI"])
                for point in series:
                    writer.writerow([country["iso2"], code, country["numeric"], country["name"], indicator, label, point["year"], point["value"], unit, "World Bank WDI"])

    (DATA / "countries.json").write_text(json.dumps({
        "generated": date.today().isoformat(), "indicator_last_updated": last_updated,
        "countries": countries,
        "indicators": {code: {"label": label, "unit": unit, "group": group, **metadata[code]} for code, (label, unit, group) in INDICATORS.items()},
    }, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

    pages = ROOT / "site" / "countries"
    pages.mkdir(exist_ok=True)
    template = (ROOT / "scripts" / "country-template.html").read_text(encoding="utf-8")
    for country in countries:
        page = template.replace("__COUNTRY_NAME__", country["name"].replace("&", "&amp;").replace("<", "&lt;"))
        page = page.replace("__ISO3__", country["iso3"])
        (pages / f"{country['iso3']}.html").write_text(page, encoding="utf-8")
    print(f"Built {len(countries)} ISO country/territory pages, {len(geo_codes)} mapped outlines, {len(INDICATORS)} WDI series")


if __name__ == "__main__":
    main()
