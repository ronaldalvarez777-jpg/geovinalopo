import sys
import unittest
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"terrain"))
from mdt_nucleo import slope_degrees,aligned_bounds,NODATA
class TerrainTest(unittest.TestCase):
    def test_flat(self):
        z=np.ones((5,5),dtype=np.float32)
        s=slope_degrees(z,np.ones_like(z,dtype=bool))
        self.assertTrue(np.all(s[1:-1,1:-1]==0)); self.assertTrue(np.all(s[0,:]==NODATA))
    def test_45_degrees(self):
        z=np.tile(np.arange(5,dtype=np.float32)*2,(5,1))
        s=slope_degrees(z,np.ones_like(z,dtype=bool))
        np.testing.assert_allclose(s[1:-1,1:-1],45,atol=1e-5)
    def test_nodata_neighborhood(self):
        z=np.ones((5,5),dtype=np.float32);valid=np.ones_like(z,dtype=bool);valid[2,2]=False
        self.assertTrue(np.all(slope_degrees(z,valid)==NODATA))
    def test_grid(self):
        self.assertEqual(aligned_bounds((2,2,8,8),(1,1)),(-1,-1,11,11))
    def test_invalid(self):
        with self.assertRaises(ValueError):slope_degrees(np.ones((2,2)),np.ones((2,2),dtype=bool))
