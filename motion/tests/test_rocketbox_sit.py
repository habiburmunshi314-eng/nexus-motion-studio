import unittest,json,copy
from pathlib import Path
from rocketbox_sit_contract import eligible_sit,verify_meta,verify_row,verify_compact,verify_step
from rocketbox_contract import generic_gesture,validate_story_identity
from plan_lab_job import build
F=json.loads((Path(__file__).parents[1]/'three'/'rocketbox_sit_fixture.json').read_text())
class AuthoredSit(unittest.TestCase):
 def test_real_transition_row_and_seam(self):
  q,m,res=F['q'],F['meta'],F['res'];n=res['sit']['frame']
  verify_meta(q,m);r=verify_row(q,n,0,res,m);verify_compact(q,n,0,r,m);verify_step(F['previous'],r);verify_step(*F['seamRows'])
 def test_tamper_transition_support(self):
  q,m,res=F['q'],F['meta'],F['res'];n=res['sit']['frame']
  for k,v in [('compression',.03),('hardHits',[1]*7),('contact',0)]:
   bad=copy.deepcopy(res);bad['sit']['seat'][k]=v
   with self.assertRaises(ValueError):verify_row(q,n,0,bad,m)
  bad=copy.deepcopy(m);bad['seam']['maxAngle']=.005
  with self.assertRaises(ValueError):verify_meta(q,bad)
  self.assertFalse(eligible_sit({**q,'rocketbox_frames':119}))
 def test_exact_plan_same_identity(self):
  p,t,m=build('Subah sookhe jungle mein ek aadmi kursi par baithta hai.')
  self.assertEqual(set(m['routes']),{'rocketbox_sit'});self.assertEqual(m['frames'],118);self.assertTrue(m['needs_rocketbox']);self.assertFalse(m['needs_cast'])
  self.assertTrue(all(eligible_sit(q) for q in p));self.assertEqual({q['rocketbox_asset'] for q in p},{'Male_Adult_01'})
  p,t,m=build('In a dry forest in daylight, an adult man sits down on a chair.',smoke_frames=1)
  self.assertEqual(set(m['routes']),{'rocketbox_sit'});self.assertTrue(all(q['rocketbox_frames']==118 for q in p))
  p,_,m=build('Subah sookhe jungle mein ek aadmi raaste par chalta hai. Subah sookhe jungle mein ek aadmi kursi par baithta hai. Subah sookhe jungle mein ek aadmi kursi par baitha hai. Subah sookhe jungle mein ek aadmi cup se peeta hai.',smoke_frames=1)
  self.assertEqual(set(m['routes']),{'rocketbox_walk','rocketbox_sit','rocketbox_seat','rocketbox'});self.assertEqual({q['rocketbox_asset'] for q in p},{'Male_Adult_01'});self.assertEqual(len({q['actor_profile']['id'] for q in p}),1);validate_story_identity(p)
 def test_unsupported_transition_fail_closed(self):
  for s in ('In a dry forest in daylight, an adult woman sits down on a chair.','In a dry forest in daylight, an adult man stands up from a chair.','Subah sookhe jungle mein ek mahila kursi par baithti hai.'):
   self.assertIsNone(generic_gesture(s))
   with self.assertRaises(ValueError):build(s,smoke_frames=1)
