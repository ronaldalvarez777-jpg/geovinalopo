# GeoRescue Intelligence — Fase 00: auditoría y arquitectura
**28 de diciembre de 2026 | GeoVinalopó | Ronald Álvarez Vaca**

## 1. Resumen ejecutivo
Se auditó una copia ZIP del repositorio público https://github.com/ronaldalvarez777-jpg/geovinalopo, rama main, commit 4649d2133a856821316a44493b17c1eaa2e61cf1 (confirmado por el comentario interno del ZIP y la página del repositorio). SHA-256 del archivo: a9402cf358d892e528a81f5cb1662ce7df241c2546ae7b51287bfd855d986713. No se modificó ni la rama main ni ningún recurso publicado. La descarga ZIP contiene archivos, no historial Git. No se ha podido crear una rama remota: no hay acceso autenticado de escritura y el intento de acceso Git HTTPS no superó la validación del certificado; no se deshabilitó la verificación TLS.

**Conclusión:** apto para iniciar diseño e inventario de datos. Los cinco módulos superan los controles de coherencia disponibles y una prueba interactiva básica por módulo. Dos estudios se han regenerado a partir de rásteres versionados. Los otros tres no pueden certificarse reproducidos de extremo a extremo sin insumos originales ni validación independiente. No hay evidencia en esta copia de los 93 puentes o de las 13 fases del antiguo GeoRescue. No se presume su existencia.

## 2. Inventario técnico
| Área | Archivos existentes | Reutilización y límites |
|---|---|---|
| Red y accesibilidad | analizar.py, consulta.txt, servicios.txt, RED.md, plantilla.html | OSM, NetworkX, transformación EPSG:25830, Dijkstra. Reutilizar conceptos, no el grafo peatonal como red de emergencia: nx.Graph es no dirigido, se pierden aristas paralelas y atributos; filtros excluyen vías principales. |
| Población | preparar.py, poblacion.py, visor.py, visor.html.in | Reparto censal por viviendas, puntos interiores, enlaces a nodos, agregación y GPKG. Requiere redefinir ámbito y verificar enlaces, barreras, accesos, año y cobertura. Los datos originales no están versionados. |
| Calor/vegetación | clima.py, clima.in, docs/Novelda.js, NDVI_2025.tif, LST_C_2025.tif | GEE, rásteres, cruces censales. Reutilizar el patrón de preparación y publicación, no los índices como evidencia de inundación. |
| Serie temporal | veranos.py, veranos.in, docs/veranos.js, veranos.tif | 33 bandas y máscara común. Reutilizar manejo de fechas, nodata y exportación. |
| Estadística espacial | espacial.py, espacial.in | Moran, Gi*, permutaciones con semilla, corrección BH, ajuste de error espacial. Reutilizar prácticas de reproducibilidad y sensibilidad cuando sean apropiadas. |
| Inundabilidad | descargar_relieve.py, inundacion.py, inundacion.in, docs/contraste.tif, validacion.csv | Rasterio, GeoPandas, RF, seis franjas espaciales con buffer de 1,2 km, comparación con pendiente; referencia PATRICOVA, no sucesos observados. DSM de 30 m, resultados a 120 m: insuficientes para cotas de tablero o calado. |
| Publicación | portada.py, inicio.in, docs/geo.css, siete páginas HTML estáticas | Generador común, navegación y metodología. Añadir tarjeta del sexto estudio solo al aprobar integración. No modificar resultados anteriores. |
| Control | verificar.py, README.md, docs/metodo.html | Controles de coherencia de resultados versionados y sensibilidad; no sustituyen pruebas unitarias, validación independiente ni evaluación hidráulica. |

Datos versionados: 4 GeoTIFF (NDVI 10 m 301×299; LST 30 m 101×100; serie 30 m, 33 bandas, 101×100; contraste 120 m, 2 bandas, 300×200; todos EPSG:25830), 7 CSV (cobertura, clima, veranos, espacial, cuadricula, sensibilidad, validacion), 2 scripts GEE, 7 HTML, CSS y SVG. Insumos externos no contenidos: red.json, servicios.json, INE/SHAPE, GML Catastro, secciones.gpkg, viviendas.csv y dem.tif/p4–p10.geojson originales. Los datos por edificio se mantienen fuera del repositorio.

