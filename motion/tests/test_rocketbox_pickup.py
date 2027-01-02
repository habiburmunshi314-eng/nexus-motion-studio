import json,copy,unittest
from pathlib import Path
from rocketbox_pickup_contract import eligible_pickup,verify_meta,verify_row,verify_compact,verify_step
from rocketbox_contract import generic_gesture,validate_story_identity
from plan_lab_job import build
F=json.loads((Path(__file__).parents[1]/'three'/'rocketbox_pickup_fixture.json').read_text())
class ExactPickup(unittest.TestCase):
 def test_actual_grip_and_boundary(self):
  q,m,res=F['q'],F['meta'],F['res'];n=res['pickup']['outputFrame']
  verify_meta(q,m);r=verify_row(q,n,0,res,m);verify_compact(q,n,0,r,m);verify_step(F['previous'],r);verify_step(r,F['after'])
 def test_actual_geometry_tamper(self):
  q,m,res=F['q'],F['meta'],F['res'];n=res['pickup']['outputFrame']
  for k,v in [('triangleHits',[1]*6),('contactSides',{'thumb':[0,0],'index':[0,0]}),('pos',[0,0,0])]:
   bad=copy.deepcopy(res);bad['pickup']['object'][k]=v
   with self.assertRaises(ValueError):verify_row(q,n,0,bad,m)
  self.assertFalse(eligible_pickup({**q,'rocketbox_frames':38}))
 def test_exact_plan_and_identity(self):
  p,t,m=build('In a dry forest in daylight, an adult man picks up a slim carton from a wooden table.')
  self.assertEqual(set(m['routes']),{'rocketbox_pickup'});self.assertEqual(m['frames'],37);self.assertTrue(m['needs_rocketbox']);self.assertFalse(m['needs_cast'])
  p,_,m=build('Subah sookhe jungle mein ek aadmi raaste par chalta hai. Subah sookhe jungle mein ek aadmi mez se patla dibba uthata hai. Subah sookhe jungle mein ek aadmi kursi par baitha hai.',smoke_frames=1)
  self.assertEqual(set(m['routes']),{'rocketbox_walk','rocketbox_pickup','rocketbox_seat'});self.assertEqual({q['rocketbox_asset'] for q in p},{'Male_Adult_01'});self.assertEqual(len({q['actor_profile']['id'] for q in p}),1);validate_story_identity(p)
 def test_unsupported_literal_pickup(self):
  for s in ('In a dry forest in daylight, an adult woman picks up a slim carton from a wooden table.','In a dry forest in daylight, an adult man picks up a large box from a table.','Subah sookhe jungle mein ek aadmi mez par dibba rakhta hai.'):
   self.assertIsNone(generic_gesture(s))
   with self.assertRaises(ValueError):build(s,smoke_frames=1)
