"""Mosaico MDT02 y pendiente del terreno en el núcleo exploratorio; no riesgo ni rasante viaria."""
import argparse
import hashlib
import json
import math
from pathlib import Path
from contextlib import ExitStack
from itertools import combinations
import numpy as np
import rasterio
from rasterio.features import geometry_mask
from rasterio.merge import merge
from rasterio.windows import from_bounds
from pyproj import Transformer
from shapely.geometry import Polygon, mapping

CORE=(-.825,38.34,-.71,38.43)
CRS="EPSG:25830"
NODATA=-32767.
RES=2.

def core_polygon():
    w,s,e,n=CORE
    t=Transformer.from_crs(4326,25830,always_xy=True)
    # Densify edges rather than projecting only four corners.
    xy=[]
    for a,b in [((w,s),(e,s)),((e,s),(e,n)),((e,n),(w,n)),((w,n),(w,s))]:
        for f in np.linspace(0,1,101,endpoint=False):
            xy.append(t.transform(a[0]+f*(b[0]-a[0]),a[1]+f*(b[1]-a[1])))
    return Polygon(xy)

def aligned_bounds(bounds, origin, padding=RES):
    l,b,r,t=bounds
    x,y=origin
    down=lambda a,o:o+RES*math.floor((a-o)/RES)
    up=lambda a,o:o+RES*math.ceil((a-o)/RES)
    return (down(l-padding,x),down(b-padding,y),up(r+padding,x),up(t+padding,y))

def slope_degrees(z, valid, res=RES):
    """Central differences: dz/dx, dz/dy; require all 3×3 cells valid."""
    if z.shape != valid.shape or z.ndim!=2 or min(z.shape)<3 or res<=0:
        raise ValueError("Invalid slope input")
    out=np.full(z.shape,NODATA,dtype=np.float32)
    ok=np.ones((z.shape[0]-2,z.shape[1]-2),dtype=bool)
    for i in range(3):
        for j in range(3):
            ok &= valid[i:i+ok.shape[0],j:j+ok.shape[1]]
    dx=(z[1:-1,2:]-z[1:-1,:-2])/(2*res)
    dy=(z[2:,1:-1]-z[:-2,1:-1])/(2*res)
    interior=out[1:-1,1:-1]
    interior[ok]=np.degrees(np.arctan(np.hypot(dx[ok],dy[ok])))
    return out

def stats(values):
    if not values.size:return {"n":0}
    return {"n":int(values.size),"min":float(values.min()),"max":float(values.max()),
            "media":float(values.mean(dtype=np.float64)),
            "p50":float(np.percentile(values,50)),"p95":float(np.percentile(values,95))}

def validate(ds):
    d0=ds[0]
    for d in ds:
        if (d.crs is None or d.crs.to_string()!=CRS or d.count!=1 or d.res!=(RES,RES)
                or d.transform.b!=0 or d.transform.d!=0 or d.transform.e!=-RES or d.nodata!=NODATA
                or d.units!=('metre',)):
            raise ValueError(f"Tesela incompatible: {d.name}")
        for offset in ((d.transform.c-d0.transform.c)/RES,(d.transform.f-d0.transform.f)/RES):
            if not math.isclose(offset,round(offset),abs_tol=1e-8):
                raise ValueError("Teselas no alineadas")

def overlap(a,b,bounds):
    l=max(a.bounds.left,b.bounds.left,bounds[0]);r=min(a.bounds.right,b.bounds.right,bounds[2])
    s=max(a.bounds.bottom,b.bounds.bottom,bounds[1]);n=min(a.bounds.top,b.bounds.top,bounds[3])
    if r<=l or n<=s:return None
    bb=(l,s,r,n)
    va=a.read(1,window=from_bounds(*bb,a.transform).round_offsets().round_lengths(),masked=True)
    vb=b.read(1,window=from_bounds(*bb,b.transform).round_offsets().round_lengths(),masked=True)
    if va.shape!=vb.shape:raise ValueError("Solape no alineado")
    ok=~np.ma.getmaskarray(va)&~np.ma.getmaskarray(vb)&np.isfinite(va.data)&np.isfinite(vb.data)
    delta=np.abs(va.data[ok]-vb.data[ok])
    return {"teselas":[Path(a.name).name,Path(b.name).name],"diferencia_absoluta_m":stats(delta),
            "diferencia_mayor_1m":int((delta>1).sum())}