Dependencias directas fijadas en requirements.txt (11): folium 1.0.0, networkx 3.7, pyproj 3.8.0, geopandas 1.2.1, pyogrio 0.13.0, pandas 3.1.2, numpy 2.5.5, shapely 2.2.0, rasterio 1.5.2, scikit-learn 1.10.0, scipy 1.18.1. descargar_relieve importa certifi, que llega indirectamente; conviene declarar dependencias directas y capturar lock de transitivas en el futuro. No se observó CI ni directorio de tests en el ZIP. .gitignore ignora por defecto archivos y carpetas nuevos; añadir excepciones controladas para georescue/, tests y especificaciones, manteniendo datos originales y secretos fuera.

## 3. Pruebas ejecutadas
Entorno aislado Python 3.12.16; instalación de las 11 versiones fijadas completada, pip check: sin conflictos. Comprobación ZIP: íntegro. Compilación de los 11 scripts Python correcta; enlaces locales y sintaxis JS inline de los siete HTML verificados. Se ejecutó verificar.py antes y después de regenerar los estudios reproducibles: ambos terminaron con código 0 y mensaje «Cinco módulos comprobados».

| Módulo | Verificación de datos versionados | Prueba del visor público | Reproducción |
|---|---|---|---|
| Accesibilidad | 22 áreas, 18 filas de cobertura, coherencia de recuentos y porcentajes, monotonía por velocidad | Botón 5 km/h modifica estado y contenido | Solo coherencia; falta red y datos originales |
| Calor y vegetación | Sumas por sección frente al total y población de accesibilidad | Botón Vegetación cambia la capa seleccionada | Solo coherencia; faltan insumos censales y de viviendas |
| Once veranos | 7.848 celdas comunes, medianas de NDVI/LST/observaciones desde GeoTIFF | Selección Vegetación actualiza modo | veranos.py ejecutado: CSV byte a byte idéntico |
| Patrones térmicos | 284 bloques por año, 3.124 registros, coherencia Gi* y 25 desplazamientos de malla | Frecuencia de calor cambia el modo | espacial.py ejecutado; cuadricula.csv idéntico, máximo cambio en I de Moran 1e-7 |
| Inundabilidad | AP y ROC-AUC calculadas de nuevo a partir de bandas de contraste.tif, coincidentes dentro de tolerancia | Comparar activa la comparación y muestra 2.495 coincidencias de 6.247 | Solo verificación de métricas; no se reentrenó sin insumos original DEM/PATRICOVA |

portada.py se ejecutó correctamente en la copia. sensibilidad.csv cambia hasta 1e-6 en I de Moran, consistente con diferencias de redondeo/cálculo de coma flotante (causa exacta no determinada). No cambió ningún indicador publicado. Los resultados fueron calculados solo en copia temporal. Pruebas de visor: una interacción básica por estudio, sin prueba exhaustiva móvil o accesibilidad. La consola mostró mensajes de la extensión del navegador relativos a metadatos, no un fallo del control ensayado.

Cifras comprobadas/interpretación: 51,4 % de cobertura conjunta estimada a 4,5 km/h (no atención de emergencias); 47,58 °C LST mediana de 2025 (superficie, no aire); +3,432 °C entre extremos de la serie, no atribución causal; I de Moran 2025 aproximadamente 0,571574, sensibilidad de 0,550868–0,593336. En contraste RF vs PATRICOVA, AP global 0,351329 frente a 0,244200 del baseline pendiente, ROC-AUC 0,838598. La primera franja favorece al baseline (0,578372 frente a 0,498969). No son porcentajes de acierto ni validación de inundaciones reales.

