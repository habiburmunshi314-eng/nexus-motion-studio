import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'three'))
from plan_lab_job import build
from scene_route import resolve_route
from tropical_contract import VERSION,eligible,verify_tropical,verify_frame

class TropicalRouteTests(unittest.TestCase):
 def test_explicit_ordinary_mixed_and_fictional(self):
  s='A fictional tropical jungle valley panorama in daylight.'
  p,t,m=build(s,smoke_frames=1)
  self.assertEqual(m['routes'],['tropical_valley']);q=p[0];self.assertTrue(eligible(q));self.assertIsNone(q['actor_profile']);self.assertEqual(q['layout'],2374099089);self.assertEqual(q['tropical_fictional'],True);self.assertNotIn('distant_relief',q);self.assertNotIn('distant_stands',q)
  self.assertEqual(t[0]['route'],'tropical_valley')
  p,t,m=build('Subah shaant samundari tat par car ferry chalti hai.\n'+s,smoke_frames=1)
  self.assertEqual(m['routes'],['civilian_ferry','tropical_valley'])
  self.assertEqual(build('A fictional prehistoric tropical jungle valley panorama in daylight.',smoke_frames=1)[2]['routes'],['tropical_valley'])
 def test_refuse_named_event_unsupported_context(self):
  for s in ('A tropical Amazon jungle valley panorama in daylight.','A tropical jungle valley panorama in daylight with a walking person.','A prehistoric tropical jungle valley panorama in daylight.','A tropical jungle valley panorama at night.','A tropical jungle valley panorama in daylight with birds.'):
   try: _,_,m=build(s,smoke_frames=1)
   except ValueError:continue
   self.assertNotIn('tropical_valley',m['routes'])
  p,_,_=build('A fictional tropical jungle valley panorama in daylight.',smoke_frames=1)
  for edit in ({'wet':True},{'tropical_fictional':False},{'actor_profile':{}},{'location':'sea'},{'crowd_count':3}):
   with self.assertRaises(ValueError):resolve_route({**p[0],**edit},'mixed')
 def test_tamper_proof(self):
  p,_,_=build('A fictional tropical jungle valley panorama in daylight.',smoke_frames=1);q=p[0]
  m=dict(actor=None,version=VERSION,seed=q['layout'],groundVertices=101382,groundTriangles=201480,canopyVertices=113796,canopyTriangles=208132,distinctRidges=16,min=-.7,max=1391,groundProbes=42,anchorMaxError=.00006,riverTriangles=2216,riverDepthRange=[2.07,2.70],riverMeshSamples=1665,foliageBake=True,realCount=160,licensedTriangles=986560,licensedGroundProbes=50,licensedMaxAnchorError=.000003,vineSupports=10,sourceCount=8,figTrees=98,understory=52,foliageBakeSize=384,distantFoliageCards=6601,distantTreeRoots=6601,distantFoliageTriangles=13202,distantGroundProbes=26,distantMaxGroundError=.000018,silhouetteBakes=3)
  self.assertTrue(verify_tropical(q,m))
  for edit in ({'licensedMaxAnchorError':1},{'sourceCount':7},{'distantFoliageTriangles':0},{'riverDepthRange':[4,1]},{'foliageBake':False}):
   with self.assertRaises(ValueError):verify_tropical(q,{**m,**edit})
  r=dict(actor=None,tropicalFrame=0,tropicalVersion=VERSION,tropicalSeed=q['layout'],triangles=965790,tropicalCamera=dict(eye=[-10,84,115],target=[13,73,-560],ground=20,clearance=64))
  self.assertEqual(verify_frame(q,0,r)['frame'],0)
  r['tropicalCamera']['eye'][1]=83
  with self.assertRaises(ValueError):verify_frame(q,0,r)
if __name__=='__main__':unittest.main()
