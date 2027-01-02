from pathlib import Path
import copy,json,sys,unittest
ROOT=Path(__file__).resolve().parent;MOTION=ROOT.parent;THREE=MOTION/'three'
sys.path[:0]=[str(THREE),str(MOTION)]
from rocketbox_contract import generic_gesture,eligible,validate_meta,validate_compact_row,choose_actor
from phone_contract import eligible_phone
from plan_lab_job import build
F=json.loads((THREE/'rocketbox_phone_fixture.json').read_text())
class TestRocketboxPhone(unittest.TestCase):
 def test_explicit_alias_and_hold(self):
  for s in ['Subah sookhe jungle mein ek mahila phone kaan se lagakar khadi hai.','In a dry forest in daylight, an adult woman holds a phone to her ear.']:
   self.assertEqual(generic_gesture(s),'phone_talk')
   p,_,m=build(s);self.assertEqual(m['frames'],71);self.assertEqual(m['routes'],['rocketbox']*2)
   self.assertEqual([x['frames'] for x in p],[35,36])
   self.assertTrue(all(eligible(q) and eligible_phone(q) for q in p))
   p,_,m=build(s,smoke_frames=1)
   self.assertEqual(m['frames'],2)
   self.assertTrue(all(x['rocketbox_source_start']==140 and x['rocketbox_frames']==71 for x in p))
  for s in ['In a dry forest in daylight, an adult man holds a phone to his ear.','In a wet forest in daylight, an adult woman holds a phone to her ear.','In a dry forest in daylight, an adult woman picks up a phone.','In a dry forest in daylight, an adult woman holds a phone to her ear and calls home.']:
   self.assertIsNone(generic_gesture(s))
   with self.assertRaises(ValueError):build(s)
 def test_cast_immutable_walk_cup(self):
  s='In a dry forest in daylight, an adult woman walks along a trail. In a dry forest in daylight, an adult woman holds a phone to her ear. In a dry forest in daylight, an adult woman sips from a cup.'
  p,_,m=build(s);self.assertEqual(m['routes'],['rocketbox_walk']*2+['rocketbox']*4)
  self.assertEqual({q['rocketbox_asset'] for q in p},{'Female_Adult_01'})
  self.assertEqual(len({q['actor_profile']['id'] for q in p}),1)
  with self.assertRaises(ValueError):choose_actor(story_key='x',actor_id='0011223344556677',clip='phone_talk',sex='female',used_assets=['Female_Adult_01'])
  q=F['plan'][0]
  for field,val in [('rocketbox_source_start',139),('rocketbox_asset','Female_Adult_08'),('rocketbox_frames',70),('rocketbox_prop','held-cup-v1')]:
   self.assertFalse(eligible({**q,field:val}),field)
 def test_actual_source_clock_and_compact_framing(self):
  m=F['meta'];self.assertEqual(F['rows'][-1]['row']['propEvidence']['summary']['ticks'],71)
  for item in F['rows']:
   q=item['q'];r=item['row'];off=q['start']-q['rocketbox_group'];i=r['frame']-off
   validate_meta(q,m);self.assertEqual(validate_compact_row(q,i,off,r,m),r)
   self.assertEqual(r['propEvidence']['sourceFrame'],140+r['frame']);self.assertEqual(r['camera']['visibleBones'],72)
   for field,val in [('sourceFrame',0),('hPen',.014),('fPen',.012),('near',0),('faceGap',.10),('matrixError',.2)]:
    bad=copy.deepcopy(r);bad['propEvidence'][field]=val
    with self.assertRaises(ValueError):validate_compact_row(q,i,off,bad,m)
   bad=copy.deepcopy(r);bad['propEvidence']['summary']['ticks']-=1
   with self.assertRaises(ValueError):validate_compact_row(q,i,off,bad,m)
   bad=copy.deepcopy(r);bad['camera']['propProjection']['heightFraction']=0
   with self.assertRaises(ValueError):validate_compact_row(q,i,off,bad,m)
   bad=copy.deepcopy(r);bad['camera']['visibleBones']=80
   with self.assertRaises(ValueError):validate_compact_row(q,i,off,bad,m)
   bad=copy.deepcopy(m);bad['prop']['bounds']['max'][1]=.02
   with self.assertRaises(ValueError):validate_meta(q,bad)
if __name__=='__main__':unittest.main()
