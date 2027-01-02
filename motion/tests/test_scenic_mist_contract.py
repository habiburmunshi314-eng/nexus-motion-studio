import pathlib,sys,unittest
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'three'))
from scenic_mist_contract import *
Q={'scenic_forest':'tevy-stands-v1','landscape_camera':'arc-distance-v1','distant_stands':'temperate-stand-v1','distant_relief':'thermal-slope-v1','scene':'mountain','location':'mountain','light':'day','camera':'push','wet':False,'actor_profile':None,'crowd_count':0,'layout':123}
class MistContractTests(unittest.TestCase):
 def test_select_explicit(self):
  for s in ('Morning panorama above a misty mountain forest.','Subah dhund bhara hara bhara pahaadi nazara.','Subah kohra aur pahaadi jungle ka aerial nazara.'):
   self.assertTrue(mist_requested(s))
   self.assertEqual(select_scenic_mist([{**Q,'text':s}],lambda q:q['layout'])[0]['scenic_mist'],MIST_VERSION)
 def test_clear_or_unsupported(self):
  for s in ('A beautiful mountain forest vista.','The mountain has no mist.','Fog-free panorama.','Kohra nahi tha.','Mist and clear sky.','A tropical misty forest.','Rain and fog in a mountain forest.'):
   self.assertFalse(mist_requested(s),s)
   self.assertNotIn('scenic_mist',select_scenic_mist([{**Q,'text':s}],lambda q:q['layout'])[0])
  for changes in ({'wet':True},{'actor_profile':{'id':'x'}},{'light':'night'},{'scenic_forest':None}):
   row={**Q,**changes,'text':'misty day panorama'}
   self.assertNotIn('scenic_mist',select_scenic_mist([row],lambda q:q['layout'])[0])
   with self.assertRaises(ValueError):validate_scenic_mist({**row,'scenic_mist':MIST_VERSION},'mixed')
 def test_world_consistency_and_evidence(self):
  rows=select_scenic_mist([{**Q,'text':'Misty panorama.'},{**Q,'camera':'arc','text':'Distant trees.'}],lambda q:q['layout'])
  self.assertEqual([r.get('scenic_mist') for r in rows],[MIST_VERSION]*2)
  q=rows[0];meta={'scenic_mist':MIST_VERSION,'mist':{'params':MIST_PARAMS,'materials':44}}
  verify_scenic_mist(q,meta);verify_scenic_mist(Q,{})
  with self.assertRaises(ValueError):verify_scenic_mist(q,{**meta,'mist':{'params':MIST_PARAMS,'materials':0}})
  with self.assertRaises(ValueError):verify_scenic_mist(Q,meta)
 def test_conflicting_group(self):
  rows=[{**Q,'text':'A misty mountain view.'},{**Q,'camera':'arc','text':'No mist now, clear view.'}]
  self.assertTrue(all('scenic_mist' not in r for r in select_scenic_mist(rows,lambda q:q['layout'])))
class PlannerIntegrationTests(unittest.TestCase):
 def test_existing_scenic_plan_opt_in(self):
  from plan_lab_job import build
  from scene_route import resolve_route,route_world_key
  for text in ('Subah dhund bhara pahaadi jangal ka nazara hai.','A misty forested mountain panorama in daylight.'):
   q,t,m=build(text)
   self.assertEqual(q[0].get('scenic_mist'),MIST_VERSION,text)
   self.assertEqual(resolve_route(q[0],'mixed'),'procedural')
   self.assertTrue(t[0]['tevy'])
   plain={k:v for k,v in q[0].items() if k!='scenic_mist'}
   self.assertNotEqual(route_world_key(q[0]),route_world_key(plain))
  for text in ('Subah pahaadon par door tak hara bhara nazara hai.','A forested mountain panorama in daylight without mist.','A dry mountain in daylight.'):
   q,t,m=build(text)
   self.assertTrue(all('scenic_mist' not in s for s in q),text)
 def test_join_checks_actual_mist_evidence(self):
  from plan_lab_job import build
  from shard_contract import validate_manifests
  q,_,m=build('A misty forested mountain panorama in daylight.',smoke_frames=2)
  rail={'railStyle':q[0]['camera'],'railFrames':2,'railMinTerrainClearance':29,'railMaxStep':.23,'railTravel':.23,'railPathHash':'4a348d68','railGroundProbes':2,'railGroundError':1e-13}
  scenic={'tevyTrees':196,'tevyFerns':32,'tevyLODs':[27,85,84],'tevyAnchorError':.025,'tevyTriangles':2931960,'tevySpecies':['european-beech','scots-pine','silver-birch']}
  stands={'standTrees':1044,'standSpecies':[443,601],'standTriangles':506492,'standRootError':1e-13,'standProbes':25,'standLayoutHash':'452e22ee'}
  relief={'reliefGrid':[145,141],'reliefCell':4,'reliefIterations':12,'reliefMassError':1e-9,'reliefMoved':1.,'reliefPeakDelta':1.}
  def shard(i,materials=44,version=MIST_VERSION):
   row={'frame':i,'eye':[.23*i,30,0],'target':[0,45,-230],'clearance':30}
   report={'shot':0,'global_start':i,'global_end':i+1,'route':'procedural','world_offset':0,'world_frame_start':i,'world_frame_end':i+1,'actor':None,'distant_relief':'thermal-slope-v1','relief':relief,'distant_stands':'temperate-stand-v1','stands':stands,'scenic_forest':'tevy-stands-v1','landscape_camera':'arc-distance-v1','rail':rail,'scenic':scenic,'rail_rows':[row],'scenic_mist':version,'mist':{'params':MIST_PARAMS,'materials':materials}}
   return {'plan_id':m['plan_id'],'backend':'mixed','status':'shard_rendered_lab','start':i,'end':i+1,'frames':1,'size':[1080,1920],'fps':30,'shots':[report]}
  self.assertEqual(len(validate_manifests(q,[shard(0),shard(1)])),2)
  for bad in (shard(1,45),shard(1,0),shard(1,44,'unknown')):
   with self.assertRaises(ValueError):validate_manifests(q,[shard(0),bad])
if __name__=='__main__':unittest.main()
