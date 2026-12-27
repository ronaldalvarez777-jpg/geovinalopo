"""Descarga las fuentes públicas en una carpeta local de trabajo."""
from pathlib import Path
import urllib.request,ssl,certifi
folder=Path('datos')
folder.mkdir(exist_ok=True)
def fetch(url,name):
    with urllib.request.urlopen(url,context=ssl.create_default_context(cafile=certifi.where()),timeout=120) as resp:
        (folder/name).write_bytes(resp.read())
tile='Copernicus_DSM_COG_10_N38_00_W001_00_DEM'
fetch(f'https://copernicus-dem-30m.s3.amazonaws.com/{tile}/{tile}.tif','dem.tif')
for k in range(4,11):
    fetch(f'https://carto.icv.gva.es/arcgis/rest/services/tm_infraestructuras/ordenacion_territorial/MapServer/{k}/query?where=1%3D1&geometry=683000,4232000,707000,4268000&geometryType=esriGeometryEnvelope&inSR=25830&outSR=4326&outFields=*&f=geojson',f'p{k}.geojson')
