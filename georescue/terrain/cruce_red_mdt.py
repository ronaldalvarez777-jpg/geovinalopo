"""Cruce exploratorio de ejes OSM y terreno MDT02; no rasante ni riesgo hidráulico."""
import argparse
import hashlib
import json
import math
from collections import defaultdict
from pathlib import Path
import numpy as np
import rasterio
from shapely import line_interpolate_point,get_coordinates
from shapely.geometry import LineString,Point
from pyproj import Transformer
from mdt_nucleo import core_polygon, CRS, RES, NODATA
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"network"))
from grafo_diagnostico import ROAD

T=Transformer.from_crs(4326,25830,always_xy=True)

def digest(path):
    with path.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()

def source(path):
    raw=path.read_bytes()
    d=json.loads(raw)
    if d.get("remark") or not isinstance(d.get("elements"),list) or not d.get("osm3s",{}).get("timestamp_osm_base"):
        raise ValueError("Respuesta OSM parcial o sin fecha")
    ids=[(e["type"],e["id"]) for e in d["elements"]]
    if len(set(ids))!=len(ids):raise ValueError("IDs duplicados")
    return d,hashlib.sha256(raw).hexdigest()

def classification(tags):
    b=tags.get("bridge") not in (None,"no","false","0")
    t=tags.get("tunnel") not in (None,"no","false","0")
    return "bridge_y_tunnel" if b and t else "bridge" if b else "tunnel" if t else "sin_etiqueta_bridge_tunnel"

def linear_parts(geom):
    if geom.geom_type=="LineString" and geom.length>0:yield geom
    elif hasattr(geom,"geoms"):
        for g in geom.geoms:yield from linear_parts(g)

def midpoint_samples(line,step=RES):
    if step<=0 or line.length<=0:raise ValueError("Longitud o paso inválido")
    n=math.ceil(line.length/step);w=line.length/n
    return get_coordinates(line_interpolate_point(line,(np.arange(n)+.5)*w)),np.full(n,w)

def values_at(array,aff,xy):
    col,row=(~aff)*(xy[:,0],xy[:,1])
    c=np.floor(col).astype(int);r=np.floor(row).astype(int)
    ok=(r>=0)&(c>=0)&(r<array.shape[0])&(c<array.shape[1])
    v=np.full(len(xy),np.nan,dtype=float);v[ok]=array[r[ok],c[ok]]
    v[(v==NODATA)|~np.isfinite(v)]=np.nan
    return v

def weighted_summary(v,w):
    ok=np.isfinite(v)
    if not ok.any():return {"n":0,"longitud_muestreada_m":0.0}
    a=v[ok];weights=w[ok]
    return {"n":int(ok.sum()),"longitud_muestreada_m":float(weights.sum()),
            "min":float(a.min()),"max":float(a.max()),"media_ponderada_longitud":float(np.average(a,weights=weights))}

def validate_rasters(z,s):
    if not (z.crs==s.crs and z.crs.to_string()==CRS and z.res==s.res==(RES,RES)
            and z.transform==s.transform and z.shape==s.shape and z.nodata==s.nodata==NODATA
            and z.units==("metre",) and s.units==("degree",)):
        raise ValueError("Rásteres no compatibles")

