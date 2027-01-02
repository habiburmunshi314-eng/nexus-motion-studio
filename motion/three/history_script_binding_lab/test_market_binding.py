"""Actual exact market route binding, no raster or native authorization."""
from pathlib import Path
import json,os,unittest,math
from shapely.geometry import Point,Polygon,LineString
from history_script_binding import compile_script,obj_digest
ROOT=Path(__file__).resolve().parent
BASE=Path(os.environ.get('HISTORY_LAB_BASE',ROOT.parent))
JOIN=Path(os.environ.get('HISTORY_JOINERY',BASE/'history_joinery_lab'))
PROPS=Path(os.environ.get('HISTORY_PROPS',BASE/'history_variants_lab'))
CASES=json.loads((ROOT/'test_fixture_inputs.json').read_text())['cases']
MARKET=CASES[2]['originalCaptionText']
KW=dict(base=BASE,joinery=JOIN,props=PROPS,lab_only=True)
class MarketBinding(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.actual=compile_script(MARKET,3103,market_pair_route=[24,34],**KW)
 def test_actual_route_and_roster(self):
  q=self.actual;r=q['worldRoster'];self.assertEqual(q['status'],'PASS_DATA_SCRIPT_WORLD');self.assertEqual(q['intent']['worldSeed'],3338370601);self.assertEqual(q['sourceGeometryMetrics']['buildingCount'],20)
  self.assertEqual(q['sourcePlanSHA256'],'3321e8169ce7d7a08410923381db7b6fe5d33b42ade63090e11881366d1e46ca');self.assertEqual(q['sourceFacadeSHA256'],'8145098fa6164c36acb468756f5691d4eeb02ff282f698a71fc29d7e098fc09c');self.assertEqual(q['sourceJoinerySHA256'],'e1474e3529cf0b95bc416e6150f6f531b0e00204b24b57fe28854ddb0bd4e50e');self.assertEqual(q['worldRosterSHA256'],'8514a46228224f7ee02226dfc47d7b7b0134f6e32356e586d7bd29c9eea04f06')
  self.assertEqual(q['worldRosterSHA256'],obj_digest(r));self.assertEqual(r['walkRoute']['roadIndices'],[24,34]);self.assertAlmostEqual(r['walkRoute']['length_m'],25.8084628318227,places=7)
  self.assertEqual([x['caption']for x in q['captionBindings']],MARKET.splitlines());self.assertEqual(q['captionBindings'][2]['actions'],['stand']);self.assertEqual(q['captionBindings'][2]['sourcePropRef'],'plot-12');self.assertEqual(q['captionBindings'][3]['actions'],['walk']);self.assertEqual(q['captionBindings'][3]['roleIDs'],[])
  self.assertEqual(len(r['props']),1);self.assertEqual(r['props'][0]['role'],'awning');self.assertEqual(len(r['crowd']['slots']),12);self.assertEqual(r['crowd']['candidateCapacityLowerBound'],134);self.assertTrue(q['fullNativeVisual'].startswith('HOLD'))
  for i,a in enumerate(r['crowd']['slots']):
   for b in r['crowd']['slots'][i+1:]:self.assertGreaterEqual(math.dist(a['xz'],b['xz']),1.2-1e-8)
  path=LineString(r['walkRoute']['points']).buffer(.75);self.assertTrue(all(not path.intersects(Polygon(p['footprint'])) for p in q['plan']['plots']))
 def test_bad_routes_hold(self):
  for route in ([999,1000],[],[True,34]):
   with self.assertRaises(ValueError):compile_script(MARKET,3103,market_pair_route=route,**KW)
  with self.assertRaises(ValueError):compile_script(CASES[0]['originalCaptionText'],3101,market_pair_route=[24,34],**KW)
if __name__=='__main__':unittest.main(verbosity=2)
