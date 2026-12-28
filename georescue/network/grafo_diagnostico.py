"""Grafo topológico de diagnóstico; no es una red transitable ni operativa."""
import argparse
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import networkx as nx
from pyproj import Transformer

ROAD = set("motorway trunk primary secondary tertiary unclassified residential living_street service track road motorway_link trunk_link primary_link secondary_link tertiary_link".split())
CRS = "EPSG:25830"
TRANSFORM = Transformer.from_crs(4326,25830,always_xy=True)
BBOX = (-.85,38.32,-.68,38.45)
CORE = (-.825,38.34,-.71,38.43)

def inside(lon,lat,bbox):
    w,s,e,n=bbox
    return w <= lon <= e and s <= lat <= n

def direction(tags):
    v=tags.get("oneway")
    if any(k.startswith("oneway") and ":conditional" in k for k in tags):
        return (), "condicional_sin_modelizar"
    if v in ("yes","1","true"): return (1,), "explicito_directo"
    if v == "-1": return (-1,), "explicito_inverso"
    if v in ("no","0","false"): return (1,-1), "explicito_bidireccional"
    if v is not None: return (), "sentido_desconocido"
    if tags.get("junction") == "roundabout" or tags.get("highway") == "motorway":
        return (1,), "implicito_rotonda_o_motorway"
    return (1,-1), "bidireccional_hipotesis"

def access(tags):
    if any(":conditional" in k and k.split(":")[0] in ("access","vehicle","motor_vehicle","motorcar") for k in tags):
        return "condicional_sin_modelizar"
    for k in ("motorcar","motor_vehicle","vehicle","access"):
        if k in tags:
            return f"{k}={tags[k]}"
    return "sin_etiqueta_no_verificado"

