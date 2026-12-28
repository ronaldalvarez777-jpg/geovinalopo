"""QA y métricas preliminares de GeoJSON exportado por Overpass Turbo.
No reconstruye topología: el GeoJSON no conserva refs de nodos del grafo.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
from pyproj import Transformer
from shapely import transform
from shapely.geometry import box, shape

ROAD = set("motorway trunk primary secondary tertiary unclassified residential living_street service track road motorway_link trunk_link primary_link secondary_link tertiary_link".split())
WATER = set("river stream canal drain ditch wadi".split())
SERVICES = set("hospital clinic doctors fire_station police".split())
AREAS = {"consulta": [-.85, 38.32, -.68, 38.45], "nucleo": [-.825, 38.34, -.71, 38.43]}
PROJECT = Transformer.from_crs(4326, 25830, always_xy=True).transform


def linear_stats(items, bounds):
    clip = box(*bounds)
    n, m = 0, 0.0
    for _, g in items:
        cut = g.intersection(clip)
        length = transform(cut, PROJECT, interleaved=False).length
        if length > 0:
            n += 1
            m += length
    return {"elementos": n, "longitud_km": round(m / 1000, 6)}


def summarize(raw):
    d = json.loads(raw)
    if d.get("type") != "FeatureCollection" or not isinstance(d.get("features"), list) or not d["features"]:
        raise ValueError("GeoJSON vacío o inválido")
    if not d.get("timestamp"):
        raise ValueError("No consta fecha del fichero de Overpass Turbo")
    roads, water, services, bridges = [], [], [], []
    ids, invalid, skipped_road, skipped_water = set(), [], 0, 0
    geometry_counts, bridge_tags = Counter(), Counter()
    for f in d["features"]:
        p = f.get("properties") or {}
        oid = p.get("@id") or f.get("id")
        if not isinstance(oid, str) or not oid:
            raise ValueError("Falta ID OSM")
        if oid in ids:
            raise ValueError(f"ID OSM duplicado: {oid}")
        ids.add(oid)
        try:
            g = shape(f["geometry"])
            geometry_counts[g.geom_type] += 1
            if g.is_empty or not g.is_valid:
                raise ValueError("geometría inválida o vacía")
            if not (-180 <= g.bounds[0] <= g.bounds[2] <= 180 and -90 <= g.bounds[1] <= g.bounds[3] <= 90):
                raise ValueError("fuera de rango WGS84")
        except (ValueError, KeyError, TypeError) as exc:
            invalid.append({"id":oid,"motivo":str(exc)})
            continue
        if "bridge" in p:
            bridge_tags[str(p["bridge"])] += 1
        if p.get("highway") in ROAD:
            if g.geom_type in ("LineString","MultiLineString") and p.get("area") != "yes":
                roads.append((p,g))
                if str(p.get("bridge","")).lower() not in ("","no","false","0","unknown"):
                    bridges.append((p,g))
            else:
                skipped_road += 1
        if p.get("waterway") in WATER:
            if g.geom_type in ("LineString","MultiLineString") and p.get("area") != "yes":
                water.append((p,g))
            else:
                skipped_water += 1
        if p.get("amenity") in SERVICES or p.get("emergency") == "ambulance_station":
            services.append((p,g))
    return {
        "estado":"inventario_preliminar_no_topologico",
        "fuente":"OpenStreetMap; colaboradores OSM, ODbL 1.0; exportación Overpass Turbo",
        "timestamp_exportado":d["timestamp"],
        "sha256_original":hashlib.sha256(raw).hexdigest(),
        "bytes_original":len(raw),
        "n_features":len(ids), "duplicados":0, "geometrias_invalidas":invalid,
        "tipos_geometria":dict(geometry_counts),
        "vias_poligonos_u_otras_excluidas":skipped_road,
        "cauces_no_lineales_excluidos":skipped_water,
        "vias_por_clase":dict(sorted(Counter(p["highway"] for p,_ in roads).items())),
        "cauces_por_clase":dict(sorted(Counter(p["waterway"] for p,_ in water).items())),
        "candidatos_puente_viario_por_clase":dict(sorted(Counter(p["highway"] for p,_ in bridges).items())),
        "bridge_tags_todos_los_elementos":dict(bridge_tags),
        "servicios_por_tipo":dict(Counter(p.get("amenity",p.get("emergency")) for p,_ in services)),
        "vias_por_oneway_etiqueta":dict(Counter(p.get("oneway","sin_etiqueta") for p,_ in roads)),
        "vias_con_maxspeed_etiqueta":sum("maxspeed" in p for p,_ in roads),
        "vias_con_referencias_nodos_explicitas":sum(any(k in p for k in ("nodes","@nodes","osm_nodes")) for p,_ in roads),
        "crs_medicion":"EPSG:25830",
        "ambitos":{name:{"bbox_o_s_e_n":bounds,
                           "vias":linear_stats(roads,bounds),
                           "cauces":linear_stats(water,bounds),
                           "candidatos_puente_viario":linear_stats(bridges,bounds),
                           "servicios_intersectan":sum(g.intersects(box(*bounds)) for _,g in services)} for name,bounds in AREAS.items()},
        "notas":["Se mide longitud de líneas recortadas en EPSG:4326 y transformadas a EPSG:25830.",
                 "Las cifras son longitud de ejes OSM por way, no kilómetros únicos de carretera ni superficie de red.",
                 "Las etiquetas bridge identifican ways candidatos, no puentes físicos únicos, cotas o transitabilidad.",
                 "No se determina conectividad sin referencias originales de nodos OSM; el sentido y maxspeed requieren reglas explícitas.",
                 "Servicios sin verificación de actividad, entradas o disponibilidad. La ausencia de categorías no implica inexistencia."]
    }


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("raw",type=Path)
    p.add_argument("output",type=Path,help="Nuevo archivo JSON; no se sobrescribe")
    a=p.parse_args()
    result=summarize(a.raw.read_bytes())
    with a.output.open("x",encoding="utf-8") as f:
        json.dump(result,f,ensure_ascii=False,indent=2);f.write("\n")
    print(json.dumps(result,ensure_ascii=False,indent=2))
