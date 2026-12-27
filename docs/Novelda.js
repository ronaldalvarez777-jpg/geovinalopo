// GeoVinalopó | Google Earth Engine Code Editor
// Piloto circular del visor de accesibilidad. Verano meteorológico de 2025.
var zona = ee.Geometry.Point([-0.767, 38.385]).buffer(1500);
var inicio = '2025-06-01', fin = '2025-09-01'; // fin exclusivo
function verano(id) {
  return ee.ImageCollection(id).filterBounds(zona).filterDate(inicio, fin);
}
var verde = verano('COPERNICUS/S2_SR_HARMONIZED').map(function(im) {
  var clase = im.select('SCL');
  var valida = clase.gte(4).and(clase.lte(6)); // vegetación, suelo y agua
  return im.normalizedDifference(['B8','B4']).rename('NDVI')
    .updateMask(valida).copyProperties(im, ['system:time_start']);
});
var calor = verano('LANDSAT/LC08/C02/T1_L2')
  .merge(verano('LANDSAT/LC09/C02/T1_L2'))
  .filter(ee.Filter.eq('PROCESSING_LEVEL','L2SP')).map(function(im) {
    var valida = im.select('QA_PIXEL').bitwiseAnd(63).eq(0)
      .and(im.select('QA_RADSAT').eq(0));
    return im.select('ST_B10').multiply(0.00341802).add(149).subtract(273.15)
      .rename('LST_C').updateMask(valida).copyProperties(im, ['system:time_start']);
  });
Map.centerObject(zona, 14);
Map.setOptions('SATELLITE');
function producto(serie, nombre, escala, estilo, visible) {
  var n = serie.count().clip(zona);
  var imagen = serie.median().updateMask(n.gte(3)).clip(zona);
  print(nombre + ' | escenas antes de enmascarar', serie.size());
  print(nombre + ' | percentiles espaciales de la mediana estival', imagen.reduceRegion({
    reducer: ee.Reducer.percentile([10,50,90]), geometry: zona,
    scale: escala, crs: 'EPSG:25830', maxPixels: 1e7
  }));
  Map.addLayer(n, {min:0,max:15,palette:['990000','ffdf80','095456']}, nombre+' | observaciones', false);
  Map.addLayer(imagen, estilo, nombre, visible);
  Export.image.toDrive({image:imagen.toFloat(), description:nombre+'_Novelda_2025',
    folder:'GeoVinalopo', region:zona, scale:escala, crs:'EPSG:25830', fileFormat:'GeoTIFF'});
}
producto(verde,'NDVI',10,{min:0,max:0.8,palette:['a36a39','f4e7b6','90bd63','065639']},true);
producto(calor,'LST_C',30,{min:25,max:55,palette:['263c83','51b9c9','fff1a8','ed783d','94223b']},false);
// LST mide la superficie, no el aire. La rejilla de 30 m remuestrea la señal térmica.
// Las fechas válidas pueden diferir entre sensores. No implica causalidad.
