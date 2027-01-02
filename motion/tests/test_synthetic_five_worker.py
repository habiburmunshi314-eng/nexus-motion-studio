"""Real five-story plans; synthetic aggregate manifests are structural tests
only. Existing route contract tests separately cover real native fixtures."""
import json,sys,unittest,tempfile,os
from pathlib import Path
from unittest.mock import patch
HERE=Path(__file__).resolve().parents[1];sys.path.insert(0,str(HERE));sys.path.insert(0,str(HERE/'three'))
from three.synthetic_batch_worker import SYNTHETIC,build_synthetic_worker
from three import synthetic_batch_audit as audit
import plan_lab_job
from shard_contract import plan_id
BATCH=json.dumps(dict(SYNTHETIC))
class FiveWorker(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.plans={sid:build_synthetic_worker(BATCH,sid,1,first_frame_only=True) for sid in SYNTHETIC}
 def test_exact_five_one_frame_shards_and_full_receipt(self):
  assets=[];ledgers=set()
  for sid,(raw,p,t,m,h) in self.plans.items():
   self.assertEqual(raw,SYNTHETIC[sid]);self.assertEqual(m['frames'],1);self.assertEqual(len(p),1)
   self.assertEqual(t,[{'index':0,'start':0,'end':1,'route':m['routes'][0]}])
   self.assertEqual(m['plan_id'],plan_id(p));self.assertEqual(h['plan_id'],m['plan_id'])
   self.assertTrue(h['first_frame_only']);self.assertTrue(m['needs_rocketbox']);self.assertFalse(m['needs_cast'])
   assets.append(h['actor_sha256']);ledgers.add(h['ledger_sha256'])
  self.assertEqual(len(set(assets)),5);self.assertEqual(len(ledgers),1)
 def test_default_single_smoke_still_caps_each_caption(self):
  _,p,t,m,h=build_synthetic_worker(BATCH,'male-walk',1)
  self.assertGreater(len(p),1);self.assertGreater(m['frames'],1);self.assertNotIn('first_frame_only',h)
 def test_first_frame_mode_strict_exact_five_and_cap_one(self):
  for obj,cap in (({'male-wave':SYNTHETIC['male-wave']},1),(dict(SYNTHETIC),2),(dict(SYNTHETIC),0)):
   with self.assertRaises(ValueError):build_synthetic_worker(json.dumps(obj),'male-wave',cap,first_frame_only=True)
 def test_main_actual_worker_matrix(self):
  with tempfile.TemporaryDirectory() as tmp:
   root=Path(tmp)/'motion'/'three';root.mkdir(parents=True);go=Path(tmp)/'out'
   env={'NEXUS_SYNTHETIC_BATCH_JSON':BATCH,'NEXUS_SYNTHETIC_BATCH_STORY':'female-door',
        'NEXUS_SYNTHETIC_BATCH_FIRST_FRAME_ONLY':'true','NEXUS_SMOKE_FRAMES':'1','GITHUB_OUTPUT':str(go)}
   with patch.object(plan_lab_job,'ROOT',root),patch.dict(os.environ,env,clear=True):plan_lab_job.main()
   h=json.loads((root.parent/'output/batch_handoff.json').read_text())
   self.assertEqual(h['actor_asset'],'Female_Adult_08')
   self.assertIn('matrix={"include":[{"index":0,"start":0,"end":1,"route":"rocketbox"}]}',go.read_text())
 def records(self):
  receipts={};native={}
  for sid,(_,p,_,m,h) in self.plans.items():
   receipts[sid]=h
   q=p[0];route=m['routes'][0]
   seg={'route':route,'shot':0,'frames':1,'global_start':0,'global_end':1,'world_offset':0,'world_frame_start':0,'world_frame_end':1,
        'actor':q['actor_profile']['id'],'modelSha256':h['actor_sha256']}
   for prefix in ('rocketbox','rocketbox_walk'):
    seg.update({prefix+'_meta':{'asset':h['actor_asset'],'modelSha256':h['actor_sha256']},prefix+'_rows':[{'mock':True}],prefix+'_previous_pose':None})
   native[sid]={'status':'lab_shards_joined_not_production_approved','plan_id':m['plan_id'],'frames':1,
                'ranges':[[0,1]],'size':[1080,1920],'fps':30,'backend':'mixed','sha256':'a'*64,'segments':[seg]}
  return receipts,native
 def test_aggregate_structural_validation_calls_native_verifiers(self):
  a,b=self.records()
  # Stub ONLY native physics fixture validation; structural receipt checks
  # and real pinned plan derivation still run. Not a rendered proof claim.
  with patch.object(audit,'validate_meta',side_effect=lambda q,m:m) as sm,patch.object(audit,'validate_compact_row') as sr,patch.object(audit,'verify_walk_meta',side_effect=lambda q,m:m) as wm,patch.object(audit,'verify_compact_walk_row') as wr,patch.object(audit,'verify_audit') as wa:
   r=audit.verify_all(a,b)
  self.assertEqual((sm.call_count,sr.call_count,wm.call_count,wr.call_count,wa.call_count),(4,4,1,1,1))
  self.assertEqual(r['native_frames'],5)
 def test_audit_holds_missing_and_wrong_native_source(self):
  a,b=self.records();missing=dict(a);missing.pop('male-wave')
  with self.assertRaises(ValueError):audit.verify_all(missing,b)
  b['female-cup']['segments'][0]['modelSha256']='0'*64
  # Female-cup is first sorted story, so no mocked native verifier needed.
  with self.assertRaises(ValueError):audit.verify_all(a,b)
 def test_audit_holds_changed_receipt(self):
  a,b=self.records();a['female-cup']={**a['female-cup'],'ledger_sha256':'0'*64}
  with self.assertRaises(ValueError):audit.verify_all(a,b)
 def test_artifact_namespace_workflow_text(self):
  w=(HERE.parent/'.github/workflows/nexus-script-lab.yml').read_text()
  ids=[line for line in w.splitlines() if 'github.run_id' in line]
  self.assertTrue(len(ids)>=16);self.assertTrue(all('synthetic_batch_first_frame_only' in x and "format('-attempt-{0}-synthetic-{1}', github.run_attempt, inputs.synthetic_batch_story)" in x for x in ids))
  group=next(x for x in w.splitlines() if 'group: nexus-auto-lab-' in x)
  self.assertIn("format('-synthetic-{0}', inputs.synthetic_batch_story)",group);self.assertNotIn('run_attempt',group)
  wrapper=(HERE.parent/'.github/workflows/nexus-synthetic-five-worker-proof.yml').read_text()
  self.assertIn('max-parallel: 5',wrapper);self.assertIn('fail-fast: false',wrapper);self.assertIn('synthetic_batch_first_frame_only: true',wrapper)
if __name__=='__main__':unittest.main()
