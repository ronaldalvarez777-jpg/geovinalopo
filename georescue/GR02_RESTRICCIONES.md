# GR-02 — contraste de restricciones y barreras

29/12/2026. Diagnóstico de correspondencia topológica, no red autorizada. Consulta reproducible en `sources/restricciones.overpass`. Fuente: colaboradores OpenStreetMap, ODbL 1.0; JSON original proporcionado por el usuario, 136.500 bytes, SHA-256 33ad6baebb1fe78a8560c8999eaa4f2d1541b19bcae93ae7ad76c6f9e97f4f28. La base complementaria es de 2026-12-28T23:05:36Z, 10 min 16 s posterior al grafo. Conservar ambos originales fuera del repositorio. La coincidencia de nodos no acredita versiones idénticas de ways.

## Resultados

- 721 elementos: 658 nodos y 63 relaciones.
- Los 658 nodos coinciden en ID y coordenadas con el grafo.
- Barreras: 592 nodos (583 puertas, 3 bloques, 3 cadenas, 2 bolardos y 1 entrada). 66 nodos ford=yes; candidatos de interés hidráulico, no identificación de inundaciones.
- Acceso a turismos según etiquetas: 8 motorcar=yes, 2 motorcar=no, 6 access=private, 1 access=unknown, 641 sin etiqueta específica. No implica autorización efectiva.
- 63 restricciones: 16 prohibitivas y 47 obligatorias. Todas presentan un from way, via node y to way, sin excepciones ni condiciones en la respuesta.
- 62 tienen una correspondencia única de arcos dirigidos en el grafo: 16 no_ y 46 only_. Una only_straight_on no encuentra arco saliente; su way de destino no aparece en el JSON original. Requiere recuperar y contrastar la vía y su sentido. No se descarta ni se implementa automáticamente.

## Metodología

La restricción se evalúa como transición entre arcos y no como eliminación indiscriminada de segmentos. Para giros en U de una misma vía se exige el segmento inverso. Se excluyen del diagnóstico automático variantes de perfil, etiquetas adicionales, via way, ausencia de arcos y transiciones ambiguas. Semántica de referencia: https://wiki.openstreetmap.org/wiki/Relation:restriction. No_ prohíbe una transición; only_ limita salidas y requiere resolver posibles combinaciones de restricciones. No se altera el grafo ni se calcula itinerario. Las barreras se inventarían sin inferir su estado abierto/cerrado ni excepciones de emergencia.

```sh
python -m unittest discover -s georescue/tests -v
python georescue/network/restricciones_diagnostico.py /ruta/export.json '/ruta/export (1).json' /ruta/nueva-salida.json
```

Resultados reproducibles en GR02_RESTRICCIONES.json. 32 pruebas sintéticas aprobadas (9 nuevas); no equivalen a validación de campo.

## Pendiente antes de simulación

Resolver la relación sin arco saliente y comprobar completitud de consulta, coherencia temporal y vías limítrofes. Definir perfil explícito de circulación, resolver acceso y restricciones compuestas con pruebas de transición; verificar accesibilidad real y contrastar servicios. Obtener MDT y cartografía oficial de inundabilidad para estudiar vados y puentes. GR-01 y GR-02 siguen abiertos: no se afirma transitabilidad operativa ni predicción de riesgo.
