import pathlib,sys,unittest,math
HERE=pathlib.Path(__file__).resolve().parents[1]/'three'
sys.path.insert(0,str(HERE))
from plan_lab_job import build
from planner import plan
from scene_route import resolve_route,route_world_key
from waterfall_contract import verify_meta,verify_row,pose,ROCK_PINS,MODEL_PINS
from shard_contract import validate_manifests
class WaterfallRouteTests(unittest.TestCase):
 def test_generic_only_and_legacy(self):
  text='Subah pahaadi jungle mein jharna behta hai.'
  p,t,m=build(text)
  self.assertEqual(m['routes'],['waterfall']);self.assertTrue(all(x['tevy'] for x in t));self.assertEqual(p[0]['layout'],1732887418)
  self.assertIsNone(p[0]['actor_profile']);self.assertEqual(p[0]['crowd_count'],0)
  self.assertNotIn('waterfall_route',plan(text)[0])
  for s in ['A person watches a mountain waterfall in daylight.','Subah tropical pahaad ka jharna.','Mountain waterfall at night.','Niagara waterfall in a mountain valley in daylight.','Subah pahaad mein jharna nahi hai.']:
   with self.subTest(s=s),self.assertRaises(ValueError):build(s)
  for changes in ({'waterfall_route':'unknown'},{'wet':True},{'location':'sea'},{'actor_profile':{'id':'x'}}):
   with self.subTest(changes=changes),self.assertRaises(ValueError):resolve_route({**p[0],**changes},'mixed')
 def test_exact_native_evidence_and_shard_boundary(self):
  p,_,m=build('Subah pahaadi jungle mein jharna behta hai.',smoke_frames=2);h=18.75;T=math.sqrt(2*h/9.81)
  meta={'actor':None,'world':'mountain-fall-v1-1732887418-0','seed':1732887418,'fallH':h,'fallTime':T,'footZ':-3.9+3.3*T,'treeMetrics':{'count':155,'triangles':895236,'maxRootError':.025,'lods':[28,127]},'rockPins':ROCK_PINS,'modelPins':MODEL_PINS,'fallGroundClearance':2.5,'fallGroundProbes':135,'rimGap':.5,'poolDepth':2.7,'rockEvidence':{'cliffTriangles':27360,'cliffVertices':13937,'cliffCorridor':.22},'frontProbes':117,'minFrontGap':1.58}
  verify_meta(meta)
  with self.assertRaises(ValueError):verify_meta({**meta,'rockPins':[]})
  with self.assertRaises(ValueError):verify_meta({**meta,'minFrontGap':-.01})
  def tick(i):
   q={'frame':i,'minY':.03,'maxY':h,'maxError':0,'maxGeometryError':1e-7,'minSplashY':.021,'maxSplashY':.9,'splashError':1e-7,'fallTime':T,'impact':.02,'impactSpeed':math.sqrt(2*9.81*h),'samples':[0,1+i,1,0,2,1,0,3,1,0,4,1,0,.5,1,0,.7,1]};return {**q,'pose':pose(q,h)}
  first,second=tick(0),tick(1)
  verify_row(first,0,h)
  with self.assertRaises(ValueError):verify_row({**first,'maxGeometryError':.01},0,h)
  def shard(i,row,prev):
   report={'shot':0,'global_start':i,'global_end':i+1,'route':'waterfall','world_offset':0,'world_frame_start':i,'world_frame_end':i+1,'actor':None,'waterfall_meta':meta,'waterfall_rows':[row],'waterfall_previous_pose':prev}
   return {'plan_id':m['plan_id'],'backend':'mixed','status':'shard_rendered_lab','start':i,'end':i+1,'frames':1,'size':[1080,1920],'fps':30,'shots':[report]}
  a,b=shard(0,first,None),shard(1,second,first['pose'])
  self.assertEqual(len(validate_manifests(p,[a,b])),2)
  with self.assertRaises(ValueError):validate_manifests(p,[a,shard(1,second,'0'*64)])
if __name__=='__main__':unittest.main()
