from pathlib import Path
import geopandas as g
import csv
root=Path(__file__).parent
src=root/'datos'
s=g.read_file(src/'SECC_CE_20240101.shp',where="CUMUN='03093'")[['CUSEC','geometry']]
p={r[2][:10]:int(r[5].replace('.','')) for r in csv.reader(open(src/'30841.csv',encoding='utf-8-sig'),delimiter=';') if (r[2] or not r[1]) and r[5] and r[0].startswith('03093 ') and r[3:5]==['Población','2024']}
s['ine']=s.CUSEC.map(p)
print(s.ine.sum(),p[''])
b=g.read_file(src/'A.ES.SDGC.BU.03093.building.gml').to_crs(s.crs)
b=b[b.numberOfDwellings>0].copy()
b.geometry=b.representative_point()
b=b.sjoin(s,how='left')
print(len(b),b.CUSEC.isna().sum())
missing=b.CUSEC.isna()
near=b[missing][['geometry']].sjoin_nearest(s,distance_col='gap')
print(near.gap.tolist())
b.loc[missing,'CUSEC']=near.CUSEC
assert not b.CUSEC.isna().any() and s.ine.sum()==p[''] and len(s)==22
b['x']=b.geometry.x
b['y']=b.geometry.y
b[['CUSEC','x','y','numberOfDwellings']].to_csv(root/'viviendas.csv',index=False)
s.to_file(root/'secciones.gpkg',driver='GPKG')
