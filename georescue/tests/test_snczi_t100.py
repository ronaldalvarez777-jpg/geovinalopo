import sys
import unittest
from pathlib import Path
try:
    from osgeo import ogr
except ImportError:
    raise unittest.SkipTest("Requiere bindings GDAL/OGR")
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"hazard"))
from snczi_t100 import polygon,line,point,dissolve,length,core,class_way

def square(x,y,x1,y1):
    return polygon([(x,y),(x1,y),(x1,y1),(x,y1)])

class SNCZITest(unittest.TestCase):
    def test_union(self):
        a,b=square(0,0,2,2),square(1,0,3,2)
        self.assertAlmostEqual(dissolve([a,b]).GetArea(),6)
        self.assertAlmostEqual(a.Intersection(b).GetArea(),2)
        self.assertAlmostEqual(a.Difference(b).GetArea(),2)
    def test_length_partition(self):
        a,b=square(0,0,2,2),square(1,0,3,2)
        l=line([(-1,1),(4,1)])
        self.assertAlmostEqual(length(l.Intersection(dissolve([a,b]))),3)
        self.assertAlmostEqual(length(l.Intersection(a.Intersection(b))),1)
        self.assertAlmostEqual(length(l.Intersection(a.Difference(b))),1)
    def test_boundary_contact(self):
        a=square(0,0,2,2)
        l=line([(-1,-1),(0,0)])
        self.assertTrue(a.Intersects(l));self.assertEqual(length(a.Intersection(l)),0)
        self.assertTrue(a.Intersects(point(0,0)))
    def test_core(self):
        self.assertTrue(core().IsValid());self.assertAlmostEqual(core().GetArea()/1e6,100.3936316,places=5)
    def test_structures(self):
        self.assertEqual(class_way({"bridge":"yes"}),(True,False))
        self.assertEqual(class_way({"tunnel":"building_passage"}),(False,True))
        self.assertEqual(class_way({"bridge":"no"}),(False,False))
