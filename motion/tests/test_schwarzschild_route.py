import sys,unittest,copy
from pathlib import Path
from math import tan,asin,sqrt
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'three'))
from plan_lab_job import build
from scene_route import resolve_route,route_world_key
from quality_render import route_url
from schwarzschild_contract import *
from shard_contract import validate_manifests
class SchwarzschildTests(unittest.TestCase):
 def test_generic_script_and_exact_guards(self):
  for s in ['Schwarzschild black hole aur chamakti gas ki disk.','A non-rotating black hole with a glowing gas disk.']:
   p,t,m=build(s);self.assertEqual(set(m['routes']),{'schwarzschild'});self.assertTrue(all(q['actor_profile'] is None for q in p));self.assertTrue(route_url(p[0],'schwarzschild').startswith('schwarzschild_scene.html?seed='))
  for s in ['A rotating Kerr black hole with an accretion disk.','Schwarzschild black hole without an accretion disk.','M87 Schwarzschild black hole with an accretion disk.','Astronaut falls into a Schwarzschild black hole with an accretion disk.']:
   with self.subTest(s=s),self.assertRaises(ValueError):build(s)
  p,_,_=build('A non-rotating black hole with a glowing gas disk.')
  for edits in [{'blackhole_style':'invalid'},{'blackhole_group':True},{'actor_profile':{'id':'a'}},{'location':'mountain'},{'frames':181}]:
   with self.subTest(edits=edits),self.assertRaises(ValueError):resolve_route({**p[0],**edits},'mixed')
 def synthetic_row(self,q,n,meta):
  # Deliberately synthetic numerical fixtures; actual independent GPU evidence is in proof manifest.
  p=expected_camera(q['layout'],n,q['blackhole_style']);B=3*sqrt(3)/2
  uv=UV+[[tan(asin(k*B*sqrt(1-1/p['r'])/p['r']))/p['focal'],0] for k in (.9,1.1)]
  rays=[]
  for v in uv:
   status,h,e=trace_reference(p,v)
   rays.append({'uv':v,'gpu':{'status':status,'firstHit':round(h[0]*255/14)*14/255 if h else 0},'cpu':{'status':status,'hits':h,'invariantError':e}})
  return render_row(q,n,{'world':meta['world'],'seed':q['layout'],'frame':n,'actor':None,'illustration':True,'renderer':'webgl2-fullscreen','pose':p,'pos':dict(zip('xyz',p['pos'])),'rays':rays},meta)
 def test_contract_and_shard_join(self):
  p,_,m=build('A non-rotating black hole with a glowing gas disk.',smoke_frames=2);q=p[0]
  meta={'actor':None,'world':VERSION+'-'+str(q['layout'])+'-'+str(q['blackhole_group']),'seed':q['layout'],'version':VERSION,'style':q['blackhole_style'],'source':SOURCE,'shader':'schwarzschild-orbit-rk4','normalizedRs':1,'disk':[3,14],'raySteps':600}
  rows=[self.synthetic_row(q,n,meta) for n in (0,1)]
  def shard(i,prev,row):
   r={'shot':0,'route':'schwarzschild','global_start':i,'global_end':i+1,'world_offset':0,'world_frame_start':i,'world_frame_end':i+1,'actor':None,'illustration':True,'blackhole_meta':meta,'blackhole_rows':[row],'blackhole_previous_pose':prev}
   return {'plan_id':m['plan_id'],'backend':'mixed','status':'shard_rendered_lab','start':i,'end':i+1,'frames':1,'size':[1080,1920],'fps':30,'shots':[r]}
  a,b=shard(0,None,rows[0]),shard(1,rows[0]['pose'],rows[1])
  self.assertEqual(len(validate_manifests(p,[a,b])),2)
  with self.assertRaises(ValueError):validate_manifests(p,[a,shard(1,'a'*64,rows[1])])
  wrong=copy.deepcopy(rows[1]);wrong['rays'][-2]['gpu']['status']='escape'
  with self.assertRaises(ValueError):verify_row(q,1,wrong)
  wrong=copy.deepcopy(rows[1]);wrong['camera']['pos'][0]+=1
  with self.assertRaises(ValueError):verify_row(q,1,wrong)
if __name__=='__main__':unittest.main()
