# GR-04 — Exposición planimétrica a peligrosidad PATRICOVA

29/12/2026. Fuente: Generalitat Valenciana / Institut Cartogràfic Valencià, PATRICOVA: peligrosidad por inundación, ZIP original del usuario, SHA-256 883d81ad0910e646173f2e65203b2ff1b0dd053d9c3233f9825255808f3585b8. Catálogo: https://datos.gob.es/es/catalogo/a10002983-patricova-peligrosidad-por-inundacion-plan-de-accion-territorial-de-caracter-sectorial-sobre-prevencion-del-riesgo-de-inundacion-en-la-comunitat-valenciana ; ficha de atributos https://icvficherosweb.icv.gva.es/04/geonetwork/definicion_datos/orde_patricova_peligrosidad_inun.pdf . Verificar fecha del estudio, cobertura y licencia específica antes de publicar geometrías derivadas. OSM: colaboradores OpenStreetMap, ODbL 1.0, las instantáneas de GR-02. Originales fuera del repositorio.

## Control de calidad y metodología
- 8.415 polígonos, EPSG:25830, siete valores de n_pelig; 8.413 geometrías válidas y dos inválidas, ambas con envolventes fuera del núcleo. No se reparan ni se utilizan estas dos geometrías. 86 polígonos válidos intersectan el núcleo: 4 de nivel 1, 2 de nivel 3, 6 de nivel 6 y 74 geomorfológicos.
- Nivel 1: T25 y calado >0,8 m; nivel 3: T25 y calado <0,8 m; nivel 6: T500 y calado <0,8 m según atributos suministrados. Nivel 7: geomorfológico, sin periodo comparable; no se interpreta retorno=0 como periodo real. No se observan niveles 2, 4 y 5 en este núcleo, lo que no demuestra ausencia de peligrosidad.
- Reutilizar universo de 3.029 ways y núcleo de GR-03. Intersección de ejes con polígonos recortados y disueltos por nivel; contar solo longitud positiva, registrar contactos puntuales separadamente. No eliminar dobles calzadas o ejes paralelos. Calcular uniones para no duplicar intersecciones entre categorías; separar nivel geomorfológico y niveles 1–6. Intersección de vados como puntos mediante covers, incluyendo bordes.
- Intersección planimétrica, sin buffer arbitrario, sin calado en rasante, sin cerrar vías y sin calcular accesibilidad. No se afirma que la cobertura cartográfica represente todas las amenazas.

## Resultados del núcleo exploratorio
| Categoría | km² de polígonos | Ways con intersección positiva | km de ejes | Ways bridge | Vados OSM |
|---|---:|---:|---:|---:|---:|
| 1 | 4,0377 | 260 | 27,1027 | 32 | 3 |
| 2 | 0 | 0 | 0 | 0 | 0 |
| 3 | 0,3583 | 59 | 5,4998 | 0 | 0 |
| 4 | 0 | 0 | 0 | 0 | 0 |
| 5 | 0 | 0 | 0 | 0 | 0 |
| 6 | 2,2790 | 71 | 11,2452 | 1 | 6 |
| 7 geomorfológico | 6,8424 | 213 | 29,9535 | 5 | 7 |
| Unión 1–6 | 6,6751 | 371 | 43,8477 | 32 | 9 |
| Unión todas | 13,5175 | 530 | 73,8012 | 35 | 16 |

Categorías no aditivas para conteos de ways o puntos: un elemento puede intersectar varias. Total ejes 654,984 km; longitud intersectada por la unión = 11,2676 %. Dos ways tunnel intersectan la unión. 35/49 ways bridge y 16/26 vados OSM intersectan en planta, no necesariamente se inundan. Sin contacto exclusivamente puntual en ejes de esta ejecución. El núcleo no coincide con límites administrativos; 13,5175 km² equivale aproximadamente al 13,46 % de 100,3936 km² de núcleo. La ausencia de intersección no acredita seguridad.

## Reproducción
```sh
python -m unittest discover -s georescue/tests -v
python georescue/hazard/patricova_exposicion.py /ruta/export.json '/ruta/export (1).json' /ruta/output.zip /ruta/nueva-salida
```
Resultados agregados en GR04_PATRICOVA_RESULTADOS.json; registros detallados se mantienen locales. 45 pruebas sintéticas aprobadas (4 nuevas), incluyendo disolución de polígonos solapados, contacto puntual, geometría inválida cercana y lejana.

## Continuación
Obtener láminas fluviales SNCZI T10/T100/T500 y comprobar cobertura local/fecha, analizar diferencias de metodología sin equiparar T25 con T10; comprobar disponibilidad de calados. Validar rasante y tablero mediante LiDAR y comprobación independiente. No se simulan cierres ni rutas reales hasta validar red, accesos, peligro y criterios de escenarios.
