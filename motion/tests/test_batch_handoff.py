"""Actual batch planner outputs, exact all-story validation, no renderer."""
import unittest,tempfile,sys,json,os,subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(HERE));sys.path.insert(0,str(HERE/'three'))
from three.distinct_cast_batch import main as make_batch
from three.batch_handoff import validate_handoff,write_worker_bundle
from shard_contract import plan_id
S={'male-cup':'In a dry forest in daylight, an adult man sips from a cup.',
   'male-walk':'In a dry forest in daylight, an adult man walks along the trail.',
   'female-cup':'In a dry forest in daylight, an adult woman sips from a cup.',
   'female-door':'In a dry forest in daylight, an adult woman knocks on a closed wooden cabin door.',
   'male-wave':'In a dry forest in daylight, an adult man waves.'}
class Handoff(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
  self.d=Path(self.tmp.name);self.f=self.d/'scripts.json';self.f.write_text(json.dumps(S))
  self.b=self.d/'batch';make_batch(['--input',str(self.f),'--output',str(self.b)])
  self.receipt=json.loads((self.b/'cast_ledger.json').read_text())['ledger_sha256']
 def validate(self,**kw):return validate_handoff(kw.get('scripts',S),self.b,kw.get('sid','male-walk'),kw.get('receipt',self.receipt))
 def test_worker_bundle_exact_original_script_and_reserved_asset(self):
  row=self.validate();d=self.d/'worker';write_worker_bundle(row,d)
  self.assertEqual((d/'script.txt').read_text(),S['male-walk'])
  p=json.loads((d/'plan.json').read_text());m=json.loads((d/'lab_plan_manifest.json').read_text())
  self.assertEqual(plan_id(p),m['plan_id']);self.assertEqual({q['rocketbox_asset'] for q in p},{'Male_Adult_12'})
  self.assertEqual(json.loads((d/'shards.json').read_text()),row['tasks'])
  self.assertWithhold(d,row)
 def assertWithhold(self,d,row):
  with self.assertRaises(ValueError):write_worker_bundle(row,d)
 def test_all_five_reserved_assets_remain_distinct(self):
  rows=[self.validate(sid=sid) for sid in S]
  self.assertEqual(len({r['cast']['asset_sha256'] for r in rows}),5)
 def test_bad_receipt_or_missing_story(self):
  for kw in ({'receipt':'0'*64},{'sid':'../x'},{'sid':'unknown'}):
   with self.assertRaises(ValueError):self.validate(**kw)
 def test_changed_script_held(self):
  with self.assertRaises(ValueError):self.validate(scripts={**S,'male-wave':'Subah sookhe jungle mein ek aadmi haath hilata hai.'})
 def test_changed_other_story_held(self):
  p=self.b/'male-wave'/'plan.json';q=json.loads(p.read_text());q[0]['text']='changed';p.write_text(json.dumps(q))
  with self.assertRaises(ValueError):self.validate()
 def test_shard_tamper_and_missing_record_held(self):
  p=self.b/'female-cup'/'shards.json';q=json.loads(p.read_text());q[0]['end']+=1;p.write_text(json.dumps(q))
  with self.assertRaises(ValueError):self.validate()
  p.unlink()
  with self.assertRaises(ValueError):self.validate()
 def test_ledger_tamper_held(self):
  p=self.b/'cast_ledger.json';q=json.loads(p.read_text());q['prior_used']=['Male_Adult_01'];p.write_text(json.dumps(q))
  with self.assertRaises(ValueError):self.validate()
 def test_cli_success_and_failure_no_partial_output(self):
  env={**os.environ,'PYTHONPATH':str(HERE)+os.pathsep+str(HERE/'three')}
  def run(receipt,d):return subprocess.run([sys.executable,'-m','three.batch_handoff','--input',str(self.f),'--batch-dir',str(self.b),'--story','female-door','--ledger-sha256',receipt,'--output',str(d)],cwd=HERE,env=env,capture_output=True,text=True)
  good=self.d/'good';self.assertEqual(run(self.receipt,good).returncode,0)
  self.assertEqual(json.loads((good/'batch_handoff.json').read_text())['actor_asset'],'Female_Adult_08')
  bad=self.d/'bad';self.assertNotEqual(run('f'*64,bad).returncode,0);self.assertFalse(bad.exists())
if __name__=='__main__':unittest.main()
