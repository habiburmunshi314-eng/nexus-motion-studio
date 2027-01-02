from pathlib import Path
import copy,json,sys,unittest
ROOT=Path(__file__).resolve().parent;MOTION=ROOT.parent;THREE=MOTION/'three'
sys.path[:0]=[str(THREE),str(MOTION)]
from rocketbox_contract import (generic_gesture,assign_story_assets,eligible,validate_meta,validate_compact_row,choose_actor)
from door_contract import eligible_door
from plan_lab_job import build
F=json.loads((THREE/'rocketbox_door_fixture.json').read_text())
class TestRocketboxDoor(unittest.TestCase):
 def test_actual_planner_and_aliases(self):
  for fixture in F:
   story=fixture['story'];self.assertEqual(generic_gesture(story),'knock_door')
   plan,_,meta=build(story)
   self.assertEqual(plan,fixture['plan'])
   self.assertEqual(meta['frames'],95);self.assertEqual(meta['routes'],['rocketbox','rocketbox'])
   self.assertTrue(all(eligible_door(q) and eligible(q) for q in plan))
   self.assertEqual(len({q['rocketbox_asset'] for q in plan}),1)
   smoke,_,meta=build(story,smoke_frames=1)
   self.assertEqual(meta['frames'],2)
   self.assertTrue(all(q['rocketbox_frames']==95 and q['rocketbox_prop']=='fixed-door-v1' for q in smoke))
 def test_hold_unsupported_door_actions(self):
  for s in ['In a dry forest in daylight, an adult man knocks on a closed cabin door.',
            'In a dry forest in daylight, an adult woman opens a closed cabin door.',
            'In a wet forest in daylight, an adult woman knocks on a closed cabin door.',
            'In a dry forest in daylight, a child knocks on a closed cabin door.',
            'In a dry forest in daylight, an adult woman knocks on a closed cabin door and opens it.']:
   self.assertIsNone(generic_gesture(s))
   with self.assertRaises(ValueError):build(s)
  with self.assertRaises(ValueError):choose_actor(story_key='x',actor_id='0011223344556677',clip='knock_door',sex='male')
 def test_same_actor_for_mix(self):
  stories=[
   'In a dry forest in daylight, an adult woman makes conversational hand gestures. In a dry woodland clearing in daylight, an adult woman knocks on a closed wooden cabin door.',
   'In a dry forest in daylight, an adult woman sips from a cup. In a dry forest in daylight, a woman knocks on a closed cottage door.']
  for s in stories:
   p,_,m=build(s);self.assertEqual(m['routes'],['rocketbox']*4);self.assertEqual(len({q['rocketbox_asset'] for q in p}),1)
   self.assertEqual(len({q['actor_profile']['id'] for q in p}),1)
   self.assertTrue(all(eligible(q) for q in p))
   self.assertEqual(p[-1]['rocketbox_prop'],'fixed-door-v1')
   if 'sips' in s:self.assertEqual(p[0]['rocketbox_asset'],'Female_Adult_01')
  q=F[0]['plan'][0]
  for field,val in [('rocketbox_frames',94),('rocketbox_asset','Male_Adult_01'),('rocketbox_prop','held-cup-v1'),('rocketbox_source_start',0)]:
   self.assertFalse(eligible({**q,field:val}),field)
 def test_measured_fixtures_and_reject_tamper(self):
  for fixture in F:
   m=fixture['meta']
   for item in fixture['rows']:
    q=item['q'];r=item['row'];off=q['start']-q['rocketbox_group'];i=r['frame']-off
    validate_meta(q,m);self.assertEqual(validate_compact_row(q,i,off,r,m),r)
    for field,val in [('rightGap',-.01),('bodyGap',.01),('knobClearance',.001),('leftGap',.10)]:
     bad=copy.deepcopy(r);bad['propEvidence'][field]=val
     with self.assertRaises(ValueError):validate_compact_row(q,i,off,bad,m)
    bad=copy.deepcopy(r);bad['propEvidence']['summary']['ticks']-=1
    with self.assertRaises(ValueError):validate_compact_row(q,i,off,bad,m)
    if r['propEvidence']['rightGap']<=.015:
     bad=copy.deepcopy(r);bad['propEvidence']['rayGap']=None
     with self.assertRaises(ValueError):validate_compact_row(q,i,off,bad,m)
    bad=copy.deepcopy(r);bad['camera']['propProjection']['frontView']=False
    with self.assertRaises(ValueError):validate_compact_row(q,i,off,bad,m)
    bad=copy.deepcopy(m);bad['prop']['geometry']['frontZ']+=.04
    with self.assertRaises(ValueError):validate_meta(q,bad)
if __name__=='__main__':unittest.main()
