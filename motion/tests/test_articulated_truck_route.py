import sys,unittest,copy,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'three'))
from plan_lab_job import build
from scene_route import resolve_route,route_world_key
from articulated_truck_contract import PIN,FOREST_SHA,verify_meta,render_row,validate_frame,verify_step
SCRIPT='Subah shaant sookhi kacchi sadak par articulated dump truck mudta.'
class TruckTests(unittest.TestCase):
 def test_route(self):
  p,t,m=build(SCRIPT);self.assertEqual(set(m['routes']),{'articulated_truck'});self.assertTrue(all(a['end']-a['start']<=12 for a in t));self.assertFalse(m['needs_cast']);self.assertTrue(all(q['actor_profile']is None and q['crowd_count']==0 for q in p));self.assertEqual(len({route_world_key(q)for q in p}),1)
  q,_,z=build(SCRIPT,semantic_context=True,semantic_synonyms=True);self.assertEqual(set(z['routes']),{'articulated_truck'});self.assertEqual(' '.join(q0['text']for q0 in q),SCRIPT)
  for text in ['An articulated dump truck tips its load.','An articulated dump truck collides in the rain.','A driver rides an articulated dump truck.','An articulated construction hauler parks at night.',SCRIPT+' A fictional planet spins in space.']:
   with self.subTest(text=text),self.assertRaises(ValueError):build(text)
  for edit in [{'wet':True},{'light':'night'},{'articulated_truck_group':-1},{'frames':152},{'actor_profile':{'id':'person'}},{'crowd_count':2},{'parked':True}]:
   with self.subTest(edit=edit),self.assertRaises(ValueError):resolve_route({**p[0],**edit},'mixed')
 def test_actual_fixture(self):
  f=Path(__file__).resolve().parents[1]/'three'/'articulated_truck_fixture.json';data=json.loads(f.read_text());r=data['ticks'];p,_,m=build(SCRIPT,smoke_frames=2);q=p[0];meta={**data['meta'],'seed':q['layout'],'world':f"generic-articulated-hauler-v1-{q['layout']}-0"}
  verify_meta(meta)
  def row(i,steps):return render_row(q,i,{**meta,**steps[-1],'frame':i,'steps':steps,'stepEvidence':steps,'triangles':288000,'fit':data['fit']},meta)
  a,b=row(0,[r[0]]),row(1,r[1:3]);verify_step(r[0],r[1])
  for k in ['wheel','ram','camera']:
   d=copy.deepcopy(b)
   if k=='wheel':d['steps'][0]['wheelsActual']['FL']['gap']=.1
   elif k=='ram':d['steps'][0]['rams']['L']['overlap']=0
   else:d['fit']['occluders']=1
   with self.assertRaises(ValueError):validate_frame(d,1)
if __name__=='__main__':unittest.main()
