"""Download CC BY 4.0 Twemoji flag SVGs for the atlas ISO entries.

Run after build_data.py: python scripts/build_flags.py
Attribution: Twemoji graphics, Twitter, Inc. and other contributors, CC BY 4.0.
"""
from __future__ import annotations

import json
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
FLAGS = ROOT / "site" / "flags"
BASE = "https://raw.githubusercontent.com/jdecked/twemoji/main/"


def get_flag(iso2: str) -> tuple[str, bool]:
    stem = "-".join(f"{0x1F1E6 + ord(char) - ord('A'):x}" for char in iso2)
    response = requests.get(f"{BASE}assets/svg/{stem}.svg", timeout=30)
    if response.status_code == 404:
        return iso2, False
    response.raise_for_status()
    if b"<svg" not in response.content[:200]:
        raise ValueError(f"Unexpected SVG response for {iso2}")
    (FLAGS / f"{iso2.lower()}.svg").write_bytes(response.content)
    return iso2, True


def main() -> None:
    FLAGS.mkdir(parents=True, exist_ok=True)
    countries = json.loads((ROOT / "site" / "data" / "countries.json").read_text(encoding="utf-8"))["countries"]
    codes = [country["iso2"] for country in countries]
    missing = []
    with ThreadPoolExecutor(max_workers=8) as pool:
        futures = [pool.submit(get_flag, code) for code in codes]
        for future in as_completed(futures):
            code, found = future.result()
            if not found:
                missing.append(code)
    license_response = requests.get(f"{BASE}LICENSE-GRAPHICS", timeout=30)
    license_response.raise_for_status()
    (FLAGS / "LICENSE-GRAPHICS.txt").write_bytes(license_response.content)
    print(f"Downloaded {len(codes) - len(missing)} Twemoji flags; unavailable: {sorted(missing)}")


if __name__ == "__main__":
    main()
