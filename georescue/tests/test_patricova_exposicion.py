import sys
from pathlib import Path
import unittest
import geopandas as gpd
from shapely.geometry import box,LineString,Polygon
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"hazard"))
from patricova_exposicion import prepare,length_overlap,add,metric
class ExposureTest(unittest.TestCase):
    def test_overlap(self):
        d=gpd.GeoDataFrame({"n_pelig":[1,1]},geometry=[box(0,0,2,2),box(1,0,3,2)],crs=25830)
        levels,_,_=prepare(d,box(0,0,4,4))
        self.assertAlmostEqual(levels[1].area,6)
        self.assertEqual(length_overlap(LineString([(-1,1),(4,1)]),levels[1]),(3.,True))
    def test_contact(self):
        m=metric();add(m,LineString([(-1,-1),(0,0)]),box(0,0,1,1),"bridge")
        self.assertEqual(m["ways_solo_contacto"],1);self.assertEqual(m["bridge_ways"],0)
    def test_invalid_near(self):
        d=gpd.GeoDataFrame({"n_pelig":[7]},geometry=[Polygon([(0,0),(2,2),(0,2),(2,0),(0,0)])],crs=25830)
        with self.assertRaises(ValueError):prepare(d,box(0,0,4,4))
    def test_invalid_far(self):
        d=gpd.GeoDataFrame({"n_pelig":[7]},geometry=[Polygon([(0,0),(2,2),(0,2),(2,0),(0,0)])],crs=25830)
        levels,_,i=prepare(d,box(5,5,6,6))
        self.assertEqual(i,1);self.assertTrue(levels[7].is_empty)