def load_graph(raw):
    d=json.loads(raw)
    if not isinstance(d,dict) or d.get("remark") or not isinstance(d.get("elements"),list) or not d["elements"]:
        raise ValueError("JSON original incompleto o vacío")
    stamp=d.get("osm3s",{}).get("timestamp_osm_base")
    if not stamp: raise ValueError("Falta fecha de la base OSM")
    g=nx.MultiDiGraph(crs=CRS, source_timestamp=stamp)
    phys=nx.MultiGraph()
    seen=set(); coords={}; issues=[]; exclusions=Counter(); directions=Counter(); accesses=Counter(); source_counts=Counter()
    for e in d["elements"]:
        key=(e.get("type"),e.get("id"))
        if key in seen: raise ValueError(f"Elemento OSM duplicado {key}")
        seen.add(key)
        t=e.get("tags",{})
        if e.get("type")!="way" or t.get("highway") not in ROAD: continue
        source_counts["ways_highway"]+=1
        if t.get("area")=="yes":
            exclusions["area_yes"]+=1; continue
        if t.get("golf")=="cartpath" or t.get("golf_cart")=="designated":
            exclusions["golf_cartpath"]+=1; continue
        ids=e.get("nodes",[]); geom=e.get("geometry",[])
        if len(ids)<2 or len(ids)!=len(geom) or not all(isinstance(n,int) for n in ids):
            raise ValueError(f"Referencias/geom incompatibles en way {e['id']}")
        for n,p in zip(ids,geom):
            lon,lat=float(p["lon"]),float(p["lat"])
            if not (math.isfinite(lon) and math.isfinite(lat) and -180<=lon<=180 and -90<=lat<=90):
                raise ValueError(f"Coordenadas inválidas en nodo {n}")
            if n in coords and coords[n]!=(lon,lat):
                raise ValueError(f"Coordenadas contradictorias para nodo {n}")
            coords[n]=(lon,lat)
        source_counts["ways_candidatos"]+=1
        moves,reason=direction(t); directions[reason]+=1
        acc=access(t); accesses[acc]+=1
        for i,(u,v) in enumerate(zip(ids,ids[1:])):
            if u==v or coords[u]==coords[v]:
                issues.append({"way_id":e["id"],"segment_index":i,"tipo":"longitud_cero"});continue
            base=f"{e['id']}:{i}"; a,b=TRANSFORM.transform(*coords[u]),TRANSFORM.transform(*coords[v])
            length=math.hypot(a[0]-b[0],a[1]-b[1])
            phys.add_edge(u,v,key=base,length_m=length,way_id=e["id"])
            for node,xy in ((u,a),(v,b)):
                lon,lat=coords[node];g.add_node(node,lon=lon,lat=lat,x=xy[0],y=xy[1],in_consulta=inside(lon,lat,BBOX),in_nucleo=inside(lon,lat,CORE))
            data={"way_id":e["id"],"segment_index":i,"length_m":length,"direction_rule":reason,"access_status":acc,
                  "highway":t["highway"],"bridge":t.get("bridge",""),"tunnel":t.get("tunnel",""),"layer":t.get("layer",""),
                  "oneway":t.get("oneway",""),"maxspeed":t.get("maxspeed",""),"turn_restrictions":"no_evaluadas"}
            for mv in moves:
                a,b=(u,v) if mv==1 else (v,u)
                g.add_edge(a,b,key=f"{base}:{mv}",**data)
    if not phys.number_of_edges(): raise ValueError("No hay segmentos válidos")
    weak=sorted((len(c) for c in nx.weakly_connected_components(g)),reverse=True)
    strong=sorted((len(c) for c in nx.strongly_connected_components(g)),reverse=True)
    same_xy=Counter(coords.values())
    summary={"estado":"grafo_diagnostico_no_transitable","fuente":"OpenStreetMap; colaboradores OSM, ODbL 1.0; JSON original Overpass",
             "timestamp_osm_base":stamp,"sha256_original":hashlib.sha256(raw).hexdigest(),
             "elementos_osm":len(seen),"crs":CRS,"vias":dict(source_counts),"exclusiones":dict(exclusions),
             "nodos_grafo":g.number_of_nodes(),"nodos_dentro_consulta":sum(a["in_consulta"] for _,a in g.nodes(data=True)),
             "nodos_dentro_nucleo":sum(a["in_nucleo"] for _,a in g.nodes(data=True)),
             "segmentos_fisicos_topologicos":phys.number_of_edges(),"arcos_dirigidos":g.number_of_edges(),
             "longitud_ejes_completos_km":round(sum(a["length_m"] for _,_,a in phys.edges(data=True))/1000,6),
             "componentes_debiles":len(weak),"componente_debil_mayor_nodos":weak[0],
             "componentes_fuertes":len(strong),"componente_fuerte_mayor_nodos":strong[0],
             "ubicaciones_con_varios_ids_no_fusionadas":sum(v>1 for v in same_xy.values()),
             "reglas_sentido_por_way":dict(directions),"acceso_por_way":dict(accesses),
             "segmentos_longitud_cero_excluidos":issues,
             "relaciones_restriccion_en_respuesta":sum(e.get("type")=="relation" and e.get("tags",{}).get("type")=="restriction" for e in d["elements"]),
             "advertencias":["Grafo de diagnóstico incluye restricciones explícitas como atributos; no las elimina ni certifica circulación.",
                              "Sentidos sin etiqueta se modelizan según hipótesis documentadas; restricciones de giro y barreras no se han obtenido ni evaluado.",
                              "Longitud de ways completos sin recortar; incluye prolongaciones fuera del área de consulta. No equivale al inventario recortado.",
                              "Nodos OSM compartidos definen conexiones; no se unen cruces geométricos o coordenadas iguales con IDs distintos.",
                              "No está validado para rutas operativas, accesibilidad real ni emergencias."]}
    return g,summary


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("raw",type=Path);p.add_argument("output",type=Path)
    p.add_argument("--graphml",action="store_true",help="Guardar grafo local, no publicar sin revisión de licencia")
    a=p.parse_args()
    graph,summary=load_graph(a.raw.read_bytes())
    a.output.mkdir(parents=True,exist_ok=False)
    (a.output/"resumen.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    if a.graphml: nx.write_graphml(graph,a.output/"grafo.graphml")
    print(json.dumps(summary,ensure_ascii=False,indent=2))
