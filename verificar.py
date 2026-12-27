"""Controles de la edición publicada. Ejecutar sin la opción -O."""
from pathlib import Path
import pandas as pd,numpy as np,rasterio as rio,json
from sklearn.metrics import average_precision_score,roc_auc_score
from pyproj import Transformer
d=Path(__file__).parent/'docs'
def table(name):return pd.read_csv(d/(name+'.csv'))
def payload(name,key):
    return json.JSONDecoder().raw_decode((d/(name+'.html')).read_text().split(key,1)[1])[0]
areas=payload('acceso','const [areas,roads,points]=')[0]
p=sum(a[2] for a in areas)
counts=np.array([a[3] for a in areas]).sum(0)
cov=table('cobertura')
assert len(areas)==22 and len(cov)==18 and np.allclose(counts.round(),cov.personas_estimadas)
assert np.allclose((100*counts/p).round(1),cov.porcentaje)
assert (np.diff(counts.reshape(3,6),axis=0)>=0).all()
c=table('clima')
assert np.allclose(c.iloc[1:][['celdas','residentes','con_dato','en_p90']].sum(),c.iloc[0][['celdas','residentes','con_dato','en_p90']].astype(float),atol=.002)
assert abs(p-c.residentes.iloc[0])<.001
with rio.open(d/'veranos.tif') as f:
    z=f.read(masked=True).filled(np.nan).reshape(11,3,*f.shape)
    x,y=Transformer.from_crs(4326,25830,always_xy=True).transform(-.767,38.385)
    r,col=np.indices(f.shape)
    ok=(np.hypot(f.bounds.left+30*(col+.5)-x,f.bounds.top-30*(r+.5)-y)<=1500)
    ok &= np.isfinite(z).all(axis=(0,1))&(z[:,2]>=3).all(axis=0)
v=table('veranos')
assert (v.celdas_comunes==ok.sum()).all()
for j,field,tol in [(0,'mediana_NDVI',.000006),(1,'mediana_C',.00051),(2,'mediana_observaciones',.001)]:
    assert np.allclose(np.median(z[:,j,ok],axis=1),v[field],atol=tol,rtol=0)
g=table('cuadricula')
for a in table('espacial').itertuples():
    h=g[g.verano==a.verano]
    assert len(h)==284 and (h.grupo==1).sum()==a.calientes and (h.grupo==-1).sum()==a.frias
    assert np.array_equal(h.grupo,np.sign(h.gi_z)*(h.q<=.05))
def moran(x,y,t):
    dist=np.maximum(np.abs(np.subtract.outer(x,x)),np.abs(np.subtract.outer(y,y)))
    w=dist==1
    u=t-t.mean()
    return u@((w@u)/w.sum(1))/(u@u)
def block(a,i,j):
    b=a[i:,j:]
    m,n=np.array(b.shape)//5
    return b[:5*m,:5*n].reshape(m,5,n,5)
tests=[]
for i in range(5):
    for j in range(5):
        a,b=np.where(block(ok,i,j).all(axis=(1,3)))
        t=block(z[-1,1],i,j).mean(axis=(1,3))[a,b]
        tests.append([i*30,j*30,len(t),moran(a,b,t)])
assert abs(tests[0][-1]-table('espacial').moran.iloc[-1])<1e-5
pd.DataFrame(tests,columns=['sur_m','este_m','bloques','moran_2025']).round(6).to_csv(d/'sensibilidad.csv',index=False)
print('Moran',np.min(tests,0),np.max(tests,0))
with rio.open(d/'contraste.tif') as src:y,s=src.read()
for a in table('validacion').itertuples():
    sl=slice(50*(a.franja-1),50*a.franja) if a.franja else slice(None)
    t=y[sl].flatten();q=s[sl].flatten()
    assert len(t)==a.celdas and abs(t.mean()-a.proporcion)<1e-6
    assert abs(average_precision_score(t,q)-a.AP_modelo)<.00001
    assert abs(roc_auc_score(t,q)-a.ROC_AUC)<.00001
print('Cinco módulos comprobados')