def run(paths,out):
    out.mkdir(parents=True,exist_ok=False)
    source=[]
    paths=sorted(paths,key=lambda p:p.name)
    seen=set()
    unique=[]
    for p in paths:
        with p.open('rb') as f:h=hashlib.file_digest(f,'sha256').hexdigest()
        if h in seen:continue
        seen.add(h);unique.append(p);source.append({"archivo":p.name,"sha256":h})
    if not unique:raise ValueError("Sin teselas")
    poly=core_polygon()
    with ExitStack() as stack:
        ds=[stack.enter_context(rasterio.open(p)) for p in unique]
        validate(ds)
        bounds=aligned_bounds(poly.bounds,(ds[0].transform.c,ds[0].transform.f))
        overlaps=[o for a,b in combinations(ds,2) if (o:=overlap(a,b,bounds)) is not None]
        arr,aff=merge(ds,bounds=bounds,res=RES,nodata=NODATA,dtype='float32',method='first')
    z=arr[0]; valid=np.isfinite(z)&(z!=NODATA)
    mask=geometry_mask([mapping(poly)],out_shape=z.shape,transform=aff,invert=True)
    ok=mask&valid
    slopes=slope_degrees(z,valid)
    slopeok=mask&np.isfinite(slopes)&(slopes!=NODATA)
    summary={"estado":"diagnostico_terreno_no_rasante_no_inundacion","fuente":"MDT02 segunda cobertura CNIG/IGN; CC-BY 4.0 scne.es 2015-2021",
             "fuentes":source,"crs":CRS,"res_m":RES,"bbox_nucleo_wgs84":CORE,
             "bounds_mosaico":bounds,"shape":z.shape,"area_pixeles_nucleo_km2":float(mask.sum()*RES**2/1e6),
             "pixeles_nucleo":int(mask.sum()),"elevacion_m":stats(z[ok]),"pendiente_grados":stats(slopes[slopeok]),
             "pendiente_clases_grados":{f"{a:g}-{b:g}":int(((slopes[slopeok]>=a)&(slopes[slopeok]<b)).sum()) for a,b in [(0,5),(5,15),(15,30),(30,90)]},
             "solapes":overlaps,"metodo":"Primera tesela válida por orden lexicográfico; rejilla original alineada, sin remuestreo; núcleo por centro de píxel; margen 1 píxel para derivadas; diferencias centrales, 3×3 válido.",
             "advertencias":["Cotas y pendientes de suelo, no tablero ni rasante vial.","No se valida inundabilidad ni circulación.","Solapes comparados sin ajuste; revisar diferencias y metadatos de adquisición antes de uso operativo.","No rellena nodata ni extrapola fuera del núcleo."]}
    profile=dict(driver='GTiff',height=z.shape[0],width=z.shape[1],count=1,dtype='float32',
                 crs=CRS,transform=aff,nodata=NODATA,compress='deflate',tiled=True)
    for filename,data,validmask,unit in [('mdt_nucleo.tif',z,ok,'metre'),('pendiente_nucleo.tif',slopes,slopeok,'degree')]:
        with rasterio.open(out/filename,'w',**profile) as d:
            d.write(np.where(validmask,data,NODATA).astype(np.float32),1)
            d.set_band_unit(1,unit)
    (out/'resumen.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
    return summary

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("salida",type=Path);p.add_argument("teselas",type=Path,nargs="+")
    a=p.parse_args()
    print(json.dumps(run(a.teselas,a.salida),ensure_ascii=False,indent=2))
