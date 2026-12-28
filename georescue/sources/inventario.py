"""Inventario preliminar OSM; no representa transitabilidad ni puentes verificados."""
import argparse
from collections import Counter
import hashlib
import json
import math
from pathlib import Path

ROAD = set("motorway trunk primary secondary tertiary unclassified residential living_street service track road motorway_link trunk_link primary_link secondary_link tertiary_link".split())
WATER = set("river stream canal drain ditch wadi".split())
SERVICES = set("hospital clinic doctors fire_station police".split())
ATTRIBUTION = "© colaboradores de OpenStreetMap; ODbL 1.0"
KEEP = ("name", "ref", "highway", "waterway", "amenity", "emergency", "bridge", "tunnel", "layer", "level", "oneway", "junction", "maxspeed", "access", "vehicle", "motor_vehicle", "surface", "intermittent", "ford", "area")


def point(obj):
    try:
        x, y = float(obj["lon"]), float(obj["lat"])
        if math.isfinite(x) and math.isfinite(y) and -180 <= x <= 180 and -90 <= y <= 90:
            return [x, y]
    except (TypeError, ValueError, KeyError):
        pass
    return None


def approximate_center(e):
    if e.get("type") == "node":
        return point(e)
    center = point(e.get("center", {}))
    if center:
        return center
    b = e.get("bounds", {})
    try:
        return point({"lat":(float(b["minlat"])+float(b["maxlat"]))/2,
                      "lon":(float(b["minlon"])+float(b["maxlon"]))/2})
    except (TypeError, ValueError, KeyError):
        return None


def analyze(raw):
    d = json.loads(raw)
    if not isinstance(d, dict) or d.get("remark") or not isinstance(d.get("elements"), list):
        raise ValueError("Respuesta Overpass incompleta o inválida")
    stamp = d.get("osm3s", {}).get("timestamp_osm_base")
    if not stamp:
        raise ValueError("No consta fecha de la base OSM")
    if not d["elements"]:
        raise ValueError("Respuesta vacía: revisar ámbito y cobertura")
    features, missing, seen = [], [], set()
    counts = Counter()
    for e in d["elements"]:
        typ, ident = e.get("type"), e.get("id")
        if typ not in ("node", "way", "relation") or not isinstance(ident, int):
            raise ValueError("Identificador OSM inválido")
        tags = e.get("tags", {})
        cats = []
        if typ == "way" and tags.get("highway") in ROAD and tags.get("area") != "yes":
            cats.append("via")
        if typ == "way" and tags.get("waterway") in WATER and tags.get("area") != "yes":
            cats.append("cauce")
        if tags.get("amenity") in SERVICES or tags.get("emergency") == "ambulance_station":
            cats.append("servicio")
        for cat in cats:
            key = f"osm:{typ}:{ident}:{cat}"
            if key in seen:
                raise ValueError(f"Duplicado de categoría: {key}")
            seen.add(key)
            if cat == "servicio":
                coords = approximate_center(e)
                geom = {"type":"Point", "coordinates":coords} if coords else None
            else:
                pts = [point(p) for p in (e.get("geometry") or [])]
                geom = {"type":"LineString", "coordinates":pts} if len(pts) >= 2 and all(pts) and len({tuple(p) for p in pts}) >= 2 else None
            if geom is None:
                missing.append({"id":key,"categoria":cat,"motivo":"geometria ausente o invalida"})
                continue
            props = {k:tags[k] for k in KEEP if k in tags}
            b = str(tags.get("bridge", "")).lower()
            is_bridge = cat == "via" and b not in ("", "no", "false", "0", "unknown")
            props.update({"id":key,"osm_type":typ,"osm_id":ident,"categoria":cat,"bridge_candidate":is_bridge,
                          "estado":"candidato_osm_sin_validacion_independiente","fecha_base_osm":stamp,
                          "representacion":"centro_aproximado_no_entrada" if cat == "servicio" and typ != "node" else "geometria_osm"})
            if cat in ("via", "cauce"):
                nodes = e.get("nodes", [])
                props["osm_nodes"] = nodes if len(nodes) == len(geom["coordinates"]) and all(isinstance(n,int) for n in nodes) else None
            features.append({"type":"Feature","id":key,"geometry":geom,"properties":props})
            counts[cat] += 1
            if is_bridge:
                counts["via_con_etiqueta_bridge"] += 1
    if not features:
        raise ValueError("No se encontraron elementos válidos de las categorías solicitadas")
    summary = {"estado":"preliminar_no_validado", "fuente":ATTRIBUTION, "fecha_base_osm":stamp,
               "sha256_original":hashlib.sha256(raw).hexdigest(),
               "elementos_respuesta":len(d["elements"]),
               "conteos_elementos_osm_no_estructuras_fisicas":{k:counts[k] for k in ("via","cauce","servicio","via_con_etiqueta_bridge")},
               "geometrias_invalidas":missing,
               "advertencias":["Los elementos pueden extenderse fuera del rectángulo de consulta; no se han recortado.",
                                "Una vía OSM etiquetada bridge no equivale a un puente físico único.",
                                "No se determina transitabilidad, continuidad, calado o cota de tablero.",
                                "Los servicios requieren verificar entradas, actividad y disponibilidad.",
                                "La ausencia de un elemento no prueba su inexistencia."]}
    return {"type":"FeatureCollection","features":features}, summary


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("raw", type=Path, help="Respuesta JSON original de la consulta Overpass")
    p.add_argument("output", type=Path, help="Directorio nuevo para resultados locales")
    a = p.parse_args()
    geo, summary = analyze(a.raw.read_bytes())
    a.output.mkdir(parents=True, exist_ok=False)
    for name,obj in (("inventario.geojson",geo),("resumen.json",summary)):
        (a.output/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(summary,ensure_ascii=False,indent=2))


if __name__ == "__main__":
    main()
