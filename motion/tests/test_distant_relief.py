import pathlib,sys,unittest
THREE=pathlib.Path(__file__).resolve().parents[1]/'three'
sys.path.insert(0,str(THREE))
from plan_lab_job import build
from scene_route import resolve_route,route_world_key
class DistantReliefTests(unittest.TestCase):
 def test_new_actor_free_daylight_mountain_plans_use_verified_relief(self):
  shots,_,meta=build('Subah pahaadon par door tak hara bhara nazara hai.')
  self.assertEqual(meta['routes'],['procedural'])
  q=shots[0];self.assertEqual(q['distant_relief'],'thermal-slope-v1')
  legacy={k:v for k,v in q.items() if k not in ('distant_relief','distant_stands','scenic_forest','landscape_camera')}
  self.assertEqual(resolve_route(legacy,'mixed'),'procedural')
  self.assertNotEqual(route_world_key(legacy),route_world_key(q))
 def test_unsupported_weather_cast_and_unknown_version_rejected(self):
  q=build('A dry mountain landscape in daylight.')[0][0]
  for changes in ({'wet':True},{'actor_profile':{'id':'unsupported'}},{'distant_relief':'unknown'},{'light':'twilight'}):
   with self.subTest(changes=changes),self.assertRaises(ValueError):resolve_route({**q,**changes},'mixed')
if __name__=='__main__':unittest.main()
