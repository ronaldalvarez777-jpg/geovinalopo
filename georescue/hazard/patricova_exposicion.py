"""Intersección planimétrica de ejes OSM y peligrosidad PATRICOVA; no prueba de inundación vial."""
import argparse
import hashlib
import json
import sys
from pathlib import Path
from collections import Counter,defaultdict
from zipfile import ZipFile
import geopandas as gpd
from shapely import union_all
from shapely.geometry import box,LineString,Point,GeometryCollection
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"terrain"))
from mdt_nucleo import core_polygon,CRS
from cruce_red_mdt import source,T,classification,ROAD

def read_zip(p):
    with ZipFile(p) as f:
        names=f.namelist()
        shp=[n for n in names if n.lower().endswith(".shp")]
        if len(shp)!=1:raise ValueError("Se requiere una sola capa SHP")
        if not all(shp[0][:-4]+ext in names for ext in (".shx",".dbf",".prj")):
            raise ValueError("Shapefile incompleto")
    return gpd.read_file(f"zip://{p.resolve()}!{shp[0]}")

def prepare(gdf,poly):
    if gdf.crs is None or gdf.crs.to_string()!=CRS:raise ValueError("CRS inesperado")
    if not set(gdf["n_pelig"].unique())<=set(range(1,8)):raise ValueError("Nivel desconocido")
    if gdf.geometry.isna().any() or gdf.geometry.is_empty.any():raise ValueError("Geometría nula")
    if not gdf.geom_type.isin(["Polygon","MultiPolygon"]).all():raise ValueError("Geometría no poligonal")
    valid=gdf.geometry.is_valid
    # Invalid polygons are not silently repaired or discarded if they can intersect the study area.
    if any(box(*geom.bounds).intersects(poly) for geom in gdf.geometry[~valid]):
        raise ValueError("Geometría inválida potencialmente dentro del núcleo")
    near=gdf[valid & gdf.geometry.intersects(poly)].copy()
    levels={}
    for n in range(1,8):
        items=near[near.n_pelig==n]
        levels[n]=union_all([geom.intersection(poly) for geom in items.geometry])
    return levels,near,int((~valid).sum())

def length_overlap(line,poly):
    if poly.is_empty or not line.intersects(poly):return 0.0,False
    v=line.intersection(poly).length
    return float(v),True

def metric():
    return {"ways_longitud_positiva":0,"ways_solo_contacto":0,"longitud_m":0.0,"bridge_ways":0,"tunnel_ways":0}

def add(m,line,poly,cat):
    n,contact=length_overlap(line,poly)
    if n>0:
        m["ways_longitud_positiva"]+=1;m["longitud_m"]+=n
        m["bridge_ways"]+=int(cat in ("bridge","bridge_y_tunnel"))
        m["tunnel_ways"]+=int(cat in ("tunnel","bridge_y_tunnel"))
    elif contact:m["ways_solo_contacto"]+=1
    return n

def run(red,complemento,zipped,out):
    d,h=source(red);c,hc=source(complemento);poly=core_polygon()
    data=read_zip(zipped);levels,near,invalid=prepare(data,poly)
    allhaz=union_all(list(levels.values()))
    hydraulic=union_all([levels[n] for n in range(1,7)])
    metrics={str(n):metric() for n in levels}
    metrics["union_todos"]=metric();metrics["union_1_6"]=metric()
    combined={**{str(n):v for n,v in levels.items()},"union_todos":allhaz,"union_1_6":hydraulic}
    records=[];nodes={};length=0.
    for e in d["elements"]:
        tags=e.get("tags",{})
        if e["type"]!="way" or tags.get("highway") not in ROAD or tags.get("area")=="yes" or tags.get("golf")=="cartpath" or tags.get("golf_cart")=="designated":continue
        geom=e["geometry"];ids=e["nodes"]
        if len(geom)!=len(ids) or len(ids)<2:raise ValueError("Geometría OSM desalineada")
        for nid,p in zip(ids,geom):
            coord=(p["lon"],p["lat"])
            if nid in nodes and nodes[nid]!=coord:raise ValueError("Nodo contradictorio")
            nodes[nid]=coord
        x,y=T.transform([p["lon"] for p in geom],[p["lat"] for p in geom])
        line=LineString(zip(x,y)).intersection(poly)
        if line.length<=0:continue
        length+=line.length;cat=classification(tags)
        row={"way_id":e["id"],"clase":cat,"longitud_nucleo_m":line.length,"interseccion_m":{}}
        for key,g in combined.items():row["interseccion_m"][key]=add(metrics[key],line,g,cat)
        records.append(row)
    vados=[];ford_count=Counter()
    for e in c["elements"]:
        if e["type"]!="node" or e.get("tags",{}).get("ford")!="yes":continue
        coord=(e["lon"],e["lat"])
        if nodes.get(e["id"])!=coord:raise ValueError("Vado sin cotejo")
        p=Point(*T.transform(*coord))
        if not poly.covers(p):continue
        keys=[key for key,g in combined.items() if not g.is_empty and g.covers(p)]
        ford_count.update(keys);vados.append({"node_id":e["id"],"clases":keys})
    with zipped.open("rb") as f:sha=hashlib.file_digest(f,"sha256").hexdigest()
    stats={"estado":"exposicion_planimetrica_no_inundacion_vial","crs":CRS,
           "fuentes":{"patricova":"Generalitat Valenciana / ICV; PATRICOVA peligrosidad por inundación; ZIP suministrado",
                      "sha256_zip":sha,"osm":"OpenStreetMap colaboradores ODbL 1.0","sha256_red":h,"sha256_complemento":hc},
           "poligonos_totales":len(data),"poligonos_invalidos_fuera_nucleo":invalid,"poligonos_intersectan_nucleo":len(near),
           "poligonos_por_nivel_nucleo":{str(n):int((near.n_pelig==n).sum()) for n in levels},
           "area_nucleo_km2":poly.area/1e6,
           "area_por_nivel_km2":{key:g.area/1e6 for key,g in combined.items()},
           "ways_nucleo":len(records),"longitud_ejes_nucleo_m":length,
           "por_nivel":metrics,"vados_nucleo":len(vados),"vados_por_nivel":{key:ford_count[key] for key in combined},
           "metodo":"Recorte núcleo EPSG:25830; disolver polígonos por nivel y unión total; intersección exacta de ejes sin buffer; puntos vados covers; contactos de longitud cero separados.",
           "advertencias":["Niveles pueden superponerse; no sumar clases para obtener total. Nivel 7 geomorfológico no tiene periodo de retorno asignado.",
                           "Intersección horizontal no determina calado en calzada/tablero, cierre, riesgo ni transitabilidad.",
                           "Ausencia de intersección no implica ausencia de inundación. Cobertura de modelo y metadatos de estudio pendientes.",
                           "Los ways no son estructuras únicas. Se mantienen los ejes paralelos.",
                           "Los polígonos inválidos quedan fuera del núcleo según su envolvente; no se repararon."]}
    out.mkdir(parents=True,exist_ok=False)
    (out/"resumen.json").write_text(json.dumps(stats,ensure_ascii=False,indent=2)+"\n")
    (out/"ways_local.json").write_text(json.dumps(records,ensure_ascii=False))
    (out/"vados_local.json").write_text(json.dumps(vados,ensure_ascii=False))
    return stats

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("red","complemento","patricova","salida"):p.add_argument(name,type=Path)
    a=p.parse_args()
    print(json.dumps(run(a.red,a.complemento,a.patricova,a.salida),ensure_ascii=False,indent=2))
