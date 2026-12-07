"""Build small, optional Natural Earth layers and RustGIS projects per ISO entry.

Download the three upstream GeoJSON files named below into .build first. The
RustGIS Python wheel (>=0.10) is used to write its own project format.
"""
from __future__ import annotations

import json
import os
from collections import defaultdict
from pathlib import Path

import rustgis
from shapely.geometry import mapping, shape
from shapely.strtree import STRtree

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site" / "data"
BUILD = ROOT / ".build"
LAYERS = SITE / "rustgis_layers"
PROJECTS = SITE / "rustgis_projects"
SOURCES = {
    "admin1": "ne_10m_admin_1_states_provinces.geojson",
    "rivers": "ne_10m_rivers_lake_centerlines.geojson",
    "roads": "ne_10m_roads.geojson",
}
MAX_FEATURES = {"admin1": 200, "rivers": 100, "roads": 250}
MAX_BYTES = 400_000


def read(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def write(path: Path, value: dict) -> int:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    return path.stat().st_size


def compact_geometry(geom, tolerance: float):
    if geom.is_empty:
        return None
    simplified = geom.simplify(tolerance, preserve_topology=True)
    return mapping(simplified) if not simplified.is_empty else None


def build():
    sources = {key: read(BUILD / f"{key}.geojson")["features"] for key in SOURCES}
    admin_by_iso = defaultdict(list)
    for feature in sources["admin1"]:
        code = feature["properties"].get("adm0_a3")
        if code:
            admin_by_iso[code].append(feature)

    spatial = {}
    for kind in ("roads", "rivers"):
        geoms = [shape(feature["geometry"]) for feature in sources[kind]]
        spatial[kind] = (STRtree(geoms), geoms)

    manifest = {
        "source": "Natural Earth public-domain 10m admin-1, roads and rivers; GeoNames CC BY 4.0 places",
        "sources": {key: f"https://github.com/nvkelso/natural-earth-vector/blob/master/geojson/{filename}" for key, filename in SOURCES.items()},
        "licenses": {"natural_earth": "Public domain", "geonames": "CC BY 4.0"},
        "selection": "Admin-1 by Natural Earth adm0_a3; roads and rivers clipped to country geometry, simplified and capped at 250 and 100 segments; GeoNames at most 80 places. All optional RustGIS layers start hidden.",
        "countries": {},
    }
    for boundary_path in sorted((SITE / "boundaries").glob("*.geojson")):
        iso = boundary_path.stem
        if os.environ.get("RUSTGIS_ISO") and iso != os.environ["RUSTGIS_ISO"]:
            continue
        boundary = read(boundary_path)
        feature = boundary["features"][0]
        polygon = shape(feature["geometry"])
        span = max(polygon.bounds[2] - polygon.bounds[0], polygon.bounds[3] - polygon.bounds[1])
        tolerance = min(0.08, max(0.002, span / 900))
        name = feature["properties"]["name"]
        layers = {}
        for kind in ("admin1", "rivers", "roads"):
            choices = []
            if kind == "admin1":
                for upstream in admin_by_iso[iso]:
                    geom = shape(upstream["geometry"]).simplify(tolerance, preserve_topology=True)
                    if geom.is_empty:
                        continue
                    p = upstream["properties"]
                    choices.append((geom.area, {"type": "Feature", "geometry": mapping(geom), "properties": {"name": p.get("name"), "iso_3166_2": p.get("iso_3166_2"), "type": p.get("type")}}))
            else:
                tree, geoms = spatial[kind]
                for index in tree.query(polygon):
                    upstream = sources[kind][int(index)]
                    geom = geoms[int(index)].intersection(polygon)
                    if geom.is_empty or geom.geom_type not in ("LineString", "MultiLineString") or geom.length == 0:
                        continue
                    geojson = compact_geometry(geom, tolerance)
                    if geojson:
                        p = upstream["properties"]
                        choices.append((geom.length, {"type": "Feature", "geometry": geojson, "properties": {"name": p.get("name"), "type": p.get("type"), "class": p.get("featurecla")}}))
            choices.sort(key=lambda pair: pair[0], reverse=True)
            selected = [item for _, item in choices[:MAX_FEATURES[kind]]]
            while selected:
                collection = {"type": "FeatureCollection", "features": selected}
                if len(json.dumps(collection, ensure_ascii=False, separators=(",", ":")).encode("utf-8")) <= MAX_BYTES:
                    break
                if len(selected) == 1:
                    selected = []
                    break
                selected = selected[:max(1, len(selected) * 3 // 4)]
            path = LAYERS / kind / f"{iso}.geojson"
            if selected:
                nbytes = write(path, {"type": "FeatureCollection", "features": selected})
                layers[kind] = {"features": len(selected), "bytes": nbytes}
            elif path.exists():
                path.unlink()

        session = rustgis.Session()
        session.add_tiles("https://tile.openstreetmap.org/{z}/{x}/{y}.png", name="OpenStreetMap", attribution="© OpenStreetMap contributors")
        country = session.add_geojson(boundary, name=f"{name} boundary")
        for kind, title in (("admin1", "Administrative regions (Natural Earth)"), ("rivers", "Rivers (Natural Earth)"), ("roads", "Selected roads (Natural Earth)")):
            if kind in layers:
                layer = session.add_geojson(read(LAYERS / kind / f"{iso}.geojson"), name=title)
                layer.visible = False
        places = read(SITE / "geonames" / f"{iso}.geojson")
        if places["features"]:
            layer = session.add_geojson(places, name="GeoNames places (CC BY 4.0)")
            layer.visible = False
            layers["geonames"] = {"features": len(places["features"]), "bytes": (SITE / "geonames" / f"{iso}.geojson").stat().st_size}
        session.zoom_to(country)
        project_path = PROJECTS / f"{iso}.rgis"
        project_path.parent.mkdir(parents=True, exist_ok=True)
        session.save(str(project_path))
        manifest["countries"][iso] = {"name": name, "layers": layers, "project_bytes": project_path.stat().st_size}
        counts = ", ".join(f"{key} {value['features']}" for key, value in layers.items())
        print(f"{iso}: {counts}; project {project_path.stat().st_size:,} B")
    write(SITE / "rustgis_layers_manifest.json", manifest)


if __name__ == "__main__":
    build()
