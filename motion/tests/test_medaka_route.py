import unittest,sys,importlib,json
from pathlib import Path
from copy import deepcopy
MOTION=Path(__file__).resolve().parents[1]
if (MOTION/'three').is_dir():sys.path[:0]=[str(MOTION/'three'),str(MOTION)]
from plan_lab_job import build
from planner import plan
from scene_route import resolve_route,route_world_key
from medaka_selector import requested,eligible,ROUTE
from medaka_contract import verify_meta,verify_state,render_row,verify_camera_position
class MedakaRoute(unittest.TestCase):
 def test_scripts(self):
  for s,seed,n in [('Medaka rice fish swim in a clear shallow freshwater stream in daylight.',2340757839,157),('Din mein saaf meethe paani ki chhoti dhaara mein medaka machhliyan tairti hain.',2554336858,167)]:
   p,t,m=build(s);self.assertEqual(m['frames'],n);self.assertTrue(all(eligible(q) and resolve_route(q,'mixed')=='medaka' and q['layout']==seed for q in p));self.assertEqual(len(set(map(route_world_key,p))),1);self.assertFalse(m['needs_cast']);self.assertFalse(any(q.get('medaka_route') for q in plan(s,stationary=False)));self.assertEqual(build(s,smoke_frames=1)[2]['frames'],2)
   for k,v in [('wet',True),('light','night'),('actor_profile',{}),('crowd_count',3),('volcano_route','x'),('frames',182),('fort_version','x'),('tropical_version','x'),('location','sea')]:
    with self.assertRaises(ValueError):resolve_route({**p[0],k:v},'mixed')
 def test_fail_closed(self):
  for s in ['Medaka rice fish swim in the ocean near a coral reef.','Medaka rice fish swim in a deep clear freshwater stream in daylight.','Medaka rice fish swim in a clear shallow freshwater stream in daylight with people.','Medaka rice fish swim in a clear shallow freshwater stream in daylight in a storm.']:
   self.assertFalse(requested(s))
   with self.assertRaises(ValueError):build(s,smoke_frames=1)
 def test_actual_frame0_fixture(self):
  q=build('Medaka rice fish swim in a clear shallow freshwater stream in daylight.')[0][0]
  j=json.loads((MOTION/'three'/'medaka_proof_fixture.json').read_text());r=j['frame0'];m=j['meta']
  self.assertTrue(verify_meta(q,m));self.assertTrue(verify_state(q,0,r));self.assertTrue(render_row(q,0,r,m))
  for k,v in [('bones',38),('assetHash','bad'),('plants',0),('fishCount',1)]:
   with self.assertRaises(ValueError):verify_meta(q,{**m,k:v})
  self.assertEqual(verify_camera_position(q,r),r['pos'])
  for k,v in [('minPairs',0),('minWater',0),('bedErr',.1),('pose','bad'),('pos',None),('pos',{'x':0,'y':0,'z':0}),('cameraWater',.01),('cameraBedErr',.1),('cameraDirection',[0,0,0])]:
   with self.assertRaises(ValueError):render_row(q,0,{**r,k:v},m)
  rr=deepcopy(r);rr['global']['actualVertexEvaluations']=1
  with self.assertRaises(ValueError):verify_state(q,0,rr)
 def test_direct_import(self):
  s=importlib.import_module('three.medaka_selector');c=importlib.import_module('three.medaka_contract');self.assertEqual(s.ROUTE,ROUTE);self.assertEqual(c.ROUTE,ROUTE);self.assertTrue(callable(c.verify_meta));self.assertTrue(callable(c.verify_boundary))
if __name__=='__main__':unittest.main()
