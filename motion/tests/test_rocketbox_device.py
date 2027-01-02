from pathlib import Path
import copy,json,sys,unittest
ROOT=Path(__file__).resolve().parent;MOTION=ROOT.parent;THREE=MOTION/'three'
sys.path[:0]=[str(THREE),str(MOTION)]
from rocketbox_contract import generic_gesture,eligible,validate_meta,validate_compact_row,choose_actor,pose_digest
from phone_text_contract import eligible_text_phone
from plan_lab_job import build
F=json.loads((THREE/'rocketbox_device_fixture.json').read_text())
class TestRocketboxDevice(unittest.TestCase):
 def test_explicit_aliases_and_reject_unverified(self):
  for s in ['Subah sookhe jungle mein ek mahila haath mein rakhe phone ko dekhti hai.','In a dry forest in daylight, an adult woman looks down at a phone already held in her hand.']:
   self.assertEqual(generic_gesture(s),'phone_text')
   p,_,m=build(s);self.assertEqual(m['frames'],101);self.assertEqual(m['routes'],['rocketbox']*2)
   self.assertEqual([q['frames'] for q in p],[50,51]);self.assertTrue(all(eligible(q) and eligible_text_phone(q) for q in p))
   p,_,m=build(s,smoke_frames=1);self.assertEqual(m['frames'],2);self.assertTrue(all(q['rocketbox_source_start']==90 and q['rocketbox_frames']==101 for q in p))
  for s in ['In a dry forest in daylight, an adult man looks down at a phone already held in his hand.','In a wet forest in daylight, an adult woman looks down at a phone already held in her hand.','In a dry forest in daylight, an adult woman types a message on her phone.','In a dry forest in daylight, an adult woman taps her phone screen.','Subah sookhe jungle mein ek aadmi haath mein rakhe phone ko dekhta hai.']:
   self.assertIsNone(generic_gesture(s));self.assertRaises(ValueError,build,s)
 def test_same_actor_walk_seat_phone_cup(self):
  s='In a dry forest in daylight, an adult woman walks along a trail. In a dry forest in daylight, an adult woman looks down at a phone already held in her hand. In a dry forest in daylight, an adult woman is already seated on a chair. In a dry forest in daylight, an adult woman holds a phone to her ear. In a dry forest in daylight, an adult woman sips from a cup.'
  p,_,m=build(s);self.assertEqual(m['routes'],['rocketbox_walk']*2+['rocketbox']*2+['rocketbox_seat']*2+['rocketbox']*4)
  self.assertEqual({q['rocketbox_asset'] for q in p},{'Female_Adult_01'});self.assertEqual(len({q['actor_profile']['id'] for q in p}),1)
  with self.assertRaises(ValueError):choose_actor(story_key='x',actor_id='0011223344556677',clip='phone_text',sex='female',used_assets=['Female_Adult_01'])
  q=F['plan'][0]
  for field,val in [('rocketbox_source_start',89),('rocketbox_asset','Female_Adult_08'),('rocketbox_frames',100),('rocketbox_prop','held-phone-v1')]:
   self.assertFalse(eligible({**q,field:val}),field)
 def test_actual_source_clock_and_camera(self):
  m=F['meta'];self.assertEqual(F['rows'][-1]['row']['propEvidence']['summary']['ticks'],101)
  for item in F['rows']:
   q=item['q'];r=item['row'];off=q['start']-q['rocketbox_group'];i=r['frame']-off
   validate_meta(q,m);self.assertEqual(validate_compact_row(q,i,off,r,m),r);self.assertEqual(r['propEvidence']['sourceFrame'],90+r['frame']);self.assertEqual(r['camera']['visibleBones'],72)
   for field,val in [('sourceFrame',0),('hPen',.014),('otherPen',.01),('thumbScreenGap',.06),('near',0),('screenTowardHead',.5),('matrixError',.2)]:
    bad=copy.deepcopy(r);bad['propEvidence'][field]=val
    with self.assertRaises(ValueError):validate_compact_row(q,i,off,bad,m)
   bad=copy.deepcopy(r);bad['propEvidence']['summary']['ticks']-=1
   with self.assertRaises(ValueError):validate_compact_row(q,i,off,bad,m)
   bad=copy.deepcopy(r);bad['propEvidence']['thumbPoint'][1]+=.02
   with self.assertRaises(ValueError):validate_compact_row(q,i,off,bad,m)
   bad=copy.deepcopy(r);bad['camera']['propProjection']['heightFraction']=bad['camera']['propProjection']['widthFraction']=0
   with self.assertRaises(ValueError):validate_compact_row(q,i,off,bad,m)
   bad=copy.deepcopy(r);bad['camera']['visibleBones']=80
   with self.assertRaises(ValueError):validate_compact_row(q,i,off,bad,m)
   bad=copy.deepcopy(m);bad['prop']['bounds']['max'][1]=.02
   with self.assertRaises(ValueError):validate_meta(q,bad)
 def test_actual_smoke_second_shard_quaternion(self):
  fixture=F['smokeBoundary'];first,second=fixture['rows'];q=second['q'];r=second['row'];e=r['propEvidence'];m=fixture['meta']
  self.assertEqual(r['frame'],1);self.assertEqual(e['sourceFrame'],91)
  self.assertEqual(pose_digest(second['previousPose']),first['row']['pose'])
  self.assertGreater(e['rawQuaternionNormError'],1e-6)
  self.assertLessEqual(e['rawQuaternionNormError'],4e-6)
  self.assertLessEqual(abs(sum(x*x for x in e['quaternion'])-1),1e-12)
  self.assertEqual(e['matrixError'],0);self.assertEqual(validate_compact_row(q,0,1,r,m),r)
  for field,value in [('rawQuaternionNormError',.02),('quaternion',[1.01,0,0,0])]:
   bad=copy.deepcopy(r);bad['propEvidence'][field]=value
   with self.assertRaises(ValueError):validate_compact_row(q,0,1,bad,m)
  bad=copy.deepcopy(r);bad['propEvidence']['summary']['maxRawQuaternionNormError']=0
  with self.assertRaises(ValueError):validate_compact_row(q,0,1,bad,m)
if __name__=='__main__':unittest.main()
