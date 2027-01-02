from street_props import plan_props
from shapely.geometry import Polygon
import json,sys,unittest
class PropsTest(unittest.TestCase):
 def setUp(self):
  with open(sys.argv[1]) as f:d=json.load(f)
  self.p=d['plan'];self.f=d['facade']
 def test_default_and_unknown(self):
  self.assertEqual(plan_props(self.p,self.f),[])
  with self.assertRaises(ValueError):plan_props(self.p,self.f,['unwanted'])
 def test_authorized(self):
  a=plan_props(self.p,self.f,['awning','planter']);self.assertTrue(a);self.assertEqual(a,plan_props(self.p,self.f,['awning','planter']))
  self.assertTrue(all(q['min_road_clearance_m']>=.35-1e-7 for q in a))
  for i,r in enumerate(a):
   for t in a[i+1:]:self.assertGreaterEqual(Polygon(r['xz']).distance(Polygon(t['xz'])),.08-1e-7)
  print('Optional props:',len(a),{r:sum(q['role']==r for q in a) for r in ('awning','planter')},'min road clearance',min(q['min_road_clearance_m'] for q in a))
if __name__=='__main__':unittest.main(argv=[sys.argv[0]],verbosity=2)
