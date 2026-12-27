"""Moran global, Getis-Ord Gi* y modelo de error espacial para Novelda."""
from pathlib import Path
import numpy as np, pandas as pd, rasterio, json
from pyproj import Transformer
d=Path(__file__).parent/'docs'
rng=np.random.default_rng(2025)
with rasterio.open(d/'veranos.tif') as src:
    data=src.read(masked=True).filled(np.nan).reshape(11,3,*src.shape)
    cx,cy=Transformer.from_crs(4326,25830,always_xy=True).transform(-.767,38.385)
    r,c=np.indices(src.shape)
    x,y=src.xy(r.ravel(),c.ravel())
    ok=(np.hypot(x-cx,y-cy)<=1500).reshape(src.shape)&np.isfinite(data).all(axis=(0,1))&(data[:,2]>=3).all(axis=0)
    # Bloques completos de 5 x 5 píxeles desde la esquina NO del ráster.
    def blocks(v):
        return v[...,:100,:100].reshape(*v.shape[:-2],20,5,20,5).swapaxes(-2,-3)
    i,j=np.where(blocks(ok).all(axis=(-1,-2)))
    xx,yy=src.xy(i*5+2,j*5+2)
vals=blocks(data[:,:2])[:,:,i,j].mean(axis=(-1,-2))
N=len(i)
A=(np.maximum(abs(i[:,None]-i),abs(j[:,None]-j))==1).astype(float)
deg=A.sum(1)
assert deg.min()>0 and np.isfinite(vals).all()
W=A/deg[:,None]
eig=np.linalg.eigvalsh(A/np.sqrt(deg[:,None]*deg))
def moran(v):
    z=v-v.mean()
    return z@(W@z)/(z@z)
def fit(t,nd):
    X=np.column_stack([np.ones(N),nd*10])
    wt,wx=W@t,W@X
    def profile(lam):
        u,v=t-lam*wt,X-lam*wx
        beta=np.linalg.lstsq(v,u,rcond=None)[0]
        e=u-v@beta
        ll=np.log1p(-lam*eig).sum()-N/2*np.log(e@e/N)
        return ll,lam,beta[1],moran(e)
    ols=profile(0)
    best=max(profile(k/1000) for k in range(-990,991,5))
    assert abs(best[1])<.99
    return ols[2],best[2],best[1],ols[3],best[3]
B=9999
perms=np.stack([rng.permutation(N) for _ in range(B)])
summary=[];grid=[]
for year,(nd,t) in enumerate(vals,2015):
    z=t-t.mean()
    observed=moran(t)
    Z=z[perms]
    lag=Z@W.T
    null=(Z*lag).sum(1)/(z@z)
    p=(1+(null>=observed).sum())/(B+1)
    # Gi* binario con autocontigüidad y permutación total bilateral.
    scale=t.std()*np.sqrt((deg+1)*(N-deg-1)/(N-1))
    gi=(A@z+z)/scale
    sim=(lag*deg+Z)/scale
    pv=(1+(abs(sim)>=abs(gi)-1e-10).sum(0))/(B+1)
    order=pv.argsort()
    q=np.empty(N)
    q[order]=np.minimum.accumulate((pv[order]*N/np.arange(1,N+1))[::-1])[::-1].clip(max=1)
    group=np.where(q<=.05,np.sign(gi),0).astype(int)
    summary.append([year,observed,p,(group==1).sum(),(group==-1).sum(),*fit(t,nd)])
    grid.extend(zip([year]*N,i,j,xx,yy,t,nd,gi,pv,q,group))
s=pd.DataFrame(summary,columns='verano moran p calientes frias ols sem lambda I_residuo_ols I_innovacion_sem'.split())
g=pd.DataFrame(grid,columns='verano fila columna este norte lst_C ndvi gi_z p q grupo'.split())
assert len(g)==N*11 and g.duplicated(['verano','fila','columna']).sum()==0
s.round(7).to_csv(d/'espacial.csv',index=False)
g.round(7).to_csv(d/'cuadricula.csv',index=False)
print(N,s.round(4).to_string(index=False))
payload=[s.values.tolist(),g[['fila','columna','lst_C','ndvi','gi_z','q','grupo']].round(6).values.reshape(11,N,7).tolist()]
(d/'espacial.html').write_text((d.parent/'espacial.in').read_text().replace('DATOS',json.dumps(payload,separators=(',',':'))))
