# GR-03 — Inventario inicial MDT02

29/12/2026. Fuente: CNIG/IGN, MDT02 segunda cobertura, archivo suministrado por el usuario `MDT02-ETRS89-HU30-0871-3-COB2 (1).tif`. Licencia y metadatos de vuelo y referencia vertical pendientes de confirmar en la ficha individual. Original fuera del repositorio.

- SHA-256: `6f514d4dad66c8e21df57146c9b74d8859ba37ecf29fc9da48e783fafca2e900`.
- GeoTIFF, EPSG:25830, Float32, unidades de banda metre, AREA_OR_POINT=Point, paso 2 × 2 m, 7445 × 4853 píxeles, nodata=-32767.
- Extensión UTM: (687283, 4244923, 702173, 4254629). Rasterio: 36.130.585 píxeles válidos (100 %), elevación mínima 160,023 m y máxima 701,614 m.
- Intersección del polígono rectangular de estudio reproyectado por sus cuatro vértices a EPSG:25830 con extensión de tesela: núcleo 87,4005 %, consulta 65,0535 %. Aproximación geométrica, no porcentaje de población ni red viaria.

Falta completar mosaico al norte, este y sur; comprobar geometría, resolución, alineación, nodata, alturas de referencia y fechas de las teselas restantes. No calcular pendientes ni perfiles representativos de todo el piloto hasta verificar cobertura. MDT de suelo no acredita altura del tablero de puentes; contrastar con LiDAR, inventario y campo.

Referencia de producto: https://centrodedescargas.cnig.es/CentroDescargas/modelos-digitales-elevaciones

## Actualización: cobertura de las teselas recibidas

Tres teselas relevantes y una al oeste fuera del piloto; el duplicado 0870-4 tiene SHA-256 idéntico. Todas EPSG:25830 y 2 m.

| Tesela | SHA-256 | Píxeles válidos / total | Extensión UTM (oeste,sur,este,norte) |
|---|---|---|---|
| 0871-1 | 64f904f3fb33bb7de944c33900bc025ff514c476a2e6572ef79329674d2425f5 | 36106635 / 36106635 | 687067,4254171,701941,4263881 |
| 0893-1 | 2e0823fe730e07c90effd764ce5beb49232a55de4eb25c9175e22929458d91e6 | 36169032 / 36169409 | 687499,4235675,702405,4245381 |
| 0870-4 | 6f622f5c3c4b5d75a07ca6fa6c67bd1a2447db4a4aae1127be75be49d51af3ee | 35987643 / 35987643 | 672731,4244599,687605,4254277 |

Unión de extensiones: núcleo 100 %, rectángulo de consulta 96,6718 %. Franja este pendiente de 7,1345 km². Cotejo espacial de nodos del grafo: 23.251/23.251 en núcleo, 41.371/42.576 dentro del rectángulo de consulta (no implica muestras válidas). Falta mosaico, máscara de nodata y control de solape; 0893-1 presenta 377 píxeles no válidos en toda la tesela. No se afirma cobertura altimétrica válida completa todavía. Catálogo MDT02 confirma alturas ortométricas de producto; fechas de vuelo por tesela pendientes. Se propone comenzar por validar núcleo y completar franja este antes de análisis del rectángulo ampliado.
