import unittest,sys,json,os,tempfile
from unittest.mock import patch
from pathlib import Path
HERE=Path(__file__).resolve().parents[1];sys.path.insert(0,str(HERE));sys.path.insert(0,str(HERE/'three'))
from three.synthetic_batch_worker import SYNTHETIC,build_synthetic_worker
from three.distinct_cast_batch import build_distinct_batch
from plan_lab_job import build
import plan_lab_job
from shard_contract import plan_id
from scene_route import validate_plan_routes
class Proof(unittest.TestCase):
 def test_actual_reserved_source_and_one_frame_shard(self):
  all_=build_distinct_batch(dict(SYNTHETIC));raw,p,t,m,h=build_synthetic_worker(json.dumps(dict(SYNTHETIC)),'male-wave',1)
  self.assertEqual(raw,SYNTHETIC['male-wave']);self.assertEqual(m['frames'],1);self.assertEqual(len(t),1)
  self.assertEqual(p[0]['rocketbox_asset'],all_['male-wave']['cast']['asset'])
  self.assertEqual(h['full_plan_id'],all_['male-wave']['manifest']['plan_id'])
  self.assertEqual(m['plan_id'],plan_id(p));self.assertTrue(m['needs_rocketbox']);self.assertFalse(m['needs_cast']);self.assertFalse(m['needs_vehicle'])
  self.assertEqual(validate_plan_routes(p,'mixed'),['rocketbox'])
 def test_door_and_walk_keep_reserved_source_under_cap(self):
  all_=build_distinct_batch(dict(SYNTHETIC))
  for sid in ('male-walk','female-door','female-cup','male-cup'):
   raw,p,t,m,h=build_synthetic_worker(json.dumps(dict(SYNTHETIC)),sid,1)
   self.assertEqual({q['rocketbox_asset'] for q in p},{all_[sid]['cast']['asset']})
   self.assertTrue(all(q['frames']==1 for q in p));self.assertEqual(m['plan_id'],plan_id(p))
 def test_invalid_private_or_bad_inputs_held(self):
  for obj,sid,cap in (({'male-wave':'private content'},'male-wave',1),(dict(SYNTHETIC),'unknown',1),(dict(SYNTHETIC),'male-wave',0),(dict(SYNTHETIC),'male-wave',13),({},'male-wave',1)):
   with self.assertRaises(ValueError):build_synthetic_worker(json.dumps(obj),sid,cap)
 def test_duplicate_ids_held(self):
  with self.assertRaises(ValueError):build_synthetic_worker('{"male-wave":"x","male-wave":"y"}','male-wave',1)
 def test_real_plan_entrypoint_and_worker_outputs(self):
  with tempfile.TemporaryDirectory() as tmp:
   root=Path(tmp)/'motion'/'three';root.mkdir(parents=True);go=Path(tmp)/'github-output'
   env={'NEXUS_LAB_SCRIPT':'','NEXUS_SYNTHETIC_BATCH_JSON':json.dumps(dict(SYNTHETIC)),
        'NEXUS_SYNTHETIC_BATCH_STORY':'male-wave','NEXUS_SMOKE_FRAMES':'1','GITHUB_OUTPUT':str(go),
        'NEXUS_TEXTURED_LEAD':'false','NEXUS_TEXTURED_FOREST':'false','NEXUS_SEMANTIC_SYNONYMS':'false'}
   with patch.object(plan_lab_job,'ROOT',root),patch.dict(os.environ,env,clear=True):plan_lab_job.main()
   out=root.parent/'output';m=json.loads((out/'lab_plan_manifest.json').read_text());h=json.loads((out/'batch_handoff.json').read_text())
   self.assertEqual((out/'script.txt').read_text(),SYNTHETIC['male-wave']);self.assertEqual(m['frames'],1)
   self.assertEqual(h['actor_asset'],'Male_Adult_04');self.assertEqual(h['plan_id'],m['plan_id'])
   self.assertEqual(go.read_text(),'matrix={"include":[{"index":0,"start":0,"end":1,"route":"rocketbox"}]}\nneeds_cast=false\nneeds_vehicle=false\nneeds_rocketbox=true\n')
 def test_default_entrypoint_same_outputs_without_handoff(self):
  raw=SYNTHETIC['male-wave'];p,t,m=build(raw,smoke_frames=1)
  with tempfile.TemporaryDirectory() as tmp:
   root=Path(tmp)/'motion'/'three';root.mkdir(parents=True);go=Path(tmp)/'github-output'
   env={'NEXUS_LAB_SCRIPT':raw,'NEXUS_SMOKE_FRAMES':'1','GITHUB_OUTPUT':str(go),
        'NEXUS_TEXTURED_LEAD':'false','NEXUS_TEXTURED_FOREST':'false','NEXUS_SEMANTIC_SYNONYMS':'false'}
   with patch.object(plan_lab_job,'ROOT',root),patch.dict(os.environ,env,clear=True):plan_lab_job.main()
   out=root.parent/'output'
   self.assertEqual((out/'script.txt').read_text(),raw)
   self.assertEqual(json.loads((out/'plan.json').read_text()),p);self.assertEqual(json.loads((out/'shards.json').read_text()),t)
   self.assertEqual(json.loads((out/'lab_plan_manifest.json').read_text()),m)
   self.assertFalse((out/'batch_handoff.json').exists())
 def test_conflicting_mode_or_private_script_no_output(self):
  with tempfile.TemporaryDirectory() as tmp:
   root=Path(tmp)/'motion'/'three';root.mkdir(parents=True)
   base={'NEXUS_SYNTHETIC_BATCH_JSON':json.dumps(dict(SYNTHETIC)),'NEXUS_SYNTHETIC_BATCH_STORY':'male-wave','NEXUS_SMOKE_FRAMES':'1'}
   for bad in ({'NEXUS_LAB_SCRIPT':'not a public fixture'},{'NEXUS_TEXTURED_LEAD':'true'},{'NEXUS_SEMANTIC_SYNONYMS':'true'}):
    with patch.object(plan_lab_job,'ROOT',root),patch.dict(os.environ,{**base,**bad},clear=True),self.assertRaises(ValueError):
     plan_lab_job.main()
    self.assertFalse((root.parent/'output').exists())
if __name__=='__main__':unittest.main()
