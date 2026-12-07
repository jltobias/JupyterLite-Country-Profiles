"""Check the published country RustGIS projects and optional layer inventory."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "site" / "data"
manifest = json.loads((DATA / "rustgis_layers_manifest.json").read_text(encoding="utf-8"))
expected = {p.stem for p in (DATA / "boundaries").glob("*.geojson")}
assert set(manifest["countries"]) == expected, "RustGIS manifest must cover every country boundary"

for iso, entry in manifest["countries"].items():
    path = DATA / "rustgis_projects" / f"{iso}.rgis"
    project = json.loads(path.read_text(encoding="utf-8"))
    layers = project["maps"][0]["layers"]
    visible = [layer["name"] for layer in layers if layer["visible"]]
    assert visible == [f"{entry['name']} boundary"], (iso, visible)
    assert any(tile["visible"] and tile["url"] == "https://tile.openstreetmap.org/{z}/{x}/{y}.png" and tile["attribution"] == "© OpenStreetMap contributors" for tile in project["maps"][0]["tiles"]), iso
    assert path.stat().st_size <= 1_000_000, (iso, path.stat().st_size)
    assert path.stat().st_size == entry["project_bytes"], iso
    for kind, meta in entry["layers"].items():
        file = DATA / ("geonames" if kind == "geonames" else f"rustgis_layers/{kind}") / f"{iso}.geojson"
        geojson = json.loads(file.read_text(encoding="utf-8"))
        assert len(geojson["features"]) == meta["features"], (iso, kind)
        normalized_bytes = len(file.read_text(encoding="utf-8").encode("utf-8"))
        assert normalized_bytes == meta["bytes"], (iso, kind)
        if kind != "geonames":
            assert meta["bytes"] <= 400_000, (iso, kind)

print(f"Validated {len(expected)} RustGIS projects; each starts with only its country boundary visible.")
