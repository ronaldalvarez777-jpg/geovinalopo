# GR-03 — Cruce exploratorio de terreno y ejes viarios del núcleo

29/12/2026. Fuente: colaboradores OSM, ODbL 1.0; obra derivada MDT02 CC-BY 4.0 scne.es 2015-2021. Fechas y hashes originales y de rásteres en GR03_CRUCE_RED_MDT.json. No red operativa ni estudio hidráulico.

## Método
Reutilizar filtros de vías de GR-02 (excluir area=yes y caminos de golf); utilizar way y geometría original, sin imponer sentidos o accesos. Proyectar a EPSG:25830, intersectar eje con el polígono densificado del núcleo. Dividir cada parte en intervalos iguales de longitud máxima 2 m; tomar el valor de la celda que contiene su punto medio. Ponderar cada muestra por longitud del intervalo. No sumar arcos dirigidos de ida/vuelta; sí pueden existir ejes paralelos, dobles calzadas y duplicaciones de representación. Mantener clases bridge y tunnel separadas de ways sin tales etiquetas; no puede inferirse rasante a partir del terreno. Los nodos ford=yes del segundo JSON se cotejan por ID y coordenadas, respetando la discrepancia temporal de las instantáneas. Nodos de vados muestreados individualmente y medias sin ponderación por distancia.

## Resultados
| Clase | Ways intersectados | km de ejes recortados | Pendiente media del terreno en eje (°) |
|---|---:|---:|---:|
| Sin etiquetas bridge/tunnel | 2967 | 653,127 | 4,049 |
| Bridge | 49 | 1,569 | 6,918 |
| Tunnel | 13 | 0,287 | 19,794 |
| Total | 3029 | 654,984 | — |

35,48 m de intervalos de muestreo sin dato válido (borde de máscara), no rellenados. Longitud válida total aproximada 654,948 km; no es longitud transitable acreditada. Los 49 ways bridge no son 49 estructuras únicas; las pendientes sobre y bajo estructuras no son pendientes de circulación. 26 de los 66 nodos ford=yes están en el núcleo, los 40 restantes fuera. Todos los 26 tienen muestra válida de elevación y de pendiente. Cota de terreno mínima 176,197 m y máxima 402,910 m; media 289,518 m; pendiente de terreno media 6,283°. Ninguno de estos valores acredita calado, peligrosidad o estado de paso.

## Reproducción
```sh
python -m unittest discover -s georescue/tests -v
python georescue/terrain/cruce_red_mdt.py /ruta/export.json '/ruta/export (1).json' /ruta/mdt_nucleo.tif /ruta/pendiente_nucleo.tif /ruta/nueva-salida
```
Salida: resumen.json, ways_local.json, vados_local.json; los dos últimos se conservan localmente, no se publican junto al repositorio. 41 pruebas sintéticas aprobadas, incluidas 4 nuevas para clases de estructuras, muestras ponderadas, nodata y bordes, y cálculo de media. Las pruebas no sustituyen contraste externo.

## Siguiente
Contrastar inventario y cruces viario-cauces con PATRICOVA/SNCZI; identificar infraestructura y accesos reales. Utilizar LiDAR y perfiles longitudinales para verificar rasante y tablero; considerar errores posicionales y verticales. La franja oriental del ámbito ampliado permanece pendiente. No cerrar GR-01/02 ni simular rutas/cierres hasta validar requisitos correspondientes.
