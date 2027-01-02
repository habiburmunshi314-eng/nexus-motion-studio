"""Exact fictional library guard and actual native proof replay."""
import sys,unittest,copy,json,math,subprocess,os
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'three')]
from plan_lab_job import build
from scene_route import resolve_route,route_world_key
from historic_library_contract import verify_library,verify_frame,replay_frame,requested,CAMERAS
from shard_contract import validate_manifests
from three.registry_metadata import METADATA,describe_existing
SCRIPT='A fictional old stone library reading hall in daylight.'
class HistoricLibraryTests(unittest.TestCase):
 def test_select_and_mixed(self):
  for text in [SCRIPT,'Kalpanik khaali patthar ka pustakalaya din mein.','A fictional empty stone library hall in daylight.']:
   p,t,m=build(text);q=p[0]
   self.assertEqual(m['routes'],['historical_library'])
   self.assertIsNone(q['actor_profile']);self.assertEqual(q['crowd_count'],0);self.assertFalse(m['needs_cast'])
   self.assertTrue(all(x['end']-x['start']<=12 for x in t))
   self.assertEqual(q['text'],text)
   self.assertEqual(describe_existing(q,resolve_route=resolve_route),(METADATA['historical_library'],))
  raw='A fictional old stone fort courtyard in daylight. '+SCRIPT+' A dry wooded forest in daylight.'
  p,t,m=build(raw,smoke_frames=1)
  self.assertEqual(m['routes'],['historical_fort','historical_library','procedural'])
  self.assertEqual(len(set(route_world_key(q) for q in p)),3)
 def test_held_and_conflicts(self):
  for text in ['The Library of Alexandria in daylight.','A man reads a book inside an old stone library in daylight.','A fictional old stone library reading hall at night.','A fictional old stone library reading hall in daylight with people.','The ancient library burns in daylight.','A crowded library in daylight.','A forest near a library in daylight.']:
   self.assertFalse(requested(text))
   with self.subTest(text=text),self.assertRaises(ValueError):build(text)
  q=build(SCRIPT)[0][0]
  for edit in [{'wet':True},{'light':'night'},{'library_version':'unknown'},{'location':'forest'},{'frames':152},{'actor_profile':{'id':'reader'}},{'crowd_count':3},{'library_fictional':False},{'fort_version':'modular-fort-courtyard-v1'},{'alpine_version':'alpine-snow-v1'},{'rain_route':'rain-v1'},{'text':'Named old library.'}]:
   with self.subTest(edit=edit),self.assertRaises(ValueError):resolve_route({**q,**edit},'mixed')
 def test_actual_native_and_shard_replay(self):
  f=json.loads((ROOT/'three'/'historic_library_native_fixture.json').read_text())
  q,p,meta=f['q'],[f['q']],f['meta'];actual,row=f['actual'],f['row']
  verify_library(q,meta);self.assertEqual(verify_frame(q,0,actual),replay_frame(q,0,row))
  m=build(SCRIPT,smoke_frames=1)[2]
  report={'shot':0,'route':'historical_library','global_start':0,'global_end':1,'world_offset':0,'world_frame_start':0,'world_frame_end':1,'actor':None,'library_meta':meta,'library_rows':[row],'fictional':True}
  shard={'plan_id':m['plan_id'],'backend':'mixed','status':'shard_rendered_lab','start':0,'end':1,'frames':1,'size':[1080,1920],'fps':30,'shots':[report]}
  self.assertEqual(len(validate_manifests(p,[shard])),1)
  for key,value in [('sourceShelves',39),('tableSupport',{'legs':4,'connections':5,'maxGroundError':0}),('shelfSupport',[0]*5),('seed',0)]:
   bad=copy.deepcopy(shard);bad['shots'][0]['library_meta']['meta'][key]=value
   with self.subTest(key=key),self.assertRaises(ValueError):validate_manifests(p,[bad])
  for key,value in [('eye',[0,0,0]),('target',[1,1,1]),('frame',1),('triangles',0)]:
   bad=copy.deepcopy(shard);bad['shots'][0]['library_rows'][0][key]=value
   with self.subTest(key=key),self.assertRaises(ValueError):validate_manifests(p,[bad])
  bad=copy.deepcopy(shard);bad['shots'][0]['fictional']=False
  with self.assertRaises(ValueError):validate_manifests(p,[bad])
 def test_direct_renderer_import_mode(self):
  # Native workers execute quality_render.py / join_quality_shards.py directly;
  # only their script directory is automatically on sys.path.
  script="import json,sys; from historic_library_contract import verify_library,verify_frame; assert \'three\' not in sys.modules; f=json.load(open(\'historic_library_native_fixture.json\')); verify_library(f[\'q\'],f[\'meta\']);verify_frame(f[\'q\'],0,f[\'actual\'])"
  env=dict(os.environ);env.pop("PYTHONPATH",None)
  result=subprocess.run([sys.executable,"-c",script],cwd=ROOT/"three",env=env,capture_output=True,text=True,check=False)
  self.assertEqual(result.returncode,0,result.stderr)
 def test_camera_paths_bound_direct_seek(self):
  q=build(SCRIPT)[0][0]
  for cam,v in [('push',0),('arc',1),('pull',2)]:
   for i in range(q['frames']):
    n=i/max(1,q['frames']-1);n=1-n if v==2 else n;u=n*n*(3-2*n)
    a,b,ta,tb=CAMERAS[v];eye=[x+(y-x)*u for x,y in zip(a,b)];target=[x+(y-x)*u for x,y in zip(ta,tb)]
    self.assertTrue(abs(eye[0])<1.5 and 1.4<eye[1]<2.3 and -6<eye[2]<3.5)
    frame=dict(actor=None,library_version=q['library_version'],library_seed=q['layout'],library_frame=i,view=eye,target=target,triangles=1780000)
    verify_frame({**q,'camera':cam},i,frame)
if __name__=='__main__':unittest.main()