## 4. Cambios necesarios antes de implementar GeoRescue
P0: crear rama y registrar commit, resolver inventario de infraestructuras, conservar fuentes y licencias, área piloto hidrológica y funcional (no recortar rutas útiles al círculo de 1,5 km). Evitar inferir cierres por solapamiento o por cotas de MDT.
P1: separar funciones puras de scripts que ejecutan E/S al importar (poblacion importa analizar, visor importa poblacion); no cambiar los scripts originales inicialmente. Crear interfaz de lectura de datos agregados y contratos de escenario.
P1: red nueva dirigida multiarista, IDs estables, sentido, acceso, clase, velocidades y costes, puentes/túneles/nivel; no conectar vías a distinta altura. Revisar giros y restricciones representables, considerar conexiones perimetrales y destinos fuera del ámbito. Si no existen restricciones fiables, declarar la limitación.
P1: controlar CRS horizontal y referencia vertical, nodata, fechas, fuentes y resolución. Cotas de tablero requieren LiDAR/mediciones adecuadas, no interpolación automática de MDT de terreno.
P2: documentación, metadatos y archivos lock, pruebas automatizadas independientes, política de publicación (ODbL, atribuciones y licencias específicas, datos de población agregados). Revisión del .gitignore con git check-ignore al disponer de checkout.

## 5. Arquitectura propuesta (aún no implementada)
Mantener Python 3.12 y la publicación estática en GitHub Pages; no incorporar un servidor o PostGIS hasta justificar tamaño y necesidad. Un módulo aislado reutiliza datos agregados y patrones de procesamiento del atlas. Para resultados cartográficos interoperables, usar GPKG privado/local y GeoJSON simplificado o teselas con licencia publicable. Los únicos cambios compartidos previstos al integrar serán la navegación, tarjeta de portada y documentación.

```text
georescue/
  config/           # extensión, CRS, versiones, escenarios y parámetros
  sources/          # catálogo, obtención y validación de fuentes
  terrain/          # perfiles, pendientes, accesos y cotas verificadas
  network/          # adaptación a grafo dirigido, costes y conectividad
  hazards/          # escenarios oficiales y evidencias SAR
  accessibility/    # baseline, cierres contrafactuales, indicadores agregados
  geoai/            # modelos y validación (condicionado a etiquetas reales)
  optimizer/        # actuaciones y evaluación de combinaciones
  publish/          # exportación de datos y metadatos para visor 2D/3D
  README.md
tests/georescue/    # grafos sintéticos etiquetados solo para pruebas
docs/georescue.html # página estática propuesta
docs/georescue/    # artefactos pequeños, agregados, autorizados
```

Canal de datos: fuentes versionadas → QA → red e inventario con IDs comunes → evidencia/escenario → análisis de conectividad → métricas/optimización → exportación → visor.
Contratos mínimos:
- Segmento: edge_id, from_id, to_id, geometría, longitud_m, coste_s, modo, sentido, fuente, versión, restricciones, bridge_id opcional.
- Infraestructura: id, geometría, tipo, cota_terreno, cota_tablero si verificada, cota_intradós si conocida, datum vertical, fuente, fecha, incertidumbre y estado.
- Evidencia: id, segmento/infraestructura, escenario, fecha, clase (observado/modelizado/hipotético/indeterminado), calidad, valor y unidad, procedencia.
- Escenario: id, baseline, versión de red, fuente, hipótesis, cierres por edge_id y sentido. Resultados: origen agregado, servicios alcanzables, diferencia de coste, cobertura, denominador y estado.
No emitir rutas operativas ni declarar paso seguro. Sin datos adecuados, estado indeterminado.

## 6. Hoja de ruta ejecutable
La numeración GR-01…GR-10 es nueva para el módulo y no supone recuperación de las fases históricas del proyecto. Los orígenes mencionados son candidatos pendientes de comprobación de cobertura, licencia y fecha.

