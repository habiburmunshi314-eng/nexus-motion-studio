import copy,json,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'three'))
from plan_lab_job import build
from scene_route import resolve_route,route_world_key
from carriage_contract import PINS,FOREST_SHA,DERIVED,verify_meta,render_row,validate_frame,verify_step
SCRIPT='Subah shaant sookhi jangli kacchi sadak par lakdi ki ghodagadi chalti.'
class HorseCartTests(unittest.TestCase):
 def test_route(self):
  p,t,m=build(SCRIPT);self.assertEqual(set(m['routes']),{'horse_cart'});self.assertTrue(all(a['end']-a['start']<=12 for a in t));self.assertFalse(m['needs_cast']);self.assertTrue(all(q['actor_profile']is None and q['crowd_count']==0 for q in p));self.assertEqual(route_world_key(p[0])[0],'horse_cart');self.assertEqual(len({route_world_key(q)for q in p}),1)
  pc,_,mc=build(SCRIPT,semantic_context=True,semantic_synonyms=True);self.assertEqual(set(mc['routes']),{'horse_cart'});self.assertTrue(all(q['actor_profile'] is None and not q.get('context_binding') for q in pc));self.assertEqual(' '.join(q['text'] for q in pc),SCRIPT)
  for txt in ['A horse-drawn cart crashes on a woodland road.','A driver rides a horse-drawn carriage.','A horse cart drives in wet weather.','A horse cart goes uphill at night.','A horse cart is used by soldiers.',SCRIPT+' A fictional planet spins in space.']:
   with self.subTest(txt=txt),self.assertRaises(ValueError):build(txt)
  for edit in [{'wet':True},{'light':'night'},{'carriage_group':-1},{'carriage_route':'unknown'},{'location':'city'},{'frames':152},{'actor_profile':{'id':'person'}},{'crowd_count':2},{'parked':True}]:
   with self.subTest(edit=edit),self.assertRaises(ValueError):resolve_route({**p[0],**edit},'mixed')
 def test_actual_ticks(self):
  f=Path(__file__).resolve().parents[1]/'three'/'carriage_tick_fixture.json';r=json.loads(f.read_text());p,_,m=build(SCRIPT,smoke_frames=2);q=p[0]
  meta={'actor':None,'horse_source':'grab3d-arabian-horse-rigged','world':f"generic-wooden-horse-cart-v1-{q['layout']}-0",'seed':q['layout'],'sourceShas':{n:v['sha256']for n,v in PINS.items()},'sourceTriangles':{n:v['triangles']for n,v in PINS.items()},'forestManifestSHA':FOREST_SHA,'derivedPins':DERIVED,'cartAudit':r[0]['cartAudit'],'hitchProof':r[0]['hitchProof'],'extensionProof':r[0]['extensionProof'],'cameraVersion':'full-fit-swept-source-bounds-v2','landscape':json.loads(f.with_name('carriage_landscape_fixture.json').read_text())};verify_meta(meta)
  def row(n,steps):return render_row(q,n,{**meta,**steps[-1],'frame':n,'stepEvidence':steps,'triangles':288000,'fit':json.loads(f.with_name('carriage_camera_fixture.json').read_text())},meta)
  a,b=row(0,[r[0]]),row(1,r[1:3]);verify_step(r[0],r[1])
  bad=copy.deepcopy(b);bad['steps'][0]['feet']['frontL']['minY']=.15
  with self.assertRaises(ValueError):validate_frame(bad,1)
  bad=copy.deepcopy(b);bad['steps'][0]['extensionProof'][0]['joinY']=.1
  with self.assertRaises(ValueError):validate_frame(bad,1)
  bad=copy.deepcopy(b);bad['fit']['blocked']=1
  with self.assertRaises(ValueError):validate_frame(bad,1)
  bad=copy.deepcopy(b);bad['steps'][1]['tugActual'][0][1]+=.1
  with self.assertRaises(ValueError):validate_frame(bad,1)
  bad=copy.deepcopy(b);bad['steps'][1]['wheelGap'][0]=.1
  with self.assertRaises(ValueError):validate_frame(bad,1)
if __name__=='__main__':unittest.main()
