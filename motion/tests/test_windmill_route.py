"""Script-driven narrow windmill route (proof rendering is tested separately)."""
import unittest
from pathlib import Path
import sys
MOTION=Path(__file__).resolve().parents[1]
if (MOTION/"three").is_dir():sys.path[:0]=[str(MOTION/"three"),str(MOTION)]
from plan_lab_job import build
from scene_route import resolve_route,route_world_key
from planner import plan
from windmill_selector import windmill_eligible
from windmill_contract import verify_state,step
class WindmillRoute(unittest.TestCase):
 def test_script_seeds_native_without_cast(self):
  scripts=[('Old windmill turns in mountain meadow in daylight.',3891141201),('Purani pawan chakki pahaadi maidan mein subah ghoomti hai.',4005835131)]
  for script,seed in scripts:
   shots,tasks,meta=build(script,smoke_frames=1);self.assertEqual(len(shots),1)
   q=shots[0];self.assertEqual(q['layout'],seed);self.assertTrue(windmill_eligible(q))
   self.assertEqual(resolve_route(q,'mixed'),'windmill');self.assertEqual(route_world_key(q),('windmill',seed,0,'mountain-historic-windmill-v1'))
   self.assertEqual(tasks,[{'index':0,'start':0,'end':1,'route':'windmill','tevy':True}]);self.assertFalse(meta['needs_cast'])
   self.assertNotIn('windmill_route',plan(script,stationary=False)[0])
   for k,v in [('wet',True),('frames',152),('actor_profile',{}),('crowd_count',2),('light','night'),('civilian_aircraft','x')]:
    with self.assertRaises(ValueError):resolve_route({**q,k:v},'mixed')
 def test_unsupported_context_fails_closed(self):
  for script in ['Old windmill turns in mountain meadow at night.','Old windmill turns in meadow in daylight.','Old windmill turns in mountain meadow in daylight with people.','Old windmill turns in mountain meadow in daylight storm.']:
   with self.assertRaises(ValueError,msg=script):build(script,smoke_frames=1)
if __name__=='__main__':unittest.main()
