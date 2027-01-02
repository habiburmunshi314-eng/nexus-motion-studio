"""Source-only analytic tests; sibling dormant history_data_lab supplies five real planner seeds."""
from pathlib import Path
import copy,hashlib,json,sys,os,unittest,tempfile,shutil
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import facade_data as f
PLAN_LAB=Path(os.environ.get('HISTORY_PLAN_LAB',str(ROOT.parent/'history_data_lab')))
if not (PLAN_LAB/'plan_history.py').is_file():
    raise RuntimeError('Data-only test requires previously verified history_data_lab source (set HISTORY_PLAN_LAB)')
sys.path.insert(0,str(PLAN_LAB))
import plan_history

class HistoricFacadeDataTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plans=[plan_history.make(seed) for seed in range(2137,2142)]
        cls.results=[f.compile_plan(p,p['seed']) for p in cls.plans]
    def test_five_diverse_deterministic_plans(self):
        hashes=[]
        for p,out in zip(self.plans,self.results):
            self.assertEqual(out,f.compile_plan(p,p['seed']))
            hashes.append(hashlib.sha256(json.dumps(out,sort_keys=True).encode()).hexdigest())
            m=out['metrics']
            self.assertGreaterEqual(m['building_count'],12)
            self.assertGreater(m['minimum_entrance_alignment'],.87)
            self.assertGreater(m['opening_sample_checks'],1500)
            self.assertTrue(m['visual_route_hold'])
            self.assertFalse(m['visible_dense_route_acceptance'])
            self.assertFalse(m['local_dense_candidate'])
            self.assertLess(m['best_local_frontage']['frontage_coverage'],.4)
        self.assertEqual(len(set(hashes)),5)
    def test_preexisting_intervals_remain_and_no_wall_or_trim_covers(self):
        for p in self.plans:
            b=p['plots'][0]
            _,sides,idx,_,_=f.frontage_source(p,b)
            slots=f.preexisting_intervals(sides,idx,b,p['seed'])
            before=copy.deepcopy(slots)
            compiled=f.compile_facades(p,b,p['seed'],existing_intervals=slots)
            self.assertEqual(before,slots);self.assertTrue(compiled['source_intervals_unchanged'])
            self.assertEqual(len(compiled['facades']),4)
            for face in compiled['facades']:
                apertures=[f.opening_bounds(x) for x in face['preexisting_openings']]
                solids=[f.Rect(**x) for x in face['wall_panels']]
                trim=[f.Rect(**x['rect']) for x in face['trim']]
                self.assertFalse(any(f.overlap(x,y) for x in apertures for y in solids+trim))
                self.assertTrue(any(x['kind']=='window' for x in face['preexisting_openings']))
                self.assertTrue(all(t['role'] in f.SAFE_ROLES for t in face['trim']))
            malformed=copy.deepcopy(slots);malformed[str(idx)].append(copy.deepcopy(malformed[str(idx)][0]))
            with self.assertRaises(ValueError):f.compile_facades(p,b,p['seed'],existing_intervals=malformed)
            malformed=copy.deepcopy(slots);malformed.pop(str(idx))
            with self.assertRaises(ValueError):f.compile_facades(p,b,p['seed'],existing_intervals=malformed)
    def test_metric_uv_and_union_area(self):
        for out in self.results:
            road=out['road_data']
            mesh=road['pavement_mesh']
            self.assertAlmostEqual(mesh['area_m2'],mesh['triangulated_area_m2'],places=5)
            self.assertGreater(len(mesh['triangles']),300)
            self.assertGreater(road['physical_uv_derivative_tests'],1200)
            self.assertLess(road['metric_uv_max_error'],1e-10)
            self.assertGreater(road['continuous_phase_checks'],700)
            self.assertEqual(road['actor_corridor_width_m'],1.5)
            self.assertEqual(road['cobble_m'],[.14,.12])
    def test_unsafe_input(self):
        p=copy.deepcopy(self.plans[0]);p['roads'][0]['width']=.5
        with self.assertRaises(ValueError):f.compile_plan(p,p['seed'])
        p=copy.deepcopy(self.plans[0]);p['plots'][1]['id']=p['plots'][0]['id']
        with self.assertRaises(ValueError):f.compile_plan(p,p['seed'])
        with self.assertRaises(ValueError):f.compile_plan(self.plans[0],-1)
    def test_source_manifest_tamper(self):
        f.verify_source()
        with tempfile.TemporaryDirectory() as d:
            copy=Path(d)/'copy';shutil.copytree(ROOT,copy)
            source=copy/'upstream/osm/grammar.py';source.write_bytes(source.read_bytes()+b'\n# changed')
            with self.assertRaises(ValueError):f.verify_source(copy)
            manifest=copy/'pinned_sources.json';manifest.write_text('{}')
            with self.assertRaises(ValueError):f.verify_source(copy)

if __name__=='__main__':unittest.main()
