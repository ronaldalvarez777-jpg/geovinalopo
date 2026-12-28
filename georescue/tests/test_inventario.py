"""Casos sintéticos: comprueban reglas, no son datos geográficos reales."""
import importlib.util
import json
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location("inventario", Path(__file__).parents[1]/"sources"/"inventario.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

def raw(*elements, **kwargs):
    return json.dumps({"osm3s":{"timestamp_osm_base":"2000-01-01T00:00:00Z"},"elements":list(elements),**kwargs}).encode()

def way(id, tags, geometry=None):
    return {"type":"way","id":id,"tags":tags,"geometry":geometry if geometry is not None else [{"lon":0,"lat":0},{"lon":1,"lat":1}]}

class InventoryTests(unittest.TestCase):
    def test_counts_and_no_bridge(self):
        geo,s = m.analyze(raw(way(1,{"highway":"primary","bridge":"yes"}),way(2,{"highway":"service","bridge":"no"}),way(3,{"waterway":"stream"}),{"type":"node","id":4,"lat":0,"lon":0,"tags":{"amenity":"police"}}))
        self.assertEqual(len(geo["features"]),4)
        self.assertEqual(s["conteos_elementos_osm_no_estructuras_fisicas"],{"via":2,"cauce":1,"servicio":1,"via_con_etiqueta_bridge":1})
    def test_invalid_geom_separately(self):
        _,s = m.analyze(raw(way(1,{"highway":"primary"}),way(2,{"waterway":"stream"},[])))
        self.assertEqual(len(s["geometrias_invalidas"]),1)
        self.assertEqual(s["conteos_elementos_osm_no_estructuras_fisicas"]["cauce"],0)
    def test_duplicate_rejected(self):
        e=way(1,{"highway":"primary"})
        with self.assertRaises(ValueError): m.analyze(raw(e,e))
    def test_partial_response_rejected(self):
        with self.assertRaises(ValueError): m.analyze(raw(way(1,{"highway":"primary"}),remark="timeout"))
    def test_center_not_entrance(self):
        _,s=m.analyze(raw({"type":"way","id":3,"center":{"lat":0,"lon":0},"tags":{"amenity":"hospital"}}))
        self.assertEqual(s["conteos_elementos_osm_no_estructuras_fisicas"]["servicio"],1)
    def test_topology_node_ids_preserved(self):
        e=way(1,{"highway":"primary","oneway":"yes","layer":"1"})
        e["nodes"]=[12,13]
        geo,_=m.analyze(raw(e))
        self.assertEqual(geo["features"][0]["properties"]["osm_nodes"],[12,13])
        self.assertEqual(geo["features"][0]["properties"]["oneway"],"yes")
    def test_bounds_center(self):
        geo,_=m.analyze(raw({"type":"relation","id":9,"bounds":{"minlat":0,"maxlat":2,"minlon":0,"maxlon":4},"tags":{"amenity":"hospital"}}))
        self.assertEqual(geo["features"][0]["geometry"]["coordinates"],[2,1])
        self.assertEqual(geo["features"][0]["properties"]["representacion"],"centro_aproximado_no_entrada")
    def test_empty_rejected(self):
        with self.assertRaises(ValueError): m.analyze(raw())
    def test_missing_timestamp(self):
        with self.assertRaises(ValueError): m.analyze(b'{"elements":[{}]}')

if __name__ == "__main__":
    unittest.main()
