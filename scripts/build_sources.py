"""Build ISO-keyed links to external country data directories.

Run: python scripts/build_sources.py
Requires beautifulsoup4. These are links and agency names, not copied datasets.
"""
from __future__ import annotations

import json
import re
import unicodedata
from datetime import date
from pathlib import Path
from urllib.parse import urljoin
from urllib.request import Request, urlopen

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "site" / "data"
NSO_URL = "https://unstats.un.org/home/nso_sites/"
WHO_URL = "https://data.who.int/countries"
UNAIDS_URL = "https://www.unaids.org/en/regionscountries/countries"
CONTEXT_LINKS = ROOT / "scripts" / "context_country_links.json"
HEADERS = {"User-Agent": "JupyterLite-Country-Profiles/1.0 (github.com/jltobias/JupyterLite-Country-Profiles)"}

# Explicit aliases are used only when a directory's own label differs from the
# country index. Ambiguous names (for example, the two Congos) are mapped by hand.
NSO_ALIASES = {
    "CPV": "Cabo Verde", "COG": "Congo", "STP": "Sao Tome and Principe",
    "SHN": "Saint Helena", "SWZ": "Swaziland", "TZA": "United Republic of Tanzania",
    "LCA": "Saint Lucia", "SXM": "Saint Martin", "TTO": "Trinidad and Tobago",
    "TCA": "Turks and Caicos Islands", "BRN": "Brunei Darussalam",
    "HKG": "China, Hong Kong SAR", "MAC": "China, Macao SAR",
    "KOR": "Korea, Republic of", "LAO": "Lao People's Democratic Republic",
    "PSE": "State of Palestine", "SYR": "Syrian Arab Repblic", "TUR": "Turkey",
    "VNM": "Viet Nam", "BIH": "Bosnia and Herzegovina",
    "CZE": "Czech Republic", "RUS": "Russian Federation",
    "FSM": "Micronesia, Federated States of",
}
UNAIDS_ALIASES = {
    "TZA": "United Republic of Tanzania", "COG": "Congo",
    "CIV": "Côte d'Ivoire", "COD": "Democratic Republic of the Congo",
    "STP": "Sao Tome and Principe", "BRN": "Brunei Darussalam",
    "PRK": "Democratic People's Republic of Korea",
    "FSM": "Federated States of Micronesia", "IRN": "Islamic Republic of Iran",
    "LAO": "Lao People's Democratic Republic", "KOR": "Republic of Korea",
    "VNM": "Viet Nam", "BIH": "Bosnia and Herzegovina",
    "MDA": "Republic of Moldova", "RUS": "Russian Federation",
    "ATG": "Antigua and Barbuda", "KNA": "Saint Kitts and Nevis",
    "LCA": "Saint Lucia", "VCT": "Saint Vincent and the Grenadines",
    "TTO": "Trinidad and Tobago", "SYR": "Syrian Arab Republic",
    "GBR": "United Kingdom of Great Britain and Northern Ireland",
    "USA": "United States of America", "CPV": "Cape Verde",
}


def normalize(value: str) -> str:
    ascii_value = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode("ascii")
    return re.sub(r"[^a-z0-9]+", " ", ascii_value.casefold()).strip()


def fetch(url: str) -> str:
    with urlopen(Request(url, headers=HEADERS), timeout=30) as response:
        return response.read().decode("utf-8", "replace")


def main():
    countries = json.loads((DATA / "countries.json").read_text(encoding="utf-8"))["countries"]
    context_links = json.loads(CONTEXT_LINKS.read_text(encoding="utf-8"))["countries"]
    nso = {}
    soup = BeautifulSoup(fetch(NSO_URL), "html.parser")
    for li in soup.select("li.leaf"):
        label, anchor = li.find("strong", recursive=False), li.find("a")
        if not label or not anchor or not anchor.get("href"):
            continue
        url = urljoin(NSO_URL, anchor["href"])
        if url.startswith(("http://", "https://")):
            nso[normalize(label.get_text(" ", strip=True))] = {
                "listed_name": label.get_text(" ", strip=True),
                "agency": anchor.get_text(" ", strip=True), "url": url,
            }

    who_html = fetch(WHO_URL)
    who_codes = set(re.findall(r"https://data\.who\.int/countries/(\d{3})", who_html))

    unaids = {}
    soup = BeautifulSoup(fetch(UNAIDS_URL), "html.parser")
    for anchor in soup.select("a[href]"):
        url = urljoin(UNAIDS_URL, anchor["href"])
        if re.fullmatch(r"https://www\.unaids\.org/en/regionscountries/countries/[^/?#]+/?", url):
            unaids[normalize(anchor.get_text(" ", strip=True))] = url.rstrip("/")

    mapped = {}
    for country in countries:
        code = country["iso3"]
        mapped[code] = {
            "nso": nso.get(normalize(NSO_ALIASES.get(code, country["name"]))),
            "who": f"https://data.who.int/countries/{country['numeric']}" if country["numeric"] in who_codes else None,
            "unaids": unaids.get(normalize(UNAIDS_ALIASES.get(code, country["name"]))),
            **context_links.get(code, {}),
        }
    if len(mapped) != 249:
        raise RuntimeError("ISO source crosswalk is incomplete")
    output = {"generated": date.today().isoformat(), "directories": {
        "nso": NSO_URL, "who": WHO_URL, "unaids": UNAIDS_URL,
        "wfp": "https://www.wfp.org/countries",
        "unhcr": "https://data.unhcr.org/en/countries/",
        "icrc": "https://www.icrc.org/en/where-we-work",
        "msf": "https://www.doctorswithoutborders.org/what-we-do/where-we-work",
    }, "countries": mapped}
    (DATA / "country_sources.json").write_text(json.dumps(output, ensure_ascii=False, indent=2), encoding="utf-8")
    print("Country source links:", {key: sum(bool(item[key]) for item in mapped.values()) for key in ("nso", "who", "unaids")})


if __name__ == "__main__":
    main()
