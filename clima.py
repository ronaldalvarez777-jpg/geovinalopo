from pathlib import Path
import numpy as np, geopandas as g, pandas as pd, rasterio as rio,json
from pyproj import Transformer
from rasterio.warp import reproject,Resampling
root=Path(__file__).parent
out=root/'docs'
import sys
src=Path(sys.argv[1]) if len(sys.argv)>1 else root
s=g.read_file(src/'secciones.gpkg').set_index('CUSEC')
b=pd.read_csv(src/'viviendas.csv',dtype={'CUSEC':str})
v=b.numberOfDwellings
b['peso']=v*b.CUSEC.map(s.ine)/v.groupby(b.CUSEC).transform('sum')
cx,cy=Transformer.from_crs(4326,25830,always_xy=True).transform(-.767,38.385)
b=b[np.hypot(b.x-cx,b.y-cy)<=1500].copy()
t=rio.open(out/'LST_C_2025.tif')
n=rio.open(out/'NDVI_2025.tif')
assert t.crs==n.crs=='EPSG:25830'
temp=t.read(1)
nd=np.full(t.shape,np.nan)
reproject(rio.band(n,1),nd,dst_transform=t.transform,dst_crs=t.crs,dst_nodata=np.nan,resampling=Resampling.average)
i,j=np.where(np.isfinite(temp)&np.isfinite(nd))
x,y=t.xy(i,j)
inside=np.hypot(np.asarray(x)-cx,np.asarray(y)-cy)<=1500
i,j=i[inside],j[inside]
x,y=t.xy(i,j)
cells=g.GeoDataFrame(dict(t=temp[i,j],n=nd[i,j],i=i,j=j),geometry=g.points_from_xy(x,y),crs=t.crs).sjoin(s[['geometry']],how='left')
assert cells.CUSEC.notna().all() and len(cells)==len(i)
p90=float(np.percentile(cells.t,90))
b['lst']=[float(z[0]) for z in t.sample(zip(b.x,b.y))]
b['valid']=b.peso*np.isfinite(b.lst)
b['hot']=b.valid*(b.lst>=p90)
areas=json.loads((out/'acceso.html').read_text().split('const [areas,roads,points]=')[1].split(';')[0])[0]
rows=[]
for k in ['Total']+[a[0] for a in areas]:
 c=cells if k=='Total' else cells[cells.CUSEC==k]
 h=b if k=='Total' else b[b.CUSEC==k]
 rows.append([k,len(c),c.t.median(),c.n.median(),c.n.corr(c.t) if len(c)>=30 else None,h.peso.sum(),h.valid.sum(),h.hot.sum()])
df=pd.DataFrame(rows,columns='seccion celdas lst_C ndvi pearson residentes con_dato en_p90'.split()).round(4)
print(df.iloc[0],p90,df.celdas.min(),df.nlargest(3,'en_p90').seccion.tolist())
df.to_csv(out/'clima.csv',index=False)
def raster(f):
 a=f.read(1)
 return [f.width,f.height,f.bounds.left-cx,cy-f.bounds.top,f.res[0],np.where(np.isfinite(a),np.round(a.astype(float),6),-999).flatten().tolist()]
data=[raster(t),raster(n),[a[:2] for a in areas],json.loads(df.to_json(orient='values')),p90,cells[['n','t']].round(4).values.tolist()]
(out/'clima.html').write_text((root/'clima.in').read_text().replace('DATOS',json.dumps(data,separators=(',',':'),allow_nan=False)))
