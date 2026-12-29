"""Comparación planimétrica SNCZI T100 vs PATRICOVA. No calcula calados ni cierres."""
import argparse
import hashlib
import json
from pathlib import Path
from collections import Counter
from zipfile import ZipFile
from osgeo import ogr, gdal
from pyproj import Transformer
ogr.UseExceptions()
CORE=(-.825,38.34,-.71,38.43)
ROAD=set("motorway trunk primary secondary tertiary unclassified residential living_street service track road motorway_link trunk_link primary_link secondary_link tertiary_link".split())
T=Transformer.from_crs(4326,25830,always_xy=True)

def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def point(x,y):
    p=ogr.Geometry(ogr.wkbPoint);p.AddPoint_2D(x,y);return p

def line(coords):
    l=ogr.Geometry(ogr.wkbLineString)
    for x,y in coords:l.AddPoint_2D(x,y)
    return l

def polygon(coords):
    ring=ogr.Geometry(ogr.wkbLinearRing)
    for x,y in coords:ring.AddPoint_2D(x,y)
    ring.CloseRings()
    p=ogr.Geometry(ogr.wkbPolygon);p.AddGeometry(ring);return p

def core():
    w,s,e,n=CORE;xy=[]
    for a,b in [((w,s),(e,s)),((e,s),(e,n)),((e,n),(w,n)),((w,n),(w,s))]:
        for i in range(101):
            f=i/101;xy.append(T.transform(a[0]+f*(b[0]-a[0]),a[1]+f*(b[1]-a[1])))
    return polygon(xy)

def polygon_parts(g):
    if g is None or g.IsEmpty():return
    typ=ogr.GT_Flatten(g.GetGeometryType())
    if typ==ogr.wkbPolygon:yield g
    elif typ in (ogr.wkbMultiPolygon,ogr.wkbGeometryCollection):
        for i in range(g.GetGeometryCount()):yield from polygon_parts(g.GetGeometryRef(i))

def dissolve(geoms):
    m=ogr.Geometry(ogr.wkbMultiPolygon)
    for g in geoms:
        for p in polygon_parts(g):m.AddGeometry(p)
    return m.UnionCascaded() if m.GetGeometryCount() else m

def length(g):
    if g is None or g.IsEmpty():return 0.
    typ=ogr.GT_Flatten(g.GetGeometryType())
    if typ==ogr.wkbLineString:return g.Length()
    if typ in (ogr.wkbMultiLineString,ogr.wkbGeometryCollection):
        return sum(length(g.GetGeometryRef(i)) for i in range(g.GetGeometryCount()))
    return 0.

def layer(path,name=None):
    ds=ogr.Open(str(path),0)
    if ds is None:raise ValueError("No se pudo abrir la fuente")
    lyr=ds.GetLayerByName(name) if name else ds.GetLayer()
    if lyr is None:raise ValueError("No se encuentra la capa")
    s=lyr.GetSpatialRef()
    if s is None or s.GetAuthorityCode(None)!="25830":raise ValueError("Se requiere EPSG:25830")
    return ds,lyr

def t100(path,poly):
    ds,lyr=layer(path,"snczi_t100_nucleo")
    meta=lyr.GetMetadata()
    geoms=[];records=[];ids=set()
    for f in lyr:
        g=f.GetGeometryRef();ident=f.GetField("id_zona")
        if not ident or ident in ids:raise ValueError("Identificador ausente o repetido")
        ids.add(ident)
        if f.GetField("tipo_zona")!="Q Periodo de retorno T100":raise ValueError("Escenario distinto de T100")
        if g is None or g.IsEmpty() or not g.IsValid():raise ValueError("Geometría T100 inválida")
        if ogr.GT_Flatten(g.GetGeometryType()) not in (ogr.wkbPolygon,ogr.wkbMultiPolygon):raise ValueError("Geometría no poligonal")
        c=g.Intersection(poly);geoms.append(c)
        records.append({"id_zona":ident,"rio":f.GetField("rio"),"hipotesis":f.GetField("hipotesis"),
                        "fecha_apro":f.GetField("fecha_apro"),"area_recortada_km2":c.GetArea()/1e6})
    if not records:raise ValueError("Capa T100 vacía")
    return dissolve(geoms),records,meta

def patricova(path,poly):
    with ZipFile(path) as z:
        names=[n for n in z.namelist() if n.lower().endswith(".shp")]
    if len(names)!=1:raise ValueError("Se requiere un SHP")
    ds,lyr=layer("/vsizip/"+str(path.resolve())+"/"+names[0])
    geoms=[];hyd=[];counts=Counter()
    for f in lyr:
        g=f.GetGeometryRef()
        if g is None or g.IsEmpty():raise ValueError("Geometría PATRICOVA nula")
        x0,x1,y0,y1=g.GetEnvelope()
        envelope=polygon([(x0,y0),(x1,y0),(x1,y1),(x0,y1)])
        if not envelope.Intersects(poly):continue
        if not g.IsValid():raise ValueError("Geometría PATRICOVA inválida cercana")
        if not g.Intersects(poly):continue
        n=f.GetField("n_pelig")
        if n not in range(1,8):raise ValueError("Nivel PATRICOVA inesperado")
        c=g.Intersection(poly);geoms.append(c);counts[int(n)]+=1
        if n!=7:hyd.append(c)
    return dissolve(geoms),dissolve(hyd),dict(counts)

