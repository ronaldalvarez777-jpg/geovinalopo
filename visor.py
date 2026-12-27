from poblacion import *
from analizar import project,points
import json
from shapely import Point
def coord(p):
    return f'{round(p[0]-origin[0])},{round(origin[1]-p[1])}'
def path(g):
    if g.is_empty:return ''
    if hasattr(g,'geoms'):return ''.join(map(path,g.geoms))
    return ''.join('M'+' '.join(map(coord,r.coords))+'Z' for r in [g.exterior,*g.interiors])
areas=[]
for code,row in s.iterrows():
    geom=row.geometry.intersection(Point(origin).buffer(1500,quad_segs=128))
    if geom.is_empty:continue
    mask=(b.CUSEC==code).values
    counts=[float(b.peso[mask & (d[:,j]<=speed*250)].sum()) for speed in [4,4.5,5] for j in range(6)]
    areas.append([code,path(geom),row.peso,counts])
streets=''.join('M'+coord(xy[a])+' '+coord(xy[z]) for a,z in graph.edges)
poi=[[i,name,coord(project(x,y))] for i,name,x,y,*_ in points if np.linalg.norm(np.subtract(project(x,y),origin))<=1500]
assert np.isclose(sum(a[2] for a in areas),b.peso.sum())
payload=json.dumps([areas,streets,poi],ensure_ascii=False).replace('<','\\u003c')
(base/'acceso.html').write_text((base/'visor.html.in').read_text().replace('DATA_JSON',payload))
print(len(areas),len(poi))
