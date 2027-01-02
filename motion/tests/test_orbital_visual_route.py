import sys,unittest,copy,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'three'))
from plan_lab_job import build
from scene_route import resolve_route,route_world_key
from orbital_visual_contract import verify_meta,render_row,validate_frame,verify_step
SCRIPT='Ek civilian satellite kalpanik neele grah ka chakkar lagata hai.'
class OrbitalTests(unittest.TestCase):
 def test_route(self):
  p,t,m=build(SCRIPT);self.assertEqual(set(m['routes']),{'orbital_visual'});self.assertFalse(m['needs_cast']);self.assertTrue(all(q['actor_profile']is None and q['crowd_count']==0 for q in p));self.assertEqual(len({route_world_key(q)for q in p}),1)
  q,_,m=build(SCRIPT,semantic_context=True,semantic_synonyms=True);self.assertEqual(set(m['routes']),{'orbital_visual'});self.assertEqual(' '.join(x['text']for x in q),SCRIPT)
  for text in ['A civilian satellite transmits a message.','A civilian satellite orbits the real Earth.','A fictional satellite deploys its wings.','A civilian satellite docks with an orbital station.']:
   with self.subTest(text=text),self.assertRaises(ValueError):build(text)
  for edit in [{'wet':True},{'orbital_group':-1},{'frames':152},{'actor_profile':{'id':'person'}},{'crowd_count':2},{'parked':True},{'scene':'space'}]:
   with self.subTest(edit=edit),self.assertRaises(ValueError):resolve_route({**p[0],**edit},'mixed')
 def test_actual_fixture(self):
  f=Path(__file__).resolve().parents[1]/'three'/'orbital_visual_fixture.json';data=json.loads(f.read_text());r=data['ticks'];q=build(SCRIPT,smoke_frames=2)[0][0];meta={**data['meta'],'seed':q['layout'],'world':f"fictional-civilian-satellite-v1-{q['layout']}-0"};verify_meta(meta)
  def row(i,steps):return render_row(q,i,{**meta,**steps[-1],'frame':i,'stepEvidence':steps,'triangles':47864,'ndc':data['ndc']},meta)
  a,b=row(0,[r[0]]),row(1,r[1:3]);verify_step(r[0],r[1])
  for k in ['spin','pivot','camera','path']:
   d=copy.deepcopy(b)
   if k=='spin':d['steps'][0]['spin'][0]=.9
   elif k=='pivot':d['steps'][0]['pivots']['dish'][0]=.4
   elif k=='camera':d['ndc'][0]=1.2
   else:d['steps'][0]['body'][0]=1
   with self.assertRaises(ValueError):validate_frame(d,1)
if __name__=='__main__':unittest.main()
