# GR-04 — SNCZI T100 y comparación planimétrica con PATRICOVA

29/12/2026. Fuente: © Ministerio para la Transición Ecológica y el Reto Demográfico. GeoPackage SNCZI_T100_Novelda.gpkg suministrado/guardado por el usuario; SHA-256 b4e915951050a6b4efc79082dc82348b116ad31332b95d7340b32cf53b3a39fd. Metadatos de capa: consulta API OGC Features, colección agua:Zi_laminas_q100, bbox=-0.825,38.34,-0.71,38.43, limit=100; timestamp 2026-12-29T09:33:04.409Z. Catálogo oficial: https://www.miteco.gob.es/es/cartografia-y-sig/ide/descargas/agua/zi-lamina.html . La API no pudo verificarse independientemente en esta ejecución; el GPKG no contiene la respuesta original ni número total de resultados de la API. No afirmar completitud. Fuente PATRICOVA y OSM de GR-04 anterior; atribución y hashes en JSON.

## Inventario y QA
Capa snczi_t100_nucleo, EPSG:25830, cinco MultiPolygon válidos, IDs únicos, tipo_zona Q Periodo de retorno T100, hipótesis Q100 régimen alterado. Estudios de distintas fechas (atributos de aprobación en 1996, 1998 y 2011). Son extensiones cartografiadas, no calados. La suma de superficies individuales no equivale a unión si existen solapes. La ausencia de datos fuera de polígonos no acredita seguridad. Se reutiliza el núcleo GR-03, 100,3936 km²; recorte adicional y disolución de geometrías por fuente. Se comparan SNCZI T100, unión PATRICOVA 1–7 y unión 1–6, intersección, diferencias y unión de ambas fuentes. Bordes compartidos pueden contar en ambos conjuntos para puntos y ejes coincidentes; conteos de objetos no aditivos. Mantener ways bridge/tunnel separados; no inferir calados en tablero.

## Resultados
| Fuente/operación | Área (km²) | Ways con longitud positiva | Km de eje | Ways bridge | Vados OSM |
|---|---:|---:|---:|---:|---:|
| SNCZI T100 | 2,4474 | 208 | 17,3460 | 29 | 3 |
| PATRICOVA 1–7 | 13,5175 | 530 | 73,8012 | 35 | 16 |
| PATRICOVA 1–6 | 6,6751 | 371 | 43,8477 | 32 | 9 |
| Zona común | 2,1607 | 180 | 14,6346 | 29 | 2 |
| Solo SNCZI | 0,2867 | 72 | 2,7114 | 2 | 1 |
| Solo PATRICOVA | 11,3568 | 425 | 59,1665 | 10 | 14 |
| Unión ambas | 13,8042 | 558 | 76,5125 | 35 | 17 |

Longitud total del universo 654,984 km, 3.029 ways, 26 vados. Unión longitudinal = 11,68 % de ejes del núcleo. Coincidencia de 14,635 km no es validación independiente ni prueba de cierre. Diferencias reflejan escenarios, extensión, fechas y metodologías no equivalentes. Cero niveles 2, 4 y 5 PATRICOVA en núcleo; se reproducen los resultados anteriores hasta tolerancia numérica usando un segundo motor GEOS mediante GDAL/OGR.

## Reproducción
Entorno actual: Python con bindings GDAL 3.10.3, GEOS 3.13 y pyproj. El entorno virtual anterior no se conservó tras reiniciar; se usa el GDAL del sistema. Cinco nuevas pruebas sintéticas aprobadas de disolución, partición longitudinal, contacto, núcleo y estructuras. No se ha vuelto a ejecutar la suite anterior (45 pruebas previamente aprobadas) por falta de sus dependencias en este entorno. Para ejecutar este módulo de forma aislada:
```sh
python3 -m unittest discover -s georescue/tests -p test_snczi_t100.py -v
python3 georescue/hazard/snczi_t100.py /ruta/export.json '/ruta/export (1).json' /ruta/SNCZI_T100_Novelda.gpkg /ruta/output.zip /ruta/nueva-salida
```
Genera resumen.json y ways_local.json; no publicar originales ni registros completos. Solo resultados agregados, metodología y código.

## Pendiente
Recuperar consulta original con numberMatched/numberReturned y paginación si procede; solicitar T10/T500 y calados cuando estén disponibles. Verificar fecha, cobertura y comparabilidad hidráulica. No presentar simulaciones como predicciones, validar tablero y rasante LiDAR y restricciones de acceso/giro antes de rutas o cierres.
