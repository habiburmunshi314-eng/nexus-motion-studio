import unittest,sys
from unittest.mock import patch
from pathlib import Path
MOTION=Path(__file__).resolve().parents[1]
if (MOTION/'three').is_dir():sys.path[:0]=[str(MOTION/'three'),str(MOTION)]
from plan_lab_job import build
from planner import plan
from scene_route import resolve_route,route_world_key
from rain_selector import eligible,requested
class RainRoute(unittest.TestCase):
 @patch('three.rain_selector.VISUAL_APPROVED',True)
 @patch('rain_selector.VISUAL_APPROVED',True)
 def test_script_seeds(self):
  for s,seed,n in [('Gentle rain falls on empty woodland path with puddles in overcast daylight.',1976838235,150),('Halki baarish mein khaali jungle ke raaste par puddles hain, din mein baadal.',1182692535,161)]:
   p,t,m=build(s);self.assertEqual(m['frames'],n);self.assertTrue(all(eligible(q) and resolve_route(q,'mixed')=='rain_path' and q['layout']==seed for q in p));self.assertEqual(len(set(map(route_world_key,p))),1);self.assertFalse(m['needs_cast']);self.assertFalse(any(q.get('rain_route') for q in plan(s,stationary=False)))
   for k,v in [('wet',False),('light','night'),('actor_profile',{}),('crowd_count',3),('autumn_route','x'),('frames',182),('woodland_dressing','x')]:
    with self.assertRaises(ValueError):resolve_route({**p[0],k:v},'mixed')
 @patch('three.rain_selector.VISUAL_APPROVED',False)
 @patch('rain_selector.VISUAL_APPROVED',False)
 def test_visual_hold(self):
  script='Gentle rain falls on empty woodland path with puddles in overcast daylight.'
  self.assertFalse(requested(script))
  with self.assertRaises(ValueError):build(script,smoke_frames=1)
 def test_fail_closed(self):
  for s in ['Heavy rain on empty woodland path with puddles in overcast daylight.','Gentle rain falls on empty woodland path with puddles at night.','Gentle rain falls on woodland path with puddles in overcast daylight with people.']:
   self.assertFalse(requested(s));
   with self.assertRaises(ValueError):build(s,smoke_frames=1)
if __name__=='__main__':unittest.main()
