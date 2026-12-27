var z=ee.Geometry.Point([-0.767,38.385]).buffer(1500);
var all=ee.ImageCollection('LANDSAT/LC08/C02/T1_L2').filterBounds(z).filter(ee.Filter.eq('PROCESSING_LEVEL','L2SP'));
function clean(im){
 var r=im.select('SR_B4').multiply(0.0000275).subtract(0.2), n=im.select('SR_B5').multiply(0.0000275).subtract(0.2);
 var t=im.select('ST_B10').multiply(0.00341802).add(149).subtract(273.15);
 var ok=im.select('QA_PIXEL').bitwiseAnd(63).eq(0).and(im.select('QA_RADSAT').eq(0)).and(r.gt(0)).and(n.gt(0)).and(t.mask());
 return n.subtract(r).divide(n.add(r)).rename('nd').addBands(t.rename('lst')).updateMask(ok);
}
var stack=[];
for(var y=2015;y<=2025;y++){
 var s=all.filterDate(y+'-06-01',y+'-09-01').map(clean);
 var count=s.select('nd').count();
 stack.push(s.median().updateMask(count.gte(3)).addBands(count.rename('count')).rename(['nd'+y,'lst'+y,'count'+y]));
}
var out=ee.Image.cat(stack).clip(z).toFloat();
Map.centerObject(z,14);
Map.addLayer(out.select('lst2025'),{min:40,max:53,palette:['345789','ffeb99','bd3028']},'Landsat 8 · 2025');
out.getDownloadURL({name:'Novelda_2015_2025',region:z,scale:30,crs:'EPSG:25830',format:'GEO_TIFF'},function(url,err){if(err){print(err);}else{print(ui.Label('Serie GeoTIFF',{},url));}});
