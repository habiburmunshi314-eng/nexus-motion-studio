from pathlib import Path
import copy,json,sys,unittest
ROOT=Path(__file__).resolve().parent
THREE=ROOT.parent/'three' if (ROOT.parent/'three'/'rocketbox_contract.py').exists() else ROOT
sys.path.insert(0,str(THREE))
from rocketbox_contract import generic_gesture,assign_story_assets,eligible,validate_meta,validate_compact_row
from prop_contract import eligible_prop
F=json.loads((THREE/'rocketbox_prop_fixture.json').read_text())
class TestRocketboxProp(unittest.TestCase):
 def test_narrow_selection(self):
  for t in ['In a dry woodland clearing in daylight, an adult woman sips from a cup.','Subah sookhe jungle mein ek aadmi cup se peeta hai.']:
   self.assertEqual(generic_gesture(t),'drink')
  for t in ['In a dry forest in daylight, an adult man picks up a cup.','In a dry forest in daylight, a named man sips from a cup.','In a wet forest in daylight, an adult woman sips from a cup.','In a dry forest in daylight, an adult woman walks while drinking.','An adult woman drinks from a cup.']:
   self.assertIsNone(generic_gesture(t),t)
 def test_same_actor_and_cap(self):
  for f in F:
   q=copy.deepcopy(f['q']);c=q['rocketbox_asset']
   q0={k:v for k,v in q.items() if k not in ('rocketbox_asset','rocketbox_version','rocketbox_prop','rocketbox_source_start')}
   q1={**q0,'rocketbox_clip':'talk','start':91,'rocketbox_group':91}
   p=assign_story_assets([q0,q1],'single-cast-proof')
   self.assertEqual([x['rocketbox_asset'] for x in p],[c,c]);self.assertTrue(all(eligible(x) for x in p))
   self.assertTrue(eligible_prop(p[0]));self.assertFalse('rocketbox_prop' in p[1])
   with self.assertRaises(ValueError):assign_story_assets([q0,q1],'single-cast-proof',used_assets=[c])
   full=151 if q['actor_profile']['female'] else 181
   large={**q0,'rocketbox_frames':full,'frames':full}
   p=assign_story_assets([large],'full-verified-window')
   self.assertEqual(p[0]['rocketbox_source_start'],0);self.assertTrue(eligible(p[0]))
   self.assertFalse(eligible({**p[0],'rocketbox_source_start':3}))
 def test_actual_fixture_and_tamper(self):
  for f in F:
   q,m,rows=f['q'],f['meta'],f['rows'];validate_meta(q,m)
   for r in rows:
    i=r['frame'];self.assertEqual(validate_compact_row(q,i,0,r,m),r)
    bad=copy.deepcopy(r);bad['propEvidence']['maxPen']=.02
    with self.assertRaises(ValueError):validate_compact_row(q,i,0,bad,m)
    bad=copy.deepcopy(r);bad['propEvidence']['summary']['ticks']-=1
    with self.assertRaises(ValueError):validate_compact_row(q,i,0,bad,m)
    bad=copy.deepcopy(r);bad['camera']['propProjection']['heightFraction']=0
    with self.assertRaises(ValueError):validate_compact_row(q,i,0,bad,m)
   bad=copy.deepcopy(m);bad['prop']['radius']=.05
   with self.assertRaises(ValueError):validate_meta(q,bad)
if __name__=='__main__':unittest.main()