def osm(path):
    d=json.loads(path.read_bytes())
    if d.get("remark") or not d.get("osm3s",{}).get("timestamp_osm_base"):raise ValueError("OSM parcial o sin fecha")
    if len({(e["type"],e["id"]) for e in d["elements"]})!=len(d["elements"]):raise ValueError("IDs duplicados")
    return d

def class_way(t):
    b=t.get("bridge") not in (None,"no","false","0");u=t.get("tunnel") not in (None,"no","false","0")
    return b,u

def compare(red,complemento,gpkg,zipfile,out):
    poly=core()
    s,features,meta=t100(gpkg,poly)
    p,h,levels=patricova(zipfile,poly)
    common=s.Intersection(p)
    masks={"snczi_t100":s,"patricova_todos":p,"patricova_1_6":h,"comun_snczi_patricova":common,
           "solo_snczi":s.Difference(p),"solo_patricova":p.Difference(s),"union":s.Union(p)}
    metrics={k:{"ways":0,"longitud_m":0.,"bridge_ways":0,"tunnel_ways":0,"vados":0,"ways_contacto_puntual":0} for k in masks}
    d=osm(red);c=osm(complemento);nodes={};total=0.;nw=0;nv=0;rows=[]
    for e in d["elements"]:
        t=e.get("tags",{})
        if e["type"]!="way" or t.get("highway") not in ROAD or t.get("area")=="yes" or t.get("golf")=="cartpath" or t.get("golf_cart")=="designated":continue
        if len(e["geometry"])!=len(e["nodes"]) or len(e["nodes"])<2:raise ValueError("Geometría no alineada")
        coords=[(v["lon"],v["lat"]) for v in e["geometry"]]
        for nid,coord in zip(e["nodes"],coords):
            if nid in nodes and nodes[nid]!=coord:raise ValueError("Coordenadas contradictorias")
            nodes[nid]=coord
        l=line([T.transform(*coord) for coord in coords]).Intersection(poly)
        v=length(l)
        if v<=0:continue
        total+=v;nw+=1;b,u=class_way(t)
        row={"way_id":e["id"],"longitud_nucleo_m":v,"interseccion_m":{}}
        for key,g in masks.items():
            n=0.
            if not g.IsEmpty() and l.Intersects(g):
                n=length(l.Intersection(g));m=metrics[key]
                if n>0:
                    m["longitud_m"]+=n;m["ways"]+=1;m["bridge_ways"]+=int(b);m["tunnel_ways"]+=int(u)
                else:m["ways_contacto_puntual"]+=1
            row["interseccion_m"][key]=n
        rows.append(row)
    for e in c["elements"]:
        if e["type"]!="node" or e.get("tags",{}).get("ford")!="yes":continue
        coord=(e["lon"],e["lat"])
        if nodes.get(e["id"])!=coord:raise ValueError("Vado sin cotejo")
        x=point(*T.transform(*coord))
        if not poly.Intersects(x):continue
        nv+=1
        for key,g in masks.items():
            if not g.IsEmpty() and g.Intersects(x):metrics[key]["vados"]+=1
    for key,g in masks.items():metrics[key]["area_km2"]=g.GetArea()/1e6
    result={"estado":"comparacion_planimetrica_no_validacion_hidraulica","crs":"EPSG:25830",
            "fuentes":{"snczi":"© Ministerio para la Transición Ecológica y el Reto Demográfico",
                       "gpkg_sha256":sha(gpkg),"url":meta.get("SOURCE_URL"),"fecha_descarga":meta.get("SOURCE_TIMESTAMP_UTC"),
                       "patricova":"Generalitat Valenciana / ICV","patricova_sha256":sha(zipfile),
                       "osm":"© colaboradores OpenStreetMap ODbL 1.0","red_sha256":sha(red),"complemento_sha256":sha(complemento)},
            "motor":{"gdal":gdal.VersionInfo("RELEASE_NAME"),"geos":f"{ogr.GetGEOSVersionMajor()}.{ogr.GetGEOSVersionMinor()}"},
            "snczi_registros":features,"patricova_poligonos_por_nivel":levels,"area_nucleo_km2":poly.GetArea()/1e6,
            "ways_nucleo":nw,"longitud_ejes_nucleo_m":total,"vados_nucleo":nv,"comparacion":metrics,
            "advertencias":["Los escenarios PATRICOVA y T100 no equivalen. Comparación de geometrías cartografiadas, no evaluación de exactitud.",
                           "El archivo T100 es un recorte; sin respuesta original ni conteo total de la API no se certifica exhaustividad de la descarga ni cobertura hidráulica.",
                           "Estudios de distinta fecha e hipótesis; no se suman polígonos solapados.",
                           "Las geometrías de diferencia incluyen bordes compartidos; conteos de objetos no son aditivos, tampoco los vados en límites.",
                           "No se determina calado en calzada/tablero, riesgo, cierre ni tránsito."]}
    out.mkdir(parents=True,exist_ok=False)
    (out/"resumen.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n")
    (out/"ways_local.json").write_text(json.dumps(rows,ensure_ascii=False))
    return result

if __name__=="__main__":
    a=argparse.ArgumentParser(description=__doc__)
    for n in ("red","complemento","gpkg","patricova","salida"):a.add_argument(n,type=Path)
    p=a.parse_args();print(json.dumps(compare(p.red,p.complemento,p.gpkg,p.patricova,p.salida),ensure_ascii=False,indent=2))