def run(red,complemento,mdt,pendiente,out):
    d,h=source(red);c,hc=source(complemento);poly=core_polygon()
    with rasterio.open(mdt) as dz,rasterio.open(pendiente) as ds:
        validate_rasters(dz,ds); z=dz.read(1);s=ds.read(1);aff=dz.transform
    accum=defaultdict(list);records=[];vados=[];ford_out=0;ford_mismatch=0;road_nodes={}
    for e in d["elements"]:
        tags=e.get("tags",{})
        if e["type"]!="way" or tags.get("highway") not in ROAD or tags.get("area")=="yes" or tags.get("golf")=="cartpath" or tags.get("golf_cart")=="designated":continue
        geom=e["geometry"];ids=e["nodes"]
        if len(geom)!=len(ids) or len(ids)<2:raise ValueError("Geometría OSM desalineada")
        for nid,p in zip(ids,geom):
            coords=(p["lon"],p["lat"])
            if nid in road_nodes and road_nodes[nid]!=coords:raise ValueError("Nodo OSM contradictorio")
            road_nodes[nid]=coords
        x,y=T.transform([p["lon"] for p in geom],[p["lat"] for p in geom])
        line=LineString(zip(x,y))
        if not poly.intersects(line):continue
        parts=list(linear_parts(line.intersection(poly)))
        if not parts:continue
        points,weights=zip(*(midpoint_samples(p) for p in parts))
        xy=np.concatenate(points);w=np.concatenate(weights);zz=values_at(z,aff,xy);ss=values_at(s,aff,xy)
        cat=classification(tags)
        m={"way_id":e["id"],"clase":cat,"longitud_m":float(w.sum()),"muestras":len(w),
           "elevacion":weighted_summary(zz,w),"pendiente_terreno":weighted_summary(ss,w)}
        records.append(m);accum[cat].append((zz,ss,w))
    for e in c["elements"]:
        if e["type"]!="node" or e.get("tags",{}).get("ford")!="yes":continue
        coords=(e["lon"],e["lat"])
        if road_nodes.get(e["id"])!=coords:ford_mismatch+=1;continue
        xy=np.array([T.transform(*coords)])
        if not poly.covers(Point(*xy[0])):ford_out+=1;continue
        zz=values_at(z,aff,xy)[0];ss=values_at(s,aff,xy)[0]
        vados.append({"node_id":e["id"],"suelo_m":float(zz) if np.isfinite(zz) else None,
                      "pendiente_terreno_grados":float(ss) if np.isfinite(ss) else None})
    groups={}
    for cat,rows in accum.items():
        zz,ss,w=(np.concatenate(v) for v in zip(*rows))
        groups[cat]={"ways":len(rows),"longitud_recortada_km":float(w.sum()/1000),
                     "elevacion_suelo_m":weighted_summary(zz,w),"pendiente_terreno_grados":weighted_summary(ss,w)}
    fz=[v["suelo_m"] for v in vados if v["suelo_m"] is not None]
    fs=[v["pendiente_terreno_grados"] for v in vados if v["pendiente_terreno_grados"] is not None]
    summary={"estado":"diagnostico_suelo_en_ejes_no_rasante_no_inundacion","crs":CRS,
             "fuentes":{"osm":"OpenStreetMap colaboradores ODbL 1.0","red_sha256":h,"complemento_sha256":hc,
                        "fecha_red":d["osm3s"]["timestamp_osm_base"],"fecha_complemento":c["osm3s"]["timestamp_osm_base"],
                        "mdt":"Obra derivada MDT02 CC-BY 4.0 scne.es 2015-2021",
                        "mdt_sha256":digest(mdt),
                        "pendiente_sha256":digest(pendiente)},
             "ways_nucleo":len(records),"clases":groups,"vados_osm":{"en_nucleo":len(vados),"fuera_nucleo":ford_out,
             "sin_cotejo":ford_mismatch,"elevacion_suelo_m":weighted_summary(np.array(fz),np.ones(len(fz))),
             "pendiente_terreno_grados":weighted_summary(np.array(fs),np.ones(len(fs)))},
             "metodo":"Ejes de ways candidatos recortados al núcleo, intervalos iguales de longitud <=2 m y muestra central por vecino más próximo de celda. Pesos por longitud de intervalo; no elimina doble calzada ni ways paralelos. Se mantienen por separado puentes y túneles. No se asigna rasante.",
             "advertencias":["Los nodos ford=yes no acreditan vados físicos independientes ni su transitabilidad.",
             "El MDT de suelo bajo puentes y sobre túneles no representa la cota de circulación.",
             "La pendiente del terreno no mide pendiente longitudinal de carretera. Sin clasificación de peligrosidad.",
             "Sin relleno de nodata; muestras de bordes cercanas a máscara pueden ser inválidas.",
             "Para vados las medias son por registro, no por longitud. Las etiquetas ausentes no prueban ausencia de estructuras."]}
    # Remove length field from point stats, where weighting by length has no meaning.
    for key in ("elevacion_suelo_m","pendiente_terreno_grados"):
        f=summary["vados_osm"][key];f.pop("longitud_muestreada_m",None)
        if "media_ponderada_longitud" in f:f["media"]=f.pop("media_ponderada_longitud")
    out.mkdir(parents=True,exist_ok=False)
    (out/"resumen.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2)+"\n")
    (out/"ways_local.json").write_text(json.dumps(records,ensure_ascii=False))
    (out/"vados_local.json").write_text(json.dumps(vados,ensure_ascii=False))
    return summary

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("red","complemento","mdt","pendiente","salida"):p.add_argument(name,type=Path)
    a=p.parse_args()
    print(json.dumps(run(a.red,a.complemento,a.mdt,a.pendiente,a.salida),ensure_ascii=False,indent=2))
