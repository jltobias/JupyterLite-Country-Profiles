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
    for name in ("countries.json", "tour.geojson", "world.geojson", "country_sources.json"):
        copy2(SOURCE / name, TARGET / name)
    print(f"Bundled {len(csv_files)} country CSVs and four atlas metadata/map files in {TARGET}")


if __name__ == "__main__":
    main()
