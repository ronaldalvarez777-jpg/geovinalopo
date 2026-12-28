import sys
import unittest
import json
from pathlib import Path
import networkx as nx
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"network"))
from restricciones_diagnostico import classify_turn, audit

class RestrictionsTest(unittest.TestCase):
    def setUp(self):
        self.g=nx.MultiDiGraph(source_timestamp="test")
        self.g.add_node(2,lon=-.7,lat=38.4)
        self.g.add_edge(1,2,key="a",way_id=10,segment_index=0)
        self.g.add_edge(2,3,key="b",way_id=11,segment_index=0)
        self.r={"type":"relation","id":9,"tags":{"type":"restriction","restriction":"no_left_turn"},
                "members":[{"role":"from","type":"way","ref":10},{"role":"via","type":"node","ref":2},
                           {"role":"to","type":"way","ref":11}]}
    def test_no(self):
        self.assertEqual(classify_turn(self.g,self.r),"candidata_no_aplicada")
    def test_only(self):
        self.r["tags"]["restriction"]="only_straight_on"
        self.assertEqual(classify_turn(self.g,self.r),"candidata_only_aplicacion_pendiente")
    def test_exception(self):
        self.r["tags"]["except"]="bus"
        self.assertEqual(classify_turn(self.g,self.r),"perfil_o_etiquetas_pendientes")
    def test_via_way(self):
        self.r["members"][1]["type"]="way"
        self.assertEqual(classify_turn(self.g,self.r),"estructura_no_modelizada")
    def test_missing_outgoing(self):
        self.g.remove_edge(2,3,"b")
        self.assertEqual(classify_turn(self.g,self.r),"sin_arco_saliente")
    def test_ambiguous(self):
        self.g.add_edge(2,4,key="x",way_id=11,segment_index=1)
        self.assertEqual(classify_turn(self.g,self.r),"transicion_ambigua")
    def test_uturn(self):
        self.r["tags"]["restriction"]="no_u_turn";self.r["members"][2]["ref"]=10
        self.g.add_edge(2,1,key="c",way_id=10,segment_index=0)
        self.g.add_edge(2,4,key="d",way_id=10,segment_index=1)
        self.assertEqual(classify_turn(self.g,self.r),"candidata_no_aplicada")
    def test_audit_no_mutation(self):
        d={"osm3s":{"timestamp_osm_base":"test2"},"elements":[self.r,
           {"type":"node","id":2,"lon":-.7,"lat":38.4,"tags":{"barrier":"gate"}},
           {"type":"node","id":1,"lon":-.8,"lat":38.4,"tags":{"ford":"yes"}}]}
        self.g.nodes[1].update(lon=-.7,lat=38.4)
        result=audit(self.g,json.dumps(d).encode())
        self.assertEqual(result["cotejo_nodos"],{"id_y_coordenadas_coinciden":1,"coordenadas_distintas":1})
        self.assertEqual(self.g.number_of_edges(),2)
    def test_partial(self):
        with self.assertRaises(ValueError):
            audit(self.g,b'{"remark":"timeout","elements":[]}')
