"""Exact bridge subtype, complete source ticks and actual native frame evidence."""
import copy,json,math,os,subprocess,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'three')]
from plan_lab_job import build
from scene_route import resolve_route,route_world_key,validate_plan_routes
from rocketbox_walk_contract import verify_walk_meta,verify_walk_row,verify_compact_walk_row,verify_walk_step,verify_audit
from bridge_selector import requested,DURATION
from strict_subject_coverage import coverage_report
from three.distinct_cast_batch import build_distinct_batch
from three.registry_metadata import METADATA,describe_existing

F='A woman crosses a wooden footbridge in dry woodland daylight.'
M='A man crosses a wooden footbridge in dry woodland daylight.'
H='Subah sookhe jungle mein ek aurat lakdi ka pul paar karti hai.'
class BridgeTests(unittest.TestCase):
 def test_exact_selection_and_source_choices(self):
  for s,asset in [(F,'Female_Adult_01'),(M,'Male_Adult_01'),(H,'Female_Adult_01')]:
   p,t,m=build(s);self.assertTrue(all(q['bridge_version']=='woodland-footbridge-v1' and q['rocketbox_asset']==asset and q['bridge_clause']==s for q in p))
   self.assertEqual(sum(q['frames']for q in p),DURATION);self.assertEqual(set(m['routes']),{'rocketbox_walk'})
   self.assertTrue(all(x['bridge'] is True and x['end']-x['start']<=12 for x in t))
   self.assertEqual(coverage_report(s,p,m)['known_requirements_held'],0)
   self.assertEqual(describe_existing(p[0],resolve_route=resolve_route),(METADATA['rocketbox_walk'],))
 def test_incompatible_world_and_no_generic_clear(self):
  p,t,m=build(F);q=p[0]
  for edit in [{'wet':True},{'light':'night'},{'bridge_version':'unknown'},{'bridge_clause':'A woman crosses the Brooklyn Bridge.'},{'text':'A woman'},{'rocketbox_asset':'Female_Adult_08'},{'location':'city'},{'rocketbox_frames':100},{'fort_version':'modular-fort-courtyard-v1'},{'crowd_count':2},{'rocketbox_version':None}]:
   with self.subTest(edit=edit),self.assertRaises(ValueError):resolve_route({**q,**edit},'mixed')
  p2,_,_=build(H)
  with self.assertRaises(ValueError):validate_plan_routes(p2[:1],'mixed')
  # Pure ordinary walk must not inherit or silently trigger bridge semantics.
  ordinary='In a dry forest in daylight, an adult woman walks along the trail.'
  q2=build(ordinary)[0][0];self.assertNotIn('bridge_version',q2);self.assertNotEqual(route_world_key(q2),route_world_key(q))
  for s in ['A woman crosses a rope bridge at night.','A man crosses a wooden bridge in the rain.','A child crosses a wooden footbridge in dry woodland daylight.','A man crosses the Brooklyn Bridge in daylight.']:
   self.assertFalse(requested(s));self.assertGreater(coverage_report(s)['known_requirements_held'],0)
  # A shortened smoke is not complete crossing and must not clear coverage.
  p,t,m=build(F,smoke_frames=1);self.assertGreater(coverage_report(F,p,m)['known_requirements_held'],0)
 def test_distinct_allocations_and_context(self):
  b=build_distinct_batch({'a':F,'b':M})
  self.assertEqual({x['cast']['asset']for x in b.values()},{'Female_Adult_01','Male_Adult_01'})
  with self.assertRaises(ValueError):build_distinct_batch({'a':M,'b':'A man walks across a wooden footbridge in dry woodland daylight.'})
  t=F+' In a dry forest in daylight, an adult woman waves.'
  p,tasks,m=build(t);self.assertEqual(len({q['rocketbox_asset']for q in p}),1)
  self.assertEqual(len({q['actor_profile']['id']for q in p}),1)
  with self.assertRaises(ValueError):build(F+' She walks along the trail.',semantic_context=True)
  q=build(F)[0][0]
  with self.assertRaises(ValueError):resolve_route({**q,'context_binding':{'version':'fake'}},'mixed')
 def test_actual_native_samples_and_fixed_clock(self):
  records=json.loads((ROOT/'three'/'rocketbox_bridge_fixture.json').read_text())
  for d in records:
   q,m=d['q'],d['meta'];verify_walk_meta(q,m)
   rows=d['ticks'];self.assertEqual(len(rows),155)
   for a,b in zip(rows,rows[1:]):verify_walk_step(a,b)
   self.assertTrue(all(v['source']=='riverbank-approach' and v['groundPoint'][2]<-2 for v in rows[0]['contact'].values()))
   self.assertTrue(all(v['source']=='riverbank-approach' and v['groundPoint'][2]>2 for v in rows[-1]['contact'].values()))
   self.assertGreater(sum(any(v['source']=='source-wooden-footbridge' and v['phase']=='contact' for v in r['contact'].values())for r in rows),80)
   self.assertTrue(all(r['summary']['minGap']>=-.002 and all(v['rayError']<1e-6 for v in r['contact'].values())for r in rows))
   verify_audit(d['audit'],rows[-1],m)
   for sample in d['samples']:
    s=sample['q'];i=sample['i'];r=sample['res'];row=sample['row']
    self.assertEqual(verify_walk_row(s,i,0,r,m),verify_compact_walk_row(s,i,0,row,m))
    bad=copy.deepcopy(row);bad['contact']['left']['rayError']=.01
    with self.assertRaises(ValueError):verify_compact_walk_row(s,i,0,bad,m)
    bad=copy.deepcopy(row);bad['camera']['position'][0]+=1
    with self.assertRaises(ValueError):verify_compact_walk_row(s,i,0,bad,m)
   bad=copy.deepcopy(m);bad['source']['sha']='0'*64
   with self.assertRaises(ValueError):verify_walk_meta(q,bad)
 def test_direct_renderer_script_import(self):
  env=dict(os.environ);env.pop('PYTHONPATH',None)
  code="import json,sys; from rocketbox_walk_contract import verify_walk_meta; d=json.load(open('rocketbox_bridge_fixture.json'))[0];verify_walk_meta(d['q'],d['meta']);assert 'three' not in sys.modules"
  run=subprocess.run([sys.executable,'-c',code],cwd=ROOT/'three',env=env,text=True,capture_output=True)
  self.assertEqual(run.returncode,0,run.stderr)
if __name__=='__main__':unittest.main()
