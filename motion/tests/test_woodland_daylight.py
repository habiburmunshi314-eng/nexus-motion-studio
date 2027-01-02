import sys,unittest,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'three'))
from plan_lab_job import build
from woodland_dressing_contract import validate_woodland_dressing,verify_woodland_dressing,DAYLIGHT,DAY_COEFF,DAY_SHA
from scene_route import route_world_key
class WoodlandDaylightTest(unittest.TestCase):
 def test_only_explicit_dry_woodland(self):
  q=build('A woodland forest trail in daylight with fallen logs.',1)[0][0]
  self.assertEqual(q.get('woodland_daylight'),DAYLIGHT)
  self.assertNotEqual(route_world_key(q),route_world_key({k:v for k,v in q.items() if k!='woodland_daylight'}))
  for key,value in [('actor_profile',{'id':'not-allowed'}),('crowd_count',5),('light','night'),('wet',True),('woodland_dressing',None)]:
   with self.assertRaises(ValueError):validate_woodland_dressing(dict(q,**{key:value}),'mixed')
 def test_exact_provenance_and_fail_closed(self):
  f=Path(__file__).resolve().parents[1]/'three'/'woodland_sky_coeff_provenance.json'
  b=json.loads(f.read_text());self.assertEqual(b['coeff'],DAY_COEFF);self.assertEqual(b['meta']['sha'],DAY_SHA)
  self.assertEqual(b['meta']['samples'],8192);self.assertEqual(b['meta']['clamped'],246)
  q=build('A woodland forest trail in daylight with fallen logs.',1)[0][0]
  with self.assertRaisesRegex(ValueError,'daylight'):verify_woodland_dressing(q,{})
  with self.assertRaisesRegex(ValueError,'configuration'):verify_woodland_dressing(q,{'woodland_daylight':DAYLIGHT,'dressing':{'dressingDaylightConfig':{'version':DAYLIGHT}}})
 def test_unrelated_world_rejects_probe_tag(self):
  q={'location':'forest','scene':'forest','light':'day','actor_profile':None,'crowd_count':0,'camera':'arc','woodland_daylight':DAYLIGHT}
  with self.assertRaises(ValueError):validate_woodland_dressing(q,'mixed')
if __name__=='__main__':unittest.main()