| Fase | Método e insumos | Criterio de aceptación |
|---|---|---|
| GR-01 — Inventario y QA | OSM/red viaria oficial si disponible, INE/Catastro agregado, red hidrográfica, PATRICOVA/SNCZI, MDT05/PNOA LiDAR. Delimitar piloto y registrar cobertura/versiones. | Fuentes, licencias, fechas, CRS, checksums y ausencia de datos documentados; inventario real de puentes, no fijar 93 sin verificar. |
| GR-02 — Red base | MultiDiGraph dirigido con costes de tránsito y restricciones; servicios esenciales reales y verificados. NetworkX, GeoPandas. | Tests: caminos de sentido único, enlaces paralelos, niveles distintos, costes y componentes; baseline reproducible. |
| GR-03 — Altimetría y vulnerabilidad física | MDT05, LiDAR PNOA, perfiles longitudinales y transversales, pendientes y puntos bajos; cotas de tablero/intradós cuando haya evidencia. | Control datum vertical, resolución, nodata y discrepancias; casos verificados; nunca inferir transitabilidad a partir del modelo de terreno. |
| GR-04 — Escenarios | Cartografía oficial de inundabilidad y calados cuando existan; separar peligrosidad, exposición, vulnerabilidad y cierre supuesto. Cruces con segmentos y accesos. | Trazabilidad por infraestructura, estados indeterminados y prueba de sensibilidad a umbrales; sin identificar peligro con daño observado. |
| GR-05 — Simulador y accesibilidad | Cierre/restauración contrafactual de aristas y sentidos; rutas alternativas, demoras, servicios alcanzables y población agregada. | El grafo base permanece inmutable; restauración reproduce baseline; casos pequeños con resultado conocido; no doble cuenta ni atribución ficticia de población aislada. |
| GR-06 — Visor 2D y 3D | Artefactos estáticos/MapLibre si se justifica, perfiles, leyenda, metadatos; comparar escenario base/alternativo. | Coincidencia 2D/3D de resultados, unidades y cotas etiquetadas; test de interacción, rendimiento, modo 2D alternativo y ausencia de datos. |
| GR-07 — Observación de la Tierra | Sentinel-1 SAR antes/después, máscaras y revisión con observaciones independientes; excluir agua permanente y documentar sombra/vegetación/desfase temporal. GEE o pipeline Python. | Episodio real con fechas y cobertura, precisión/exhaustividad/IoU contra referencia cuando exista; no inferir cierre por el solapamiento ni dinámica entre imágenes. |
| GR-08 — GeoAI condicionado | Etiquetas reales independientes de afectación, comparadores de reglas y regresión logística; RF/XGBoost solo si los datos lo justifican; validación temporal y espacial por episodios/cuencas. | Sin fuga de etiquetas, PR-AUC/F1 y calibración cuando proceda, incertidumbre y comparación con baseline. Si faltan etiquetas, detener ML y mantener reglas transparentes. |
| GR-09 — Optimizador | Comparar combinaciones de actuaciones hipotéticas, efecto verificable, población recuperada y tiempos de acceso, escenarios diversos. | Casos exhaustivos de resultado conocido; no doble conteo, restricciones comprobables y sensibilidad; no declarar costes ni eficacia real sin datos. |
| GR-10 — Validación y comunicación | Repetir pruebas de los cinco estudios, ejecutar tests de GeoRescue, documentar reproducción y demostración, preparar propuesta SIG Libre. | Informe con resultados reales, incertidumbre, licencia y alcance; demostración sin confundir contrafactual con predicción. |

Orden: GR-01 y GR-02 antes de simulación, GR-03/04 como puertas de evidencia para GR-05, GR-06 tras baseline validado. GR-07 puede trabajar en paralelo si hay datos; GR-08 es opcional; GR-09 depende de GR-05. GR-10 acompaña todas las fases. Priorizar una red verificable y uno o pocos escenarios reproducibles antes que IA o 3D decorativos.

## 7. Próximo paso y rama
Propuesta de nombre: feat/georescue-intelligence. Crear desde el commit auditado tras confirmar que main sigue en él. Si main avanzó, revisar diferencias antes de adaptar el plan. Desde una copia Git autenticada:
```sh
git fetch origin
git rev-parse origin/main
git switch -c feat/georescue-intelligence origin/main
git push -u origin feat/georescue-intelligence
```
No se ejecutaron esos comandos porque no se dispone de checkout Git ni credenciales de escritura. No inicializar Git en el ZIP como si fuese el historial original. En la rama, incorporar este informe y la especificación de GR-01, sin implementar nuevos analíticos hasta aprobar el alcance. No tocar main/publicación.

El siguiente entregable será un inventario verificable de fuentes e infraestructuras y el esquema de datos, no un simulador alimentado por datos ficticios.

## Actualización de acceso y rama — 28/12/2026
Tras autorizar el acceso de GitHub, se verificó el permiso de escritura y que `main` seguía en el commit auditado. Se creó `feat/georescue-intelligence` a partir de ese commit. Este documento es el primer entregable de planificación de la rama; no incorpora cambios de código ni de los cinco estudios publicados.
