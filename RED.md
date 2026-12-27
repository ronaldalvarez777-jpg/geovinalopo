# GeoVinalopó · Novelda a 15 minutos

Abre Novelda15.html sin conexión y selecciona una categoría. En QGIS abre red15.geojson y clasifica por n15 (0 a 5). Los campos terminados en _min representan minutos. destinos.csv incluye coordenadas WGS84 y distancia al nodo en metros.

Con Python 3.12 en esta carpeta ejecuta

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python analizar.py
```

## Interpretación

El 30,8 % de la longitud analizada permite alcanzar al menos un destino de cada categoría en desplazamientos independientes de hasta 15 minutos desde el mismo origen. No mide una ruta conjunta ni cobertura poblacional. El único destino sanitario elegido es el Centre Sanitari Integrat. Su cobertura del 34 % limita el resultado combinado.

Se conservan 8 registros de farmacia, 11 de enseñanza (incluida la de adultos), 15 de supermercado, 33 de parque y 1 sanitario. Son registros OSM, con posibles duplicados. Se excluyeron por nombre TEDi, Pepco, Ecoparque, Escenario Glorieta y Entrada Parque de la Garrova por posibles errores de clasificación o duplicidad. Se excluyeron consultas individuales. Se requiere validación local.

## Método reproducible

consulta.txt y servicios.txt documentan las descargas red.json y servicios.json. Radio de consulta de 2700 m alrededor de 38.385 N, 0.767 O. Se ponderan por longitud los 4026 segmentos con punto medio dentro de 1500 m. Se usa una red bidireccional filtrada por etiquetas de acceso, en ETRS89 / UTM 30N. Dijkstra calcula el recorrido mínimo por categoría desde los nodos conectados a los destinos. Se suma medio segmento al mínimo de sus extremos y se divide por 75 m/min. El umbral se aplica antes de redondear.

Los enlaces rectos al nodo más próximo desde puntos o centros de cajas envolventes alcanzan 107,3 m. Pueden cruzar barreras. Revisar entradas reales, aceras, pendientes y horarios antes de proponer intervenciones. El mapa muestra puntos interiores y el cálculo admite destinos exteriores.

Datos del 27/12/2026 © [colaboradores de OpenStreetMap](https://www.openstreetmap.org/copyright). Bases originales y derivadas bajo [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
