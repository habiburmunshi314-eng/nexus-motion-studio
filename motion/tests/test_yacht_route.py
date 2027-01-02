import sys,unittest,copy,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'three'))
from plan_lab_job import build
from scene_route import resolve_route,route_world_key
from yacht_contract import verify_meta,render_row,validate_frame,verify_step
SCRIPT='Subah shaant samundari tat par sailing yacht chalti hai.'
class YachtTests(unittest.TestCase):
 def test_route(self):
  p,t,m=build(SCRIPT);self.assertEqual(set(m['routes']),{'sailing_yacht'});self.assertFalse(m['needs_cast']);self.assertTrue(all(q['actor_profile']is None and q['crowd_count']==0 for q in p));self.assertEqual(len({route_world_key(q)for q in p}),1)
  q,_,m=build(SCRIPT,semantic_context=True,semantic_synonyms=True);self.assertEqual(set(m['routes']),{'sailing_yacht'});self.assertEqual(' '.join(x['text']for x in q),SCRIPT)
  for text in ['A sailing yacht sinks in storm.','A sailboat docks with its crew.','The sailing yacht races at night.','A sailboat captain climbs into the cockpit.']:
   with self.subTest(text=text),self.assertRaises(ValueError):build(text)
  for edit in [{'wet':True},{'light':'night'},{'yacht_group':-1},{'frames':152},{'actor_profile':{'id':'person'}},{'crowd_count':2},{'parked':True}]:
   with self.subTest(edit=edit),self.assertRaises(ValueError):resolve_route({**p[0],**edit},'mixed')
 def test_actual_fixture(self):
  f=Path(__file__).resolve().parents[1]/'three'/'yacht_fixture.json';data=json.loads(f.read_text());r=data['ticks'];q=build(SCRIPT,smoke_frames=2)[0][0];meta={**data['meta'],'seed':q['layout'],'world':f"calm-sailing-yacht-v1-{q['layout']}-0"};verify_meta(meta)
  def row(i,steps):return render_row(q,i,{**meta,**steps[-1],'frame':i,'stepEvidence':steps,'triangles':179350,'ndc':data['ndc'],'errors':data['errors']},meta)
  a,b=row(0,[r[0]]),row(1,r[1:3]);verify_step(r[0],r[1])
  for k in ['heel','sail','wave','camera']:
   d=copy.deepcopy(b)
   if k=='heel':d['steps'][0]['roll']=.9
   elif k=='sail':d['steps'][0]['sourceVisible']['genoa_furled']=True
   elif k=='wave':d['waveErrors'][0]=1
   else:d['ndc'][0]=1.1
   with self.assertRaises(ValueError):validate_frame(d,1)
if __name__=='__main__':unittest.main()
