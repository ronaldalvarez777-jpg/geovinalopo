# GeoVinalopó · Atlas urbano de Novelda

[Portada](https://ronaldalvarez777-jpg.github.io/geovinalopo/) · [Accesibilidad](https://ronaldalvarez777-jpg.github.io/geovinalopo/acceso.html) · [Calor y vegetación](https://ronaldalvarez777-jpg.github.io/geovinalopo/clima.html) · [Once veranos](https://ronaldalvarez777-jpg.github.io/geovinalopo/veranos.html) · [Patrones térmicos](https://ronaldalvarez777-jpg.github.io/geovinalopo/espacial.html)

Para regenerar la portada y la navegación ejecuta `python3.12 portada.py` después de actualizar los módulos. La plantilla es inicio.in. Las miniaturas sintetizan la red, las temperaturas de Landsat 8, las medianas de los once veranos y los grupos térmicos. Revisa los textos y cifras al cambiar de edición, incluida docs/metodo.html.

## Revisión técnica

[Inundabilidad](https://ronaldalvarez777-jpg.github.io/geovinalopo/inundacion.html) · [Guía de lectura y validación](https://ronaldalvarez777-jpg.github.io/geovinalopo/metodo.html)

Desde la raíz, instala las dependencias con Python 3.12 y ejecuta `python3.12 verificar.py` sin optimización. Utiliza únicamente datos de docs/ y genera sensibilidad.csv. Comprueba los escenarios de accesibilidad, la suma de residentes, las medianas satelitales, los recuentos Gi* y las métricas de clasificación a partir de las dos bandas del GeoTIFF. Para 2025 desplaza bloques de 150 m en las 25 posiciones posibles de la malla de 30 m. Los resultados describen la sensibilidad al origen y al borde, sin cambiar la escala.

Para regenerar los cinco módulos sigue las instrucciones de cada apartado. El repositorio incluye datos agregados y rásteres, pero los insumos de población, red y relieve se obtienen aparte. Los resultados exactos dependen de la versión de esos insumos.

## Población y ciudad de 15 minutos

En el círculo de 1,5 km se estiman 24.230 residentes. A 4,5 km/h, unos 12.443 (51,4 %) podrían alcanzar los cinco tipos de servicio en viajes independientes de hasta 15 minutos. El destino sanitario elegido condiciona el resultado. A 4 y 5 km/h las estimaciones son 45,3 % y 59,7 %. Son escenarios, no intervalos de confianza.

[Explorar el visor](https://ronaldalvarez777-jpg.github.io/geovinalopo/) · Ronald Alvarez Vaca · Geógrafo

## Reproducción

El visor estático está en docs/acceso.html. Los resultados agregados se encuentran en docs/cobertura.csv. Para regenerarlos con Python 3.12:

1. Instala las dependencias con `python3.12 -m pip install -r requirements.txt` en un entorno virtual.
2. Ejecuta las consultas de consulta.txt y servicios.txt en Overpass Turbo y guarda las respuestas JSON originales como red.json y servicios.json en la raíz.
3. Para ejecutar preparar.py guarda en datos/ el [CSV 30841 del INE](https://www.ine.es/jaxiT3/files/t/es/csv_bdsc/30841.csv), los componentes del [seccionado INE 2024](https://www.ine.es/prodyser/cartografia/seccionado_2024.zip) y el GML building del [Catastro de Novelda](https://www.catastro.hacienda.gob.es/INSPIRE/Buildings/03/03093-NOVELDA/A.ES.SDGC.BU.03093.zip), descomprimidos sin subcarpetas. Los ficheros en línea pueden actualizarse.

4. Ejecuta `python3.12 preparar.py` y luego `python3.12 visor.py`. Copia acceso.html y cobertura.csv a docs/ para actualizar la web. El modelo genera también resultados.gpkg para QGIS.
   
Los datos originales pueden cambiar. La comprobación de 4.026 tramos y 86,2 % en analizar.py identifica la edición del 27 de diciembre de 2026. Si falla, revisa los cambios de red y recalcula las conclusiones de la plantilla antes de actualizar la web. Los datos por edificio se mantienen fuera del repositorio. Consulta [la metodología de red](RED.md).

## Supuestos y validación

Elaboración propia con datos del INE, Dirección General del Catastro y colaboradores de OpenStreetMap (ver RED.md). Cada sección reparte sus habitantes proporcionalmente a las viviendas catastrales, suponiendo igual ocupación media dentro de la sección. No se conocen viviendas vacías ni domicilios individuales. Las 22 secciones suman 26.448 habitantes. Se usan puntos interiores de 6.465 edificios en EPSG:25830. Siete fuera del límite se asignaron a la sección más cercana (hasta 40 m). Se conservan 4.485 dentro del círculo centrado en 38.385 N, 0.767 O.

Se suma el enlace recto del edificio al nodo más próximo (máximo 204 m) a las distancias de red de RED.md, incluido el enlace al destino. No se verificaron portales ni barreras. Se cruzan población y límites de 2024 con Catastro y OSM de 2026. Es un escenario exploratorio, no una medición oficial ni una estimación de cobertura de todo el municipio.


## [Calor y vegetación](https://ronaldalvarez777-jpg.github.io/geovinalopo/clima.html)

Ejecuta `python3.12 clima.py` tras preparar secciones.gpkg y viviendas.csv. El programa utiliza los GeoTIFF de docs/ y los límites incorporados en docs/acceso.html. La plantilla clima.in incluye la interpretación específica de 2025. Actualízala si cambian los datos. El script de Earth Engine está en docs/Novelda.js.

En docs/clima.csv, lst_C y ndvi son medianas espaciales sobre una malla común de 30 m. pearson mide la asociación lineal por sección. residentes, con_dato y en_p90 estiman respectivamente población del círculo, población con dato térmico y población en celdas que alcanzan el percentil 90 global de temperatura superficial. Se conservan decimales para permitir la agregación. Las estimaciones no miden riesgo sanitario.

## [Once veranos en Novelda](https://ronaldalvarez777-jpg.github.io/geovinalopo/veranos.html)

Ejecuta `python3.12 veranos.py` para regenerar el CSV y el comparador desde docs/veranos.tif. La plantilla veranos.in contiene el texto interpretativo específico de esta edición. El GeoTIFF se obtiene con docs/veranos.js en Earth Engine. Se etiquetaron las bandas en orden anual desde 2015 hasta 2025 (NDVI, temperatura superficial en °C y número de observaciones válidas) y se codificó la ausencia de datos como −9999. CRS EPSG:25830.

El indicador de cada verano es la mediana espacial de medianas por píxel de junio a agosto. Solo se comparan celdas con centro en el círculo y al menos tres observaciones válidas cada año. El recuento corresponde a observaciones, no necesariamente a días distintos. La comparación es descriptiva. No se corrigen las diferencias meteorológicas entre fechas.

## [Patrones térmicos](https://ronaldalvarez777-jpg.github.io/geovinalopo/espacial.html)

Ejecuta `python3.12 espacial.py` desde la raíz. El código lee docs/veranos.tif y genera el visor desde espacial.in, las 11 filas de espacial.csv y los 3.124 registros de cuadricula.csv. Los textos interpretativos corresponden a esta edición.

Se consideran bloques completos de 150 m, con vecindad de reina de primer orden. Moran global usa pesos estandarizados por fila y una prueba unilateral de asociación positiva. Para Gi* se incluye el propio bloque y se contrasta el valor absoluto del estadístico. Se reutilizan 9.999 permutaciones de las posiciones con semilla 2025 y se suma uno a numerador y denominador. Se ajustan los valores p locales por Benjamini–Hochberg dentro de cada verano. El conteo de años es descriptivo.

El modelo de error espacial estima T = α + β·10·NDVI + u, u = λWu + ε. Se maximiza la verosimilitud gaussiana perfilada en una rejilla de λ de −0,99 a 0,99 con paso 0,005. Se incluye el logaritmo del determinante mediante la matriz simétrica similar a W. Las columnas ols y sem expresan °C por 0,1 de NDVI. Los diagnósticos de Moran de residuos e innovaciones son descriptivos. Los coeficientes pueden cambiar con la escala y las variables omitidas.

## [Relieve e inundabilidad](https://ronaldalvarez777-jpg.github.io/geovinalopo/inundacion.html)

Ejecuta `python3.12 descargar_relieve.py`, `python3.12 inundacion.py datos` y `python3.12 portada.py`. Las descargas de la Generalitat pueden cambiar. Revisa los textos si actualizas los datos.

La ventana UTM 30N ETRS89 abarca E 683000–707000 y N 4232000–4268000. Se rasterizan por centro las capas 4 a 10 del servicio de ordenación territorial de la Generalitat. Se reproyecta el modelo de superficie a 30 m con interpolación bilineal. La pendiente se aproxima con la magnitud del gradiente. Los demás predictores se calculan con ventanas cuadradas antes de promediar en bloques de 4 × 4 píxeles. La comparación de referencia ordena las celdas por pendiente creciente. Los indicadores globales se calculan agrupando puntuaciones fuera de muestra. La comparación visual usa igual número de celdas, con desempate por orden de fila. No se validan sucesos de inundación. No usar para emergencias ni decisiones urbanísticas.

Fuentes y licencias en la página del análisis. Elaboración propia sobre PATRICOVA (Generalitat Valenciana, CC BY) y Copernicus DEM GLO-30.
