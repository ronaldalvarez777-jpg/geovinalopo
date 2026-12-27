from pathlib import Path
import numpy as np,rasterio as rio,json,csv
from pyproj import Transformer
d=Path(__file__).parent/'docs'
a=rio.open(d/'veranos.tif')
assert a.count==33 and a.crs=='EPSG:25830'
data=a.read(masked=True).filled(np.nan).reshape(11,3,*a.shape)
cx,cy=Transformer.from_crs(4326,25830,always_xy=True).transform(-.767,38.385)
i,j=np.indices(a.shape)
x,y=a.xy(i.ravel(),j.ravel())
inside=(np.hypot(x-cx,y-cy)<=1500).reshape(a.shape)
valid=np.isfinite(data).all(axis=1)&(data[:,2]>=3)&inside
common=valid.all(axis=0)
print(inside.sum(),common.sum())
rows=[]
maps=[]
for k,img in enumerate(data):
 nd,t,n=img[:,common]
 assert np.all(abs(nd)<=1) and np.all(n==np.floor(n)) and t.max()<80
 rows.append([2015+k,round(float(np.median(t)),3),round(float(np.median(nd)),5),float(np.median(n)),int(valid[k].sum()),int(common.sum())])
 print(rows[-1])
 maps.append([np.where(common,np.rint(layer*factor),-9999).astype(int).flatten().tolist() for layer,factor in zip(img[1::-1],[100,10000])])
with open(d/'veranos.csv','w') as f:
 w=csv.writer(f);w.writerow(['verano','mediana_C','mediana_NDVI','mediana_observaciones','celdas_validas','celdas_comunes']);w.writerows(rows)
(d/'veranos.html').write_text((d.parent/'veranos.in').read_text().replace('DATOS',json.dumps([rows,maps,a.width,a.height],separators=(',',':'))))
