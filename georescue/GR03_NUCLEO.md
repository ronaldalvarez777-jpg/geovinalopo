# GR-03 — Mosaico MDT02 y pendientes del núcleo piloto

29/12/2026. Diagnóstico de terreno (no rasante viaria, ni peligrosidad, ni predicción). Origen: MDT02 segunda cobertura CNIG/IGN, obra derivada CC-BY 4.0 scne.es 2015-2021. Teselas 0871-1 y 0871-3, originales suministrados por el usuario; hashes en GR03_NUCLEO_RESULTADOS.json. Las restantes teselas se reservan para el área ampliada. Fecha exacta de adquisición por tesela pendiente. El núcleo rectangular densificado y proyectado es una delimitación exploratoria, no un límite administrativo.

## Método reproducible
- Validar CRS EPSG:25830, paso de malla 2 m, float raster, unidad metro, nodata -32767, rejilla alineada entre teselas.
- Mosaico sobre la rejilla original sin remuestreo; primera tesela válida por nombre ordenado. Comparar valores en el solape dentro de la ventana del núcleo con margen.
- Máscara del núcleo por centro de píxel. Mantener un píxel externo de margen para derivadas. Pendiente en grados: arctan(hypot(dz/dx,dz/dy)); diferencias centrales de vecinos a 2 m, exigir vecindad 3×3 válida. No interpolar nodata.
- Los originales y los GeoTIFF derivados permanecen locales; no se suben binarios al repositorio.

```sh
python -m unittest discover -s georescue/tests -v
python georescue/terrain/mdt_nucleo.py /ruta/nueva-salida /ruta/0871-1.tif /ruta/0871-3.tif
```

Salida: mdt_nucleo.tif, pendiente_nucleo.tif, resumen.json. El directorio debe ser nuevo.

## Resultados
- 25.098.408 píxeles del núcleo; todos con elevación y pendiente válidas. 100,393632 km² según máscara de píxeles.
- Elevación mínima 170,538 m; máxima 554,415 m; media 285,910 m; mediana 275,159 m.
- Pendiente media 7,179°; mediana 2,440°; máxima 79,334°; percentil 95 28,898°. Las clases [0,5), [5,15), [15,30), [30,90) son intervalos descriptivos, no umbrales de riesgo.
- Solape: 1.178.434 pares válidos, diferencia absoluta máxima 0 m. No demuestra exactitud vertical frente a una referencia independiente.
- Reapertura de los dos GeoTIFF y verificación de CRS, resolución, máscara, unidades y extremos. 37 pruebas sintéticas aprobadas (5 nuevas para pendiente plana, plano 45°, nodata, alineación y tamaño inválido).

## Límites y siguiente paso
La elevación del suelo no es altura de tablero ni rasante de circulación. Pendientes extremas requieren revisar estructuras y artefactos antes de interpretar el relieve. El área ampliada tiene 96,67 % de cobertura de extensiones: franja oriental pendiente. No se extrapola. Integrar inventario de vados y puentes con MDT y LiDAR, revisar cotas y exposición con cartografía oficial de inundabilidad. GR-01/02 continúan abiertos; no se simulan cierres ni rutas operativas.
