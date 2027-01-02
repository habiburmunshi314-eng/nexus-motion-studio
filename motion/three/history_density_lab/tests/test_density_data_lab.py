"""No rendering; regenerated data-only planner + facade proof."""
from pathlib import Path
import copy,json,os,sys,unittest,tempfile,shutil
from shapely.geometry import Polygon,LineString
from shapely.ops import unary_union
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
import density_infill as d
PR=Path(os.environ.get('HISTORY_PLAN_LAB',str(ROOT.parent/'history_data_lab')))
FR=Path(os.environ.get('HISTORY_FACADE_LAB',str(ROOT.parent/'history_facade_data_lab')))
planner,facade=d.bind_labs(PR,FR)
class DensityTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.plans=[planner.make(seed) for seed in range(2137,2142)]
  cls.results=[d.infill(p,PR,FR) for p in cls.plans]
 def test_five_real_plans(self):
  passes=0
  for original,r in zip(self.plans,self.results):
   p=r['plan'];self.assertEqual(p['roads'],original['roads']);self.assertEqual(p['plaza'],original['plaza'])
   self.assertEqual(p['plots'][:len(original['plots'])],original['plots']);self.assertTrue(r['visual_hold'])
   if r['status']!='PASS_DATA_DENSITY':
    self.assertEqual(p,original);self.assertIsNone(r.get('after'));continue
   passes+=1;self.assertTrue(.60<=r['after']['frontage_ratio']<=.85);self.assertTrue(25<=r['after']['route_length_m']<=40)
   self.assertEqual(r['after']['route_length_m'],r['before']['route_length_m'])
   self.assertGreater(r['after']['frontage_ratio'],r['before']['frontage_ratio'])
   self.assertGreaterEqual(r['after']['qualifying_buildings'],5)
   self.assertTrue(all(s['coverage']>=.48 for s in r['after']['segments'] if s['length_m']>=4))
   self.assertTrue(all(d.dist(a['b'],b['a'])<.001 for a,b in zip(r['route'],r['route'][1:])))
   self.assertEqual(len(set(x['eid'] for x in r['route'])),len(r['route']))
   polygons=[Polygon(a['footprint']) for a in p['plots']]
   self.assertTrue(all(a.distance(b)>=.35-1e-6 for i,a in enumerate(polygons) for b in polygons[i+1:]))
   reserved=unary_union([LineString(a['points']).buffer(a['width']/2) for a in p['roads']]).union(Polygon(p['plaza']))
   for a in p['plots'][len(original['plots']):]:
    self.assertGreaterEqual(Polygon(a['footprint']).distance(reserved),.35-1e-6)
    if min(a['width'],a['depth'])<3.7:self.assertGreaterEqual(a['stories'],2)
   self.assertEqual(facade.compile_plan(p,p['seed'])['metrics'],r['metrics'])
  self.assertGreaterEqual(passes,3)
 def test_reproducible_seed(self):self.assertEqual(self.results[0],d.infill(self.plans[0],PR,FR))
 def test_tampered_road_rejected(self):
  p=copy.deepcopy(self.plans[0]);p['roads'][0]['width']+=.1
  with self.assertRaises(ValueError):d.infill(p,PR,FR)
 def test_changed_sibling_wrapper_rejected_before_import(self):
  with tempfile.TemporaryDirectory() as t:
   pr=Path(t)/'planner';fr=Path(t)/'facade';pr.mkdir();fr.mkdir()
   for n in ('source_manifest.json','plan_history.py','source_guard.py'):shutil.copyfile(PR/n,pr/n)
   for n in ('pinned_sources.json','facade_data.py'):shutil.copyfile(FR/n,fr/n)
   (pr/'plan_history.py').write_text('raise RuntimeError("must not import")')
   with self.assertRaisesRegex(ValueError,'Changed pinned sibling source'):d.bind_labs(pr,fr)
 def test_single_front_not_counted_twice(self):
  route=[{'a':(0,0),'b':(10,0),'length':10,'width':4.6},{'a':(10,0),'b':(20,0),'length':10,'width':4.6}]
  ff=[{'id':'one','a':(8,3),'b':(12,3),'mid':(10,3),'normal':(0,-1)}]
  q=d.coverage(route,ff,True);self.assertEqual(q['qualifying_buildings'],1);self.assertAlmostEqual(q['covered_frontage_m'],2)
if __name__=='__main__':unittest.main()
