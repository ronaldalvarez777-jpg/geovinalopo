from analizar import base,xy,graph,origin,dist,groups
import geopandas as g
import pandas as pd
import shapely as sh
import numpy as np
s=g.read_file(base/'secciones.gpkg').set_index('CUSEC')
b=pd.read_csv(base/'viviendas.csv',dtype={'CUSEC':str})
v=b.numberOfDwellings
b['peso']=v*b.CUSEC.map(s.ine)/v.groupby(b.CUSEC).transform('sum')
assert np.isclose(b.peso.sum(),26448)
b=b[np.hypot(b.x-origin[0],b.y-origin[1])<=1500].copy()
nodes=list(graph)
tree=sh.STRtree(sh.points([xy[n] for n in nodes]))
pts=sh.points(b.x,b.y)
idx=tree.nearest(pts)
gap=sh.distance(pts,tree.geometries[idx])
d=np.array([[m.get(nodes[k],np.inf) for m in dist] for k in idx])+gap[:,None]
print(len(b),b.peso.sum(),gap.max(),np.isfinite(d).all())
d=np.column_stack([d,d.max(axis=1)])
rows=[]
for speed in [4,4.5,5]:
    for j,label in enumerate(groups+['Cinco categorías']):
        ok=d[:,j]<=speed*250
        n=b.peso[ok].sum()
        rows.append([speed,label,round(n),round(n*100/b.peso.sum(),1)])
        if speed==4.5:b['acceso'+str(j)]=b.peso*ok
print(rows)
pd.DataFrame(rows,columns=['km_h','destino','personas_estimadas','porcentaje']).to_csv(base/'cobertura.csv',index=False)
s=s.join(b.groupby('CUSEC')[['peso']+['acceso'+str(i) for i in range(6)]].sum()).fillna(0)
s['pct5']=100*s.acceso5/s.peso.replace(0,np.nan)
s.to_file(base/'resultados.gpkg',driver='GPKG',index=True)
