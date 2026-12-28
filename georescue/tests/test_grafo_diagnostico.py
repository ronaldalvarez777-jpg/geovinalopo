"""Casos sintéticos: comprueban topología y sentido, no geografía real."""
import importlib.util
import json
from pathlib import Path
import unittest
spec=importlib.util.spec_from_file_location("grafo",Path(__file__).parents[1]/"network"/"grafo_diagnostico.py")
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)

def way(i,ns,pts,**tags):
    return {"type":"way","id":i,"nodes":ns,"geometry":[{"lon":x,"lat":y} for x,y in pts],"tags":{"highway":"residential",**tags}}
def raw(*ee,**kwargs):
    return json.dumps({"osm3s":{"timestamp_osm_base":"2000-01-01T00:00:00Z"},"elements":list(ee),**kwargs}).encode()

class GraphTests(unittest.TestCase):
    def test_explicit_and_reverse(self):
        a=way(1,[1,2],[(0,0),(.001,0)],oneway="yes")
        b=way(2,[2,3],[(.001,0),(.002,0)],oneway="-1")
        g,s=m.load_graph(raw(a,b))
        self.assertTrue(g.has_edge(1,2));self.assertFalse(g.has_edge(2,1))
        self.assertTrue(g.has_edge(3,2));self.assertFalse(g.has_edge(2,3))
        self.assertEqual(s["segmentos_fisicos_topologicos"],2)
    def test_roundabout_and_override(self):
        self.assertEqual(m.direction({"junction":"roundabout"})[0],(1,))
        self.assertEqual(m.direction({"highway":"motorway","oneway":"no"})[0],(1,-1))
        self.assertEqual(m.direction({"highway":"primary","oneway":"reversible"})[0],())
    def test_parallel_edges_separate(self):
        a=way(1,[1,2],[(0,0),(.001,0)])
        b=way(2,[1,2],[(0,0),(.001,0)],bridge="yes")
        g,s=m.load_graph(raw(a,b))
        self.assertEqual(g.number_of_edges(1,2),2)
        self.assertEqual(s["arcos_dirigidos"],4)
    def test_same_coordinates_different_ids_not_connected(self):
        a=way(1,[1,2],[(0,0),(.001,0)])
        b=way(2,[3,4],[(.001,0),(.002,0)],bridge="yes")
        g,s=m.load_graph(raw(a,b))
        self.assertEqual(s["componentes_debiles"],2)
        self.assertEqual(s["ubicaciones_con_varios_ids_no_fusionadas"],1)
    def test_conflicting_node_rejected(self):
        a=way(1,[1,2],[(0,0),(.001,0)])
        b=way(2,[2,3],[(.003,0),(.002,0)])
        with self.assertRaises(ValueError):m.load_graph(raw(a,b))
    def test_area_and_golf_excluded(self):
        a=way(1,[1,2],[(0,0),(.001,0)])
        b=way(2,[2,3],[(.001,0),(.002,0)],area="yes")
        c=way(3,[3,4],[(.002,0),(.003,0)],golf="cartpath")
        _,s=m.load_graph(raw(a,b,c))
        self.assertEqual(s["vias"]["ways_candidatos"],1)
        self.assertEqual(s["exclusiones"],{"area_yes":1,"golf_cartpath":1})
    def test_access_attributes_not_permission(self):
        a=way(1,[1,2],[(0,0),(.001,0)],access="private",motorcar="no")
        g,s=m.load_graph(raw(a))
        self.assertEqual(g[1][2]["1:0:1"]["access_status"],"motorcar=no")
        self.assertEqual(s["acceso_por_way"],{"motorcar=no":1})
    def test_misaligned_geometry_rejected(self):
        a=way(1,[1,2,3],[(0,0),(.001,0)])
        with self.assertRaises(ValueError):m.load_graph(raw(a))
    def test_incomplete_response_rejected(self):
        with self.assertRaises(ValueError):m.load_graph(raw(remark="timeout"))
    def test_zero_segment_excluded(self):
        a=way(1,[1,2,3],[(0,0),(0,0),(.001,0)])
        g,s=m.load_graph(raw(a))
        self.assertEqual(s["segmentos_fisicos_topologicos"],1)
        self.assertEqual(len(s["segmentos_longitud_cero_excluidos"]),1)

if __name__=="__main__":unittest.main()
