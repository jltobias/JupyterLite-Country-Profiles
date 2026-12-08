"""Build ISO-keyed links from IHME's public country-profile selector.

The output contains URLs and country labels only, never GBD estimates or graphics.
Run ``python scripts/build_ihme_links.py`` to refresh from the live selector, or
pass ``--html path/to/saved-page.html`` for a reproducible local refresh.
"""
from __future__ import annotations

import argparse
import json
import re
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import date
from pathlib import Path
from urllib.parse import parse_qs, urlparse
from urllib.request import Request, urlopen

from bs4 import BeautifulSoup

from build_sources import normalize

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "site" / "data"
SOURCE = "https://www.healthdata.org/research-analysis/health-by-location/profiles"
TERMS = "https://www.healthdata.org/data-tools-practices/data-practices/terms-and-conditions"
COMPARE = "https://vizhub.healthdata.org/gbd-compare/"
ALIASES = {
    "ATG": "Antigua and Barbuda",
    "BHS": "The Bahamas",
    "BIH": "Bosnia and Herzegovina",
    "COG": "Congo",
    "COD": "Democratic Republic of the Congo",
    "CZE": "Czech Republic",
    "CIV": "Cote d'Ivoire",
    "FSM": "Federated States of Micronesia",
    "GMB": "The Gambia",
    "KNA": "Saint Kitts and Nevis",
    "LCA": "Saint Lucia",
    "MKD": "Macedonia",
    "MCO": "Principality of Monaco",
    "NRU": "Republic of Nauru",
    "NIU": "Republic of Niue",
    "PLW": "Republic of Palau",
    "SMR": "Republic of San Marino",
    "STP": "Sao Tome and Principe",
    "SWZ": "Swaziland",
    "TTO": "Trinidad and Tobago",
    "VCT": "Saint Vincent and the Grenadines",
    "VIR": "Virgin Islands, U.S.",
}
HEADERS = {"User-Agent": "JupyterLite-Country-Profiles/1.0"}


def visualization_url(profile_url: str) -> str | None:
    """Find IHME's own live iframe URL without copying its content."""
    with urlopen(Request(profile_url, headers=HEADERS), timeout=30) as response:
        soup = BeautifulSoup(response.read().decode("utf-8"), "html.parser")
    settings = soup.find("script", attrs={"data-drupal-selector": "drupal-settings-json"})
    if not settings:
        return None
    url = json.loads(settings.get_text()).get("profiles_url", "")
    parsed = urlparse(url)
    location = parse_qs(parsed.query).get("location", [""])[0]
    if parsed.scheme != "https" or parsed.netloc != "vizhub.healthdata.org" or parsed.path != "/country-profile/" or not re.fullmatch(r"\d+", location):
        return None
    return f"https://vizhub.healthdata.org/country-profile/?location={location}&language=41"


def build(html: str, links_only: bool = False) -> dict:
    soup = BeautifulSoup(html, "html.parser")
    selector = soup.select_one("select#edit-country-id")
    if selector is None:
        raise ValueError("IHME country-profile selector not found")
    options = {}
    for option in selector.select("option[value]"):
        label = option.get_text(" ", strip=True)
        node_id = option.get("value", "")
        if node_id.isdigit() and " - " not in label:  # Exclude subnational options.
            key = normalize(label)
            if key in options:
                raise ValueError(f"Ambiguous IHME country label: {label}")
            options[key] = {"ihme_name": label, "url": f"https://www.healthdata.org/node/{node_id}"}
    countries = json.loads((DATA / "countries.json").read_text(encoding="utf-8"))["countries"]
    mapped = {}
    for country in countries:
        iso = country["iso3"]
        matched = options.get(normalize(ALIASES.get(iso, country["name"])))
        if matched:
            mapped[iso] = matched
    if len(mapped) < 190:
        raise ValueError(f"Unexpectedly few IHME profile matches: {len(mapped)}")
    if not links_only:
        errors = []
        with ThreadPoolExecutor(max_workers=4) as pool:
            tasks = {pool.submit(visualization_url, entry["url"]): iso for iso, entry in mapped.items()}
            for task in as_completed(tasks):
                iso = tasks[task]
                try:
                    url = task.result()
                    if url:
                        mapped[iso]["visualization_url"] = url
                    else:
                        errors.append(f"{iso}: no official visualization URL")
                except Exception as exc:
                    errors.append(f"{iso}: {type(exc).__name__}")
        if errors:
            raise RuntimeError("IHME visualization lookup incomplete: " + ", ".join(errors))
    result = {
        "source": SOURCE,
        "terms": TERMS,
        "compare": COMPARE,
        "retrieved": date.today().isoformat(),
        "description": "ISO-to-IHME profile and official live visualization URLs only; no IHME estimates, figures, or downloaded data are included.",
        "countries": dict(sorted(mapped.items())),
    }
    (DATA / "ihme_profiles.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"Matched {len(mapped)} of {len(countries)} ISO entries to IHME profile links; {sum('visualization_url' in entry for entry in mapped.values())} live visualization URLs")
    print("No match:", ", ".join(country["iso3"] for country in countries if country["iso3"] not in mapped))
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--html", type=Path, help="Saved copy of the public selector page")
    parser.add_argument("--links-only", action="store_true", help="Skip individual live visualization URL checks")
    args = parser.parse_args()
    if args.html:
        page = args.html.read_text(encoding="utf-8")
    else:
        request = Request(SOURCE, headers=HEADERS)
        with urlopen(request, timeout=30) as response:
            page = response.read().decode("utf-8")
    build(page, links_only=args.links_only)
