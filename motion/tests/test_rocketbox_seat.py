import unittest,json,copy
from pathlib import Path
from rocketbox_seat_contract import eligible_seat,verify_meta,verify_row,verify_compact,verify_step
from rocketbox_contract import generic_gesture,validate_story_identity
from plan_lab_job import build
F=json.loads((Path(__file__).parents[1]/'three'/'rocketbox_seat_fixture.json').read_text())
class AlreadySeated(unittest.TestCase):
 def test_real_render_and_previous_tick(self):
  for f in F:
   q,m,res=f['q'],f['meta'],f['res'];n=res['seat']['frame']
   verify_meta(q,m);r=verify_row(q,n,0,res,m);verify_compact(q,n,0,r,m);verify_step(f['previous'],r)
 def test_support_tampering(self):
  f=F[0];q,m,res=f['q'],f['meta'],f['res'];n=res['seat']['frame']
  for key,value in [('hardHits',[1]*7),('contact',0),('penetration',.035)]:
   r=copy.deepcopy(res);r['seat']['seat'][key]=value
   with self.assertRaises(ValueError):verify_row(q,n,0,r,m)
  r=copy.deepcopy(res);r['seat']['foot']['left']['gap']=.08
  with self.assertRaises(ValueError):verify_row(q,n,0,r,m)
  self.assertFalse(eligible_seat({**q,'rocketbox_frames':122}))
 def test_automatic_narrow_and_same_cast(self):
  for script,asset in [('Subah sookhe jungle mein ek aadmi kursi par baitha hai.','Male_Adult_01'),('In a dry woodland in daylight, an adult woman is seated on a chair.','Female_Adult_01')]:
   p,_,m=build(script,smoke_frames=1)
   self.assertEqual(set(m['routes']),{'rocketbox_seat'});self.assertTrue(m['needs_rocketbox']);self.assertFalse(m['needs_cast'])
   self.assertEqual({q['rocketbox_asset'] for q in p},{asset})
   self.assertTrue(all(q['rocketbox_frames']<=120 for q in p))
  p,_,m=build('Subah sookhe jungle mein ek mahila raaste par chalti hai. Subah sookhe jungle mein ek mahila kursi par baithi hai. Subah sookhe jungle mein ek mahila band darwaze par dastak deti hai. Subah sookhe jungle mein ek mahila cup se peeti hai. Subah sookhe jungle mein ek mahila phone kaan par rakhe hai.',smoke_frames=1)
  self.assertEqual(set(m['routes']),{'rocketbox','rocketbox_walk','rocketbox_seat'});self.assertEqual({q['rocketbox_asset'] for q in p},{'Female_Adult_01'});self.assertEqual(len({q['actor_profile']['id'] for q in p}),1);validate_story_identity(p)
 def test_no_transition_claim(self):
  for s in ('In a dry forest in daylight, an adult woman sits down on a chair.','In a dry forest in daylight, an adult man stands up from a chair.','In a dry forest at night, an adult man is seated on a chair.','An adult woman is kneeling.'):
   self.assertIsNone(generic_gesture(s))
