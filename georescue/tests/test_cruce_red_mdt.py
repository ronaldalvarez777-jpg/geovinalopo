import sys
from pathlib import Path
import unittest
from affine import Affine
import numpy as np
from shapely.geometry import LineString
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"terrain"))
from cruce_red_mdt import classification,midpoint_samples,values_at,weighted_summary
class CrossTest(unittest.TestCase):
    def test_structure(self):
        self.assertEqual(classification({"bridge":"yes"}),"bridge")
        self.assertEqual(classification({"tunnel":"yes"}),"tunnel")
        self.assertEqual(classification({"bridge":"no"}),"sin_etiqueta_bridge_tunnel")
    def test_weight(self):
        xy,w=midpoint_samples(LineString([(0,0),(5,0)]))
        self.assertEqual(len(xy),3);self.assertAlmostEqual(w.sum(),5)
        self.assertTrue(np.all(w<=2))
    def test_sample(self):
        a=np.array([[1,-32767],[3,4]])
        v=values_at(a,Affine(2,0,0,0,-2,4),np.array([[1,3],[3,3],[5,3],[3,1]]))
        np.testing.assert_allclose(v,[1,np.nan,np.nan,4],equal_nan=True)
    def test_missing_weights(self):
        r=weighted_summary(np.array([1.,np.nan,4.]),np.array([2.,8.,1.]))
        self.assertEqual(r["longitud_muestreada_m"],3);self.assertEqual(r["media_ponderada_longitud"],2)
