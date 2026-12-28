# GR-02 — primer grafo topológico dirigido de diagnóstico

Fecha: 29/12/2026. **Prototipo diagnóstico, no red de circulación autorizada.** GR-01 no queda cerrada: falta comprobación independiente de infraestructuras, fuentes altimétricas y cobertura del ámbito funcional. Se aprovecha la recepción del JSON original para avanzar en la comprobación topológica sin iniciar simulaciones.

## Fuentes y control de procedencia
JSON original Overpass suministrado por el usuario, fecha de base OSM 2026-12-28T22:55:20Z, 7.801.654 bytes, SHA-256 316fa252a008822ca737a139a151ab4c593df72d4ca25e922b4d412becd7232f. Coinciden los 5.094 identificadores OSM con el GeoJSON previamente suministrado; no hay IDs adicionales ni ausentes. © colaboradores de OpenStreetMap, ODbL 1.0; los datos originales y el grafo completo se mantienen fuera del repositorio. Reglas orientativas: https://wiki.openstreetmap.org/wiki/Key:oneway y https://wiki.openstreetmap.org/wiki/Key:access.

El parser original de GR-01 se ejecutó correctamente: 4.922 ways viarios candidatos (excluye area=yes), 156 cauces, 15 servicios y 75 ways viarios etiquetados bridge. Cero geometrías inválidas en el extractor. Diferencia frente a las 4.918 líneas del GeoJSON: cuatro ways cerrados de caminos de golf fueron representados como polígonos por Overpass Turbo. Para el grafo se excluyeron los 23 ways explícitos de golf/cartpath en total y una superficie area=yes; permanecen 4.899 ways viarios candidatos. No son un inventario de carreteras únicas. Los 75 elementos etiquetados como puente no son 75 puentes físicos independientes ni acreditan su transitabilidad.

## Construcción
1. Grafo NetworkX MultiDiGraph. IDs originales de nodo OSM; cada par consecutivo de referencias genera un segmento topológico independiente. Clave de arco estable way_id:indice_segmento:sentido. No se conectan por proximidad, cruce geométrico o coordenadas coincidentes con distinto ID.
2. Coordenadas originales WGS84 y proyección EPSG:25830 para longitud euclídea de cada par. Las geometrías originales se componen de pares consecutivos. Se conservan ways completos, incluso prolongaciones fuera del rectángulo de consulta; no se interpretan los kilómetros como inventario recortado.
3. Reglas de sentido: oneway=yes / -1 / no explícito; motorway y junction=roundabout implícitos en ausencia de etiqueta; bidireccional como hipótesis si no hay otra regla. Los valores desconocidos o condicionales no se convierten en arcos válidos sin resolución.
4. Se conserva etiqueta específica de acceso a turismos (motorcar > motor_vehicle > vehicle > access) o estado desconocido; no se filtran todavía los accesos ni se presume su permiso. Se mantienen atributos puente, túnel, nivel, velocidad rotulada. No se han obtenido restricciones de giro ni barreras; el grafo no constituye un modelo de enrutamiento real.

## Resultados obtenidos
| Indicador | Valor |
|---|---:|
| Ways candidatos | 4.899 |
| Nodos OSM del grafo | 46.610 |
| Nodos dentro del rectángulo de consulta | 42.576 |
| Nodos dentro del núcleo | 23.251 |
| Segmentos topológicos no dirigidos | 48.868 |
| Arcos dirigidos | 88.675 |
| Longitud de ejes completos (km) | 1.285,902901 |
| Componentes débilmente conectados | 30 |
| Componente débil mayor | 44.341 nodos (95,13 %) |
| Componentes fuertemente conectados | 490 |
| Componente fuerte mayor | 43.740 nodos (93,84 %) |
| Segmentos de longitud 0 | 0 |
| Ubicaciones con distintos IDs coincidentes | 0 |

La componente débil mide conexión al ignorar sentidos; la fuerte mide alcance mutuo bajo las reglas del grafo. Ambas métricas son de todos los nodos de geometría, no de población, cruces únicos o cobertura de servicios. El 93,84 % no es porcentaje de carreteras transitables ni población protegida. El grafo incluye vías con restricciones explícitas: 22 ways access=private, 5 motor_vehicle=no, 3 motorcar=no, 4 access=no, 1 vehicle=private, entre otros. Su exclusión o tratamiento depende del perfil y de una política de acceso documentada. Entre los ways sin sentido explícito, 258 se clasificaron por la regla implícita de autopista/rotonda y 3.093 como hipótesis bidireccional. Cero relaciones de restricción presentes en la respuesta original: no prueba ausencia de giros prohibidos.

## Reproducción y pruebas
Desde raíz del repositorio con Python 3.12 y dependencias del atlas:

```sh
python -m unittest discover -s georescue/tests -v
python georescue/network/grafo_diagnostico.py /ruta/export.json /ruta/nueva/diagnostico --graphml
```

Salida local: resumen.json y opcionalmente grafo.graphml (~54 MB en esta ejecución). El directorio debe ser nuevo. Validación real: códigos de sentido, alineación entre nodes y geometry, ausencia de coordenadas contradictorias para ID, exportación y lectura GraphML conserva 46.610 nodos y 88.675 arcos dirigidos. 23 pruebas sintéticas aprobadas (10 del grafo, 9 del parser, 4 de resumen); prueban sentidos, vías paralelas, no fusionar IDs distintos aunque coincidan sus coordenadas, conflictos, área/golf, restricciones etiquetadas, geometrías desalineadas, segmentos nulos y respuestas parciales.

## Próxima puerta de validación
- Recuperar relaciones restriction y los nodos con barreras/condiciones de acceso para las vías candidatas; verificar restricciones de giro y acceso y un perfil de vehículo general explícito antes de cualquier red de rutas, sin excepciones arbitrarias para emergencia.
- Verificar cobertura funcional y vías de rodeo en límites; revisar componentes menores (pueden ser errores, vías privadas o redes realmente separadas).
- Obtener inventario contrastado de puentes, cauces y servicios, MDT/LiDAR con referencia vertical y fuentes; verificar accesos y cotas.
- No ejecutar cierres, accesibilidad de población, rutas de emergencia ni priorización hasta superar la puerta correspondiente.

## Actualización — fuentes complementarias recibidas

Véase [GR02_RESTRICCIONES.md](GR02_RESTRICCIONES.md): contraste posterior de 658 nodos y 63 relaciones de giro. El diagnóstico original de esta página corresponde a la primera instantánea y no se modifica; todavía no se aplican reglas de circulación al grafo.
