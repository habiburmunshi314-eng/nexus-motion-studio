import sys,unittest,copy,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'three'))
from plan_lab_job import build
from scene_route import resolve_route,route_world_key
from bicycle_contract import PINS,FOREST_SHA,verify_meta,render_row,validate_frame,verify_step
from shard_contract import validate_manifests
SCRIPT='Subah shaant sookhi pakki pahadi sadak par mahila cyclist chalti hai.'
class BicycleTests(unittest.TestCase):
 def test_route(self):
  p,t,m=build(SCRIPT);self.assertEqual(set(m['routes']),{'bicycle'});self.assertTrue(all(a['end']-a['start']<=15 for a in t));self.assertFalse(m['needs_cast']);self.assertIsNone(p[0]['actor_profile']);self.assertEqual(route_world_key(p[0])[0],'bicycle')
  self.assertTrue(all(not q.get('distant_relief') for q in p))
  for txt in ['A woman cyclist races on a quiet dry paved mountain road in daylight.','A female cyclist rides a quiet dry paved mountain road at night.','A female cyclist rides down a steep slope.','A female cyclist rides a quiet dry paved mountain road in daylight with traffic.','A female cyclist stops on a quiet dry paved mountain road in daylight.',SCRIPT+' A fictional planet spins in space.']:
   with self.subTest(txt=txt),self.assertRaises(ValueError):build(txt)
  for edit in [{'wet':True},{'light':'night'},{'bicycle_group':-1},{'bicycle_route':'unknown'},{'location':'city'},{'frames':152},{'actor_profile':{'id':'person'}}]:
   with self.subTest(edit=edit),self.assertRaises(ValueError):resolve_route({**p[0],**edit},'mixed')
 def test_actual_ticks(self):
  f=Path(__file__).resolve().parents[1]/'three'/'bicycle_tick_fixture.json';r=json.loads(f.read_text());p,_,m=build(SCRIPT,smoke_frames=2);q=p[0]
  meta={'actor':None,'rider_source':'tevy-cyclist-v1-lod0','world':f"generic-female-cyclist-v1-{q['layout']}-0",'seed':q['layout'],'sourceShas':{n:v['sha256']for n,v in PINS.items()},'sourceTriangles':{n:v['triangles']for n,v in PINS.items()},'riderHeight':1.688*1.1,'bikeScale':.92,'forestManifestSHA':FOREST_SHA,'landscape':json.loads(f.with_name('bicycle_landscape_fixture.json').read_text())};verify_meta(meta)
  def row(f,steps):return render_row(q,f,{**meta,**steps[-1],'frame':f,'stepEvidence':steps,'triangles':288000},meta)
  a,b=row(0,[r[0]]),row(1,r[1:3]);verify_step(r[0],r[1])
  bad=copy.deepcopy(b);bad['steps'][0]['pedals']['L']['soleGap']=.15
  with self.assertRaises(ValueError):validate_frame(bad,1)
if __name__=='__main__':unittest.main()
