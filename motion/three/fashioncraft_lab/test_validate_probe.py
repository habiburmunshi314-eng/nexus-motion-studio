import unittest, numpy as np
from validate_probe import crossing_count
class GeometryTests(unittest.TestCase):
    def test_actual_crossing(self):
        a=np.array([[[0,0,0],[1,0,0],[0,1,0]]],float)*.1
        b=np.array([[[.2,.2,-.5],[.2,.2,.5],[.7,.2,.5]]],float)*.1
        self.assertEqual(crossing_count(a,b)["crossings"],1)
    def test_separated(self):
        a=np.array([[[0,0,0],[1,0,0],[0,1,0]]],float)*.1;b=a+np.array([0,0,2])
        self.assertEqual(crossing_count(a,b)["crossings"],0)
if __name__=="__main__":unittest.main()
