import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'three'))
from plan_lab_job import build
from planner import plan
from scene_route import route_world_key
from woodland_dressing_contract import *
class WoodlandDressingTest(unittest.TestCase):
 def test_explicit(self):
  shots,tasks,_=build('A woodland forest trail in daylight with fallen logs.',12)
  self.assertEqual(shots[0]['woodland_focus'],'log')
  self.assertTrue(tasks[0]['woodland_scans'])
  self.assertEqual(tasks[0]['route'],'procedural')
  for q in shots:validate_woodland_dressing(q,'mixed')
 def test_held(self):
  for text in ('A woodland forest trail in daylight without fallen logs.','A forest in daylight.','A tropical forest in daylight with fallen logs.','A forest at night with fallen logs.','A man walking in a forest in daylight with fallen logs.'):
   shots=plan(text,stationary=True);select_woodland_dressing(shots,route_world_key);self.assertFalse(any(q.get('woodland_dressing') for q in shots),text)
 def test_malformed(self):
  shots,*_=build('A woodland forest trail in daylight with fallen logs.',12)
  with self.assertRaises(ValueError):verify_woodland_dressing(shots[0],{})
  with self.assertRaises(ValueError):validate_woodland_dressing(dict(shots[0],light='night'),'mixed')
  with self.assertRaises(ValueError):validate_woodland_dressing(dict(shots[0],woodland_focus='garbage'),'mixed')
if __name__=='__main__':unittest.main()
