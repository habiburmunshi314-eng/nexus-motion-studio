import pathlib,sys,unittest
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'three'))
from plan_lab_job import build
from scene_route import resolve_route
from mountain_rail_contract import verify_rail,rail_row,rail_step
from shard_contract import validate_manifests
class RailTests(unittest.TestCase):
 def test_select_only_scenic_requested(self):
  q,tasks,_=build('Subah pahaadon par door tak hara bhara nazara hai.')
  self.assertEqual(q[0]['scenic_forest'],'tevy-stands-v1')
  self.assertEqual(q[0]['landscape_camera'],'arc-distance-v1');self.assertTrue(all(t['tevy'] for t in tasks))
  for text in ('A dry mountain landscape in daylight.','A forested mountain ground level in daylight.','A tropical mountain forest panorama in daylight.'):
   self.assertTrue(all('landscape_camera' not in s for s in build(text)[0]))
  for edit in ({'scenic_forest':'other'},{'landscape_camera':'unknown'},{'camera':'spin'},{'wet':True}):
   with self.assertRaises(ValueError):resolve_route({**q[0],**edit},'mixed')
 def test_camera_evidence(self):
  q={'camera':'push','frames':108};meta={'railStyle':'push','railFrames':108,'railMinTerrainClearance':29,'railMaxStep':.23,'railTravel':24,'railPathHash':'4a348d68','railGroundProbes':13,'railGroundError':1e-13}
  scenic={'tevyTrees':196,'tevyFerns':32,'tevyLODs':[27,85,84],'tevyAnchorError':.025,'tevyTriangles':2931960,'tevySpecies':['european-beech','scots-pine','silver-birch']}
  self.assertEqual(verify_rail(q,meta,scenic)[0],'4a348d68')
  for bad in ({'railMinTerrainClearance':.1},{'railPathHash':'oops'},{'railMaxStep':.5},{'railFrames':1}):
   with self.assertRaises(ValueError):verify_rail(q,{**meta,**bad},scenic)
  a={'frame':0,'eye':[0,30,0],'target':[0,45,-230],'clearance':30};b={**a,'frame':1,'eye':[0,30,.2]};rail_row(a,0);rail_step(a,b)
  with self.assertRaises(ValueError):rail_step(a,{**b,'eye':[0,30,2]})
 def test_join_rejects_bad_rail_seam(self):
  q,_,m=build('Subah pahaadon par door tak hara bhara nazara hai.',smoke_frames=2)
  rail={'railStyle':q[0]['camera'],'railFrames':2,'railMinTerrainClearance':29,'railMaxStep':.23,'railTravel':.23,'railPathHash':'4a348d68','railGroundProbes':2,'railGroundError':1e-13}
  scenic={'tevyTrees':196,'tevyFerns':32,'tevyLODs':[27,85,84],'tevyAnchorError':.025,'tevyTriangles':2931960,'tevySpecies':['european-beech','scots-pine','silver-birch']}
  stands={'standTrees':1044,'standSpecies':[443,601],'standTriangles':506492,'standRootError':1e-13,'standProbes':25,'standLayoutHash':'452e22ee'}
  relief={'reliefGrid':[145,141],'reliefCell':4,'reliefIterations':12,'reliefMassError':1e-9,'reliefMoved':1.,'reliefPeakDelta':1.}
  def shard(i,x,signature='4a348d68'):
   row={'frame':i,'eye':[x,30,0],'target':[0,45,-230],'clearance':30}
   report={'shot':0,'global_start':i,'global_end':i+1,'route':'procedural','world_offset':0,'world_frame_start':i,'world_frame_end':i+1,'actor':None,'distant_relief':'thermal-slope-v1','relief':relief,'distant_stands':'temperate-stand-v1','stands':stands,'scenic_forest':'tevy-stands-v1','landscape_camera':'arc-distance-v1','rail':{**rail,'railPathHash':signature},'scenic':scenic,'rail_rows':[row]}
   return {'plan_id':m['plan_id'],'backend':'mixed','status':'shard_rendered_lab','start':i,'end':i+1,'frames':1,'size':[1080,1920],'fps':30,'shots':[report]}
  self.assertEqual(len(validate_manifests(q,[shard(0,0),shard(1,.23)])),2)
  for b in [shard(1,2),shard(1,.23,'00000000')]:
   with self.assertRaises(ValueError):validate_manifests(q,[shard(0,0),b])
if __name__=='__main__':unittest.main()
