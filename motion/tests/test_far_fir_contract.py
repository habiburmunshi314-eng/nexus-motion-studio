import pathlib,sys,unittest
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'three'))
from far_fir_contract import *
Q={'scenic_forest':'tevy-stands-v1','landscape_camera':'arc-distance-v1','distant_stands':'temperate-stand-v1','distant_relief':'thermal-slope-v1','scene':'mountain','location':'mountain','light':'day','camera':'push','wet':False,'actor_profile':None,'crowd_count':0,'layout':671492}
class FirContract(unittest.TestCase):
 def test_selection(self):
  for text in ['Conifer mountain forest panorama in daylight.','A panoramic fir forest in the mountains.']:
   rows=select_far_fir([{**Q,'text':text},{**Q,'text':'Distant hills.'}],lambda q:q['layout'])
   self.assertEqual([q.get('far_fir') for q in rows],[FIR_VERSION]*2)
  for text in ['A mountain forest vista.','No fir trees.','Tropical conifer mist.','Fir covered barren summit.']:
   self.assertNotIn('far_fir',select_far_fir([{**Q,'text':text}],lambda q:q['layout'])[0])
  with self.assertRaises(ValueError):validate_far_fir({**Q,'far_fir':FIR_VERSION,'actor_profile':{'id':'q'}},'mixed')
 def test_proof(self):
  q={**Q,'far_fir':FIR_VERSION};n=100;p=[]
  for i in (3841,4859):p.append({'seed':Q['layout']+i,'lod':2,'tris':168,'vertices':207,'leafAlpha':.5,'leafMipLevels':11,'top':15,'rootMin':-.64,'scaledRadius':4,'maxRadius':7.3})
  meta={'far_fir':FIR_VERSION,'stands':{'standSpecies':[n,180]},'fir':{'firMode':FIR_VERSION,'firTrees':n,'firTriangles':n*168,'firOldTriangles':n*446,'firPrototypes':p}}
  self.assertIsNotNone(verify_far_fir(q,meta))
  with self.assertRaises(ValueError):verify_far_fir(Q,meta)
  with self.assertRaises(ValueError):verify_far_fir(q,{**meta,'fir':{**meta['fir'],'firTriangles':n*14}})
class FirPlannerIntegration(unittest.TestCase):
 def test_native_plan(self):
  from plan_lab_job import build
  from scene_route import resolve_route,route_world_key
  for text in ('A forested conifer mountain panorama in daylight.','A fir forest mountain panorama in daylight.'):
   q,t,m=build(text)
   self.assertEqual(q[0].get('far_fir'),FIR_VERSION,text)
   self.assertEqual(resolve_route(q[0],'mixed'),'procedural')
   self.assertTrue(t[0]['tevy'])
   plain={k:v for k,v in q[0].items() if k!='far_fir'}
   self.assertNotEqual(route_world_key(q[0]),route_world_key(plain))
  for text in ('Subah pahaadon par door tak hara bhara nazara hai.','A mountain forest panorama in daylight without fir trees.','A misty forested conifer mountain panorama in daylight.'):
   q,t,m=build(text)
   self.assertTrue(all('far_fir' not in s for s in q))
if __name__=='__main__': unittest.main()
