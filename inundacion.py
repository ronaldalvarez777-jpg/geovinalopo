from pathlib import Path
import json,sys,numpy as np,pandas as pd,geopandas as g,rasterio as rio
from rasterio.warp import reproject,Resampling
from rasterio.features import rasterize
from scipy.ndimage import uniform_filter,minimum_filter,maximum_filter
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import average_precision_score,roc_auc_score
from pyproj import Transformer
d=Path(__file__).parent/'docs'
src=Path(sys.argv[1])
tr=rio.transform.from_origin(681500,4269500,30,30)
z=np.full((1300,900),np.nan,dtype='float32')
with rio.open(src/'dem.tif') as f:
 reproject(rio.band(f,1),z,dst_transform=tr,dst_crs=25830,resampling=Resampling.bilinear)
assert np.isfinite(z).all()
def blocks(t):
 return t[50:-50,50:-50].reshape(300,4,200,4).mean((1,3)).flatten()
slope=np.hypot(*np.gradient(z,30))
features={'pendiente':blocks(slope)}
for k in (9,25,81):
 low=minimum_filter(z,k)
 features['altura_'+str(k)]=blocks(z-low)
 features['posicion_'+str(k)]=blocks(z-uniform_filter(z,k))
 features['rango_'+str(k)]=blocks(maximum_filter(z,k)-low)
X=pd.DataFrame(features)
shapes=[]
for k in range(4,11):
 f=src/f'p{k}.geojson'
 assert not json.loads(f.read_text()).get('exceededTransferLimit')
 geo=g.read_file(f)
 if len(geo):shapes.extend(geo.to_crs(25830).geometry.make_valid())
Y=rasterize(shapes,out_shape=(300,200),transform=rio.transform.from_origin(683000,4268000,120,120)).flatten()
r,c=np.indices((300,200)).reshape(2,-1)
score=np.zeros(len(Y))
rows=[]
def metrics(mask):
 y=Y[mask]
 return [len(y),y.mean(),average_precision_score(y,-X.pendiente.values[mask]),average_precision_score(y,score[mask]),roc_auc_score(y,score[mask])]
for i in range(6):
 test=r//50==i
 train=(r<i*50-10)|(r>=(i+1)*50+10)
 model=RandomForestClassifier(n_estimators=100,min_samples_leaf=20,max_depth=14,random_state=42,n_jobs=4)
 model.fit(X[train],Y[train])
 score[test]=model.predict_proba(X[test])[:,1]
 rows.append([i+1,*metrics(test)])
rows.append([0,*metrics(r>=0)])
print(rows)
pd.DataFrame(rows,columns='franja celdas proporcion AP_pendiente AP_modelo ROC_AUC'.split()).round(6).to_csv(d/'validacion.csv',index=False)
with rio.open(d/'contraste.tif','w',driver='GTiff',crs=25830,transform=rio.transform.from_origin(683000,4268000,120,120),width=200,height=300,dtype='float32',count=2,compress='deflate') as f:
 f.write(np.stack((Y,score)).reshape(2,300,200).astype('float32'))
 f.descriptions=('PATRICOVA_presencia','RF_indice_fuera_de_muestra')
po=[]
for name,lon,lat in [('Novelda',-.767,38.385),('Elda',-.796,38.478),('Aspe',-.768,38.346),('Elche',-.698,38.267)]:
 x,y=Transformer.from_crs(4326,25830,always_xy=True).transform(lon,lat)
 po.append([name,(x-683000)/120,(4268000-y)/120])
payload=[rows,Y.tolist(),np.rint(score*1000000).astype(int).tolist(),po]
(d/'inundacion.html').write_text((d.parent/'inundacion.in').read_text().replace('DATOS',json.dumps(payload,separators=(',',':'))))
