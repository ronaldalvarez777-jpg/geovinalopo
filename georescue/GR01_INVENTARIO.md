# GR-01 — Inventario preliminar obtenido

**28/12/2026.** El usuario entregó una exportación GeoJSON de Overpass Turbo (timestamp de origen 2026-12-28T22:55:20Z). Se analizaron los datos reales; no se sube el archivo original al repositorio. La atribución de la información es © colaboradores de OpenStreetMap, ODbL 1.0. El hash y métricas detalladas están en GR01_METRICAS.json. La correspondencia exacta con una respuesta original Overpass no puede comprobarse sin el JSON original.

| Indicador | Rectángulo consulta | Núcleo piloto |
|---|---:|---:|
| Elementos viarios lineales | 4.918 | 3.037 |
| Longitud de ejes OSM recortados (km) | 1.201,262 | 657,393 |
| Elementos de cauce lineales | 156 | 47 |
| Longitud de cauces (km) | 105,862 | 46,463 |
| Vías etiquetadas bridge=yes | 75 | 49 |
| Longitud de vías con bridge=yes (km) | 2,509 | 1,569 |
| Registros de servicios que intersectan ámbito | 15 | 12 |

QA: 5.094 elementos; 5.074 líneas, 11 polígonos, 9 puntos; 0 IDs duplicados, 0 geometrías inválidas. Cinco polígonos con highway se excluyeron de la medición viaria. Los 83 registros con etiqueta bridge incluyen 8 acueductos sobre cauces: no son puentes viarios. Las 75 vías con bridge=yes no equivalen a 75 estructuras físicas únicas. Las longitudes son sumas de ejes independientes de OSM proyectadas en EPSG:25830 tras recorte geográfico; no son kilómetros de carretera única, ni una red conectada verificada.

Servicios candidatos: 7 consultorios, 6 registros de policía y 2 clínicas según etiquetas OSM. No aparecen hospitales, bomberos o ambulancias en este archivo; no se afirma que no existan. Verificar entradas, actividad y límites de consulta, buscar fuentes oficiales y destino exterior.

Sentidos: 1.413 vías oneway=yes; 14 oneway=-1; 121 oneway=no; 3.370 sin etiqueta. Solo 222 vías tienen maxspeed. La ausencia de etiquetas no equivale automáticamente a circulación bidireccional ni velocidad determinada (p. ej. rotondas); aplicar reglas explícitas validadas. No se hallaron referencias de nodos originales en las propiedades de los 4.918 elementos lineales. No reconstruir conectividad uniendo intersecciones geométricas sin distinguir puentes, túneles y niveles. Se necesita el JSON original Overpass con nodes[] y geometría (o una extracción PBF/OSM equivalente).

Reproducción desde raíz del repositorio con las dependencias ya fijadas y Python 3.12:

```sh
python -m unittest discover -s georescue/tests -v
python georescue/sources/resumen_geojson.py "/ruta/al/export.geojson" /ruta/nueva/resumen.json
```

Resultado: cuatro pruebas sintéticas del resumen y nueve del parser original superadas (13 en total). El archivo de métricas procede del dato suministrado; los tests no se confunden con observaciones geográficas.

## Estado de cierre
GR-01 sigue abierta: exportación preliminar recibida y medible, pero falta topología original, cotejo con inventario oficial o inspección de puentes, verificación de servicios, cobertura funcional y confirmación de teselas MDT/LiDAR. No se inicia la simulación hasta cerrar estas puertas de validación.

**Actualización 29/12/2026:** se recibió el JSON original con nodes[] y geometría; los 5.094 identificadores coinciden. El diagnóstico topológico está en [GR02_DIAGNOSTICO.md](GR02_DIAGNOSTICO.md). El inventario sigue siendo preliminar y no se valida la transitabilidad.
