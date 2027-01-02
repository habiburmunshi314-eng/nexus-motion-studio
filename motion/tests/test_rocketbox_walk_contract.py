import copy,json,unittest
from pathlib import Path
from rocketbox_walk_contract import eligible_walk,verify_walk_meta,verify_walk_row,verify_compact_walk_row,verify_walk_step,verify_audit
from rocketbox_contract import generic_gesture,validate_story_identity
from plan_lab_job import build
F=json.loads((Path(__file__).parents[1]/'three'/'rocketbox_walk_fixture.json').read_text())
class AuthoredWalking(unittest.TestCase):
 def test_actual_render_row_and_seek(self):
  q,m=F['q'],F['meta'];n=F['res']['walk']['frame']
  verify_walk_meta(q,m);r=verify_walk_row(q,n,0,F['res'],m)
  verify_compact_walk_row(q,n,0,r,m);verify_walk_step(F['previousRow'],r)
  verify_audit(F['audit'],F['lastRow'],m)
 def test_tamper_rejected(self):
  q,m=F['q'],F['meta'];n=F['res']['walk']['frame']
  for field,value in [('slipMax',.08),('supportCount',0),('stepCorrection',[1,0])]:
   x=copy.deepcopy(F['res']);x['walk'][field]=value
   with self.assertRaises(ValueError):verify_walk_row(q,n,0,x,m)
  x=verify_walk_row(q,n,0,F['res'],m);x['pose']='f'*64
  with self.assertRaises(ValueError):verify_compact_walk_row(q,n,0,x,m)
  a=copy.deepcopy(F['audit']);a['slipP95']=.015
  with self.assertRaises(ValueError):verify_audit(a,F['lastRow'],m)
 def test_narrow_route_and_legacy(self):
  for script in ('Subah sookhe jungle mein ek aadmi raaste par chalta hai.','In a dry forest in daylight, an adult woman walks along the trail.'):
   p,_,m=build(script,smoke_frames=1,textured_lead=True,textured_forest=True)
   self.assertEqual(set(m['routes']),{'rocketbox_walk'});self.assertTrue(m['needs_rocketbox']);self.assertFalse(m['needs_cast'])
   self.assertTrue(all(eligible_walk(q) for q in p))
  self.assertIsNone(generic_gesture('An adult walks uphill in heavy rain.'))
  _,_,m=build('Subah ek aadmi jungle mein chalta hai.',smoke_frames=1,textured_lead=True,textured_forest=True)
  self.assertEqual(m['routes'],['grounded'])
 def test_mixed_identity(self):
  p,_,m=build('Subah sookhe jungle mein ek aadmi raaste par chalta hai. Subah sookhe jungle mein ek aadmi haath hilata hai. Subah sookhe jungle mein ek aadmi cup se peeta hai.',smoke_frames=1,textured_lead=True,textured_forest=True)
  self.assertEqual(set(m['routes']),{'rocketbox_walk','rocketbox'});self.assertEqual({q['rocketbox_asset'] for q in p},{'Male_Adult_01'})
  self.assertEqual(len({q['actor_profile']['id'] for q in p}),1);validate_story_identity(p)
if __name__=='__main__':unittest.main()
