"""Bundle the published, attributed atlas snapshot for offline JupyterLite use."""

from pathlib import Path
from shutil import copy2


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "site" / "data"
TARGET = ROOT / "lite" / "contents" / "data"


def main() -> None:
    TARGET.mkdir(parents=True, exist_ok=True)
    csv_files = sorted(SOURCE.glob("[A-Z][A-Z][A-Z].csv"))
    if len(csv_files) != 249:
        raise RuntimeError(f"Expected 249 country CSVs; found {len(csv_files)}")
    for path in csv_files:
        copy2(path, TARGET / path.name)
    for name in ("countries.json", "tour.geojson", "world.geojson", "country_sources.json", "geonames_manifest.json", "unaids_manifest.json", "ihme_profiles.json"):
        copy2(SOURCE / name, TARGET / name)
    geo_source = SOURCE / "geonames"
    geo_target = TARGET / "geonames"
    geo_target.mkdir(exist_ok=True)
    geo_files = sorted(geo_source.glob("[A-Z][A-Z][A-Z].geojson"))
    if len(geo_files) != 249:
        raise RuntimeError(f"Expected 249 GeoNames country layers; found {len(geo_files)}")
    for path in geo_files:
        copy2(path, geo_target / path.name)
    unaids_source = SOURCE / "unaids"
    unaids_target = TARGET / "unaids"
    unaids_target.mkdir(exist_ok=True)
    unaids_files = sorted(unaids_source.glob("[A-Z][A-Z][A-Z].json"))
    if len(unaids_files) < 100:
        raise RuntimeError(f"Expected more than 100 UNAIDS country extracts; found {len(unaids_files)}")
    for path in unaids_files:
        copy2(path, unaids_target / path.name)
    print(f"Bundled {len(csv_files)} country CSVs, {len(geo_files)} GeoNames layers, {len(unaids_files)} UNAIDS extracts, and seven metadata/map files in {TARGET}")


if __name__ == "__main__":
    main()
