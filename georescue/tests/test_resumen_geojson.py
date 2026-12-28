"""Pruebas sintéticas del resumen de GeoJSON, no datos reales."""
import importlib.util
import json
from pathlib import Path
import unittest
spec=importlib.util.spec_from_file_location("resumen",Path(__file__).parents[1]/"sources"/"resumen_geojson.py")
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)

def feature(id,props,geom):
    return {"type":"Feature","id":id,"properties":{"@id":id,**props},"geometry":geom}
def raw(*f):
    return json.dumps({"type":"FeatureCollection","timestamp":"2000-01-01T00:00:00Z","features":list(f)}).encode()

class SummaryTests(unittest.TestCase):
    def test_clipping_and_bridge(self):
        road=feature("way/1",{"highway":"primary","bridge":"yes"},{"type":"LineString","coordinates":[[-.90,38.38],[-.65,38.38]]})
        aq=feature("way/2",{"waterway":"canal","bridge":"aqueduct"},{"type":"LineString","coordinates":[[-.82,38.38],[-.80,38.38]]})
        result=m.summarize(raw(road,aq))
        self.assertEqual(result["ambitos"]["consulta"]["vias"]["elementos"],1)
        self.assertGreater(result["ambitos"]["consulta"]["vias"]["longitud_km"],result["ambitos"]["nucleo"]["vias"]["longitud_km"])
        self.assertEqual(result["ambitos"]["consulta"]["candidatos_puente_viario"]["elementos"],1)
        self.assertEqual(result["bridge_tags_todos_los_elementos"],{"yes":1,"aqueduct":1})
    def test_polygon_not_road(self):
        f=feature("way/1",{"highway":"service","area":"yes"},{"type":"Polygon","coordinates":[[[-.82,38.38],[-.81,38.38],[-.81,38.39],[-.82,38.38]]]})
        r=m.summarize(raw(f))
        self.assertEqual(r["vias_poligonos_u_otras_excluidas"],1)
        self.assertEqual(r["ambitos"]["consulta"]["vias"]["elementos"],0)
    def test_duplicate_rejected(self):
        f=feature("node/1",{"amenity":"police"},{"type":"Point","coordinates":[-.82,38.38]})
        with self.assertRaises(ValueError):m.summarize(raw(f,f))
    def test_service_no_node_refs(self):
        f=feature("node/1",{"amenity":"police"},{"type":"Point","coordinates":[-.82,38.38]})
        r=m.summarize(raw(f))
        self.assertEqual(r["ambitos"]["consulta"]["servicios_intersectan"],1)
        self.assertEqual(r["vias_con_referencias_nodos_explicitas"],0)

if __name__=="__main__":unittest.main()
