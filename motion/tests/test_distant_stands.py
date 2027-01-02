import pathlib,sys,unittest
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'three'))
from plan_lab_job import build
from scene_route import resolve_route,route_world_key
from distant_stand_contract import verify_stands
from shard_contract import validate_manifests
class StandTests(unittest.TestCase):
 def test_forest_only(self):
  q=build('Subah pahaadon par door tak hara bhara nazara hai.')[0][0]
  self.assertEqual(q['distant_stands'],'temperate-stand-v1')
  self.assertNotEqual(route_world_key(q),route_world_key({k:v for k,v in q.items() if k not in ('distant_stands','scenic_forest','landscape_camera')}))
  self.assertEqual(resolve_route(q,'mixed'),'procedural')
  for text in ('A dry mountain landscape in daylight.','A barren mountain with trees absent in daylight.','A tropical mountain forest in daylight.'):
   self.assertTrue(all('distant_stands' not in s for s in build(text)[0]))
  for changes in ({'distant_stands':'unknown'},{'distant_relief':None},{'wet':True}):
   with self.assertRaises(ValueError):resolve_route({**q,**changes},'mixed')
 def test_proof_contract(self):
  evidence={'standTrees':1044,'standSpecies':[443,601],'standTriangles':506492,'standRootError':1e-13,'standProbes':25,'standLayoutHash':'452e22ee'}
  self.assertEqual(verify_stands(evidence)[0],'452e22ee')
  for changes in ({'standTrees':1},{'standSpecies':[1,1043]},{'standTriangles':900001},{'standRootError':.1},{'standProbes':2},{'standLayoutHash':'bogus'}):
   with self.assertRaises(ValueError):verify_stands({**evidence,**changes})
if __name__=='__main__':unittest.main()
