import json, math, html
from pathlib import Path
import folium
import networkx as nx
from pyproj import Transformer

base = Path(__file__).resolve().parent
data = json.loads((base/'red.json').read_text())
assert not data.get('remark')
items = data['elements']
project = Transformer.from_crs(4326,25830,always_xy=True).transform
center = (-0.767,38.385)
origin = project(*center)
coords = {e['id']:(e['lon'],e['lat']) for e in items if e['type']=='node'}
xy = {k:project(*v) for k,v in coords.items()}
graph = nx.Graph()
for e in items:
    tags = e.get('tags',{})
    if e['type']=='way' and 'highway' in tags and tags.get('area')!='yes':
        for a,b in zip(e['nodes'],e['nodes'][1:]):
            graph.add_edge(a,b,weight=math.dist(xy[a],xy[b]))
import csv
groups=['Farmacias','Educación','Supermercados','Parques','Centre Sanitari Integrat']
points=[]
for e in items+json.loads((base/'servicios.json').read_text())['elements']:
    t=e.get('tags',{})
    name=t.get('name','Sin nombre')
    if name in ['TEDi','Pepco','Ecoparque','Escenario Glorieta','Entrada Parque de la Garrova']: continue
    if t.get('amenity')=='pharmacy': i=0
    elif t.get('amenity')=='school': i=1
    elif t.get('shop')=='supermarket': i=2
    elif t.get('leisure')=='park': i=3
    elif name=='Centre Sanitari Integrat Novelda': i=4
    else: continue
    p=e.get('center',e)
    pt=project(p['lon'],p['lat'])
    n=min(graph,key=lambda k:math.dist(pt,xy[k]))
    points.append((i,name,p['lon'],p['lat'],n,round(math.dist(pt,xy[n]),3),e['type']+'/'+str(e['id'])))
with (base/'destinos.csv').open('w') as f:
    writer=csv.writer(f)
    writer.writerow(['grupo','nombre','lon','lat','nodo','enlace_m','osm'])
    for i,*row in points: writer.writerow([groups[i],*row])
dist=[]
for i in range(5):
    for j,_,_,_,n,gap,_ in points:
        if i==j: graph.add_edge('inicio',n,weight=min(gap,graph.get_edge_data('inicio',n,{'weight':math.inf})['weight']))
    dist.append(nx.single_source_dijkstra_path_length(graph,'inicio'))
    graph.remove_node('inicio')
def local(p):return [round(p[0]-origin[0]),round(origin[1]-p[1])]
lines=[]
features=[]
totals=[0]*6
total=0
for a,b,length in graph.edges(data='weight'):
    if not length or math.dist([(x+y)/2 for x,y in zip(xy[a],xy[b])],origin)>1500:continue
    times=[(min(d.get(a,math.inf),d.get(b,math.inf))+length/2)/75 for d in dist]
    flags=[v<=15 for v in times]
    count=sum(flags)
    total+=length
    for i,ok in enumerate(flags+[count==5]):totals[i]+=length*ok
    lines.append([*local(xy[a]),*local(xy[b]),count,*map(int,flags)])
    props=dict(zip(['farm_min','edu_min','super_min','parque_min','csi_min'],[round(v,5) if math.isfinite(v) else None for v in times]))
    props.update(n15=count,metros=length)
    features.append(dict(type='Feature',properties=props,geometry=dict(type='LineString',coordinates=[coords[a],coords[b]])))
(base/'red15.geojson').write_text(json.dumps(dict(type='FeatureCollection',features=features)))
stats=[round(v*100/total,1) for v in totals]
print(total,len(lines),stats,[sum(p[0]==i for p in points) for i in range(5)],max(p[5] for p in points))
assert len(lines)==4026 and stats[0]==86.2
dots=[[*local(project(x,y)),i,name] for i,name,x,y,*_ in points]
(base/'Novelda15.html').write_text((base/'plantilla.html').read_text().replace('DATOS_JSON',json.dumps([lines,dots,groups,stats]).replace('<','\\u003c')))
