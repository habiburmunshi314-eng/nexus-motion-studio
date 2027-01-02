"""Actual Rocketbox plan-only batch casts; never render or fetch an asset."""
from pathlib import Path
from copy import deepcopy
import sys,unittest,json,tempfile,subprocess,os
from hashlib import sha256
HERE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(HERE/'three'));sys.path.insert(0,str(HERE))
from three.distinct_cast_batch import build_distinct_batch,_match,_options,_eligible_route
from rocketbox_contract import PINS,eligible,validate_story_identity
from plan_lab_job import build
from shard_contract import plan_id

SCRIPTS={
 'm-wave':'In a dry forest in daylight, an adult man waves.',
 'm-talk':'In a dry forest in daylight, an adult man makes conversational hand gestures.',
 'm-cup':'In a dry forest in daylight, an adult man sips from a cup.',
 'f-wave':'In a dry forest in daylight, an adult woman waves.',
 'f-cup':'In a dry forest in daylight, an adult woman sips from a cup.',
}
M1,M4,M12='Male_Adult_01','Male_Adult_04','Male_Adult_12'
F1,F8='Female_Adult_01','Female_Adult_08'

class DistinctCastTests(unittest.TestCase):
 def test_five_actual_unique_assets_and_shas(self):
  batch=build_distinct_batch(SCRIPTS)
  self.assertEqual({x['cast']['asset'] for x in batch.values()},set(PINS['models']))
  self.assertEqual(len({x['cast']['asset_sha256'] for x in batch.values()}),5)
  self.assertEqual(batch['m-cup']['cast']['asset'],M1)
  self.assertEqual(batch['f-cup']['cast']['asset'],F1)
  for sid,r in batch.items():
   p=r['plan'];actor=r['cast']['actor_id'];asset=r['cast']['asset'];sha=r['cast']['asset_sha256']
   self.assertEqual(validate_story_identity(p),{actor:('rocketbox-model-v1',asset,sha)})
   self.assertTrue(all(_eligible_route(q) for q in p))
   self.assertEqual(' '.join(q['text'] for q in p),SCRIPTS[sid])
   self.assertEqual(r['manifest']['plan_id'],plan_id(p))
 def test_repeat_permutation_same_exact_assignment(self):
  a=build_distinct_batch(SCRIPTS)
  b=build_distinct_batch(dict(reversed(tuple(SCRIPTS.items()))))
  self.assertEqual(a,b)
 def test_two_male_cup_scripts_impossible(self):
  cups={'a':SCRIPTS['m-cup'],'b':'Subah sookhe jungle mein ek aadmi cup se peeta hai.'}
  with self.assertRaisesRegex(ValueError,'no complete unique source-asset assignment'):
   build_distinct_batch(cups)
 def test_two_female_cup_scripts_impossible(self):
  cups={'a':SCRIPTS['f-cup'],'b':'Subah sookhe jungle mein ek mahila cup se peeti hai.'}
  with self.assertRaisesRegex(ValueError,'no complete unique source-asset assignment'):
   build_distinct_batch(cups)
 def test_four_male_scripts_exhausted(self):
  many={k:v for k,v in SCRIPTS.items() if k.startswith('m-')}
  many['d']='Subah sookhe jungle mein ek aadmi haath hilata hai.'
  with self.assertRaises(ValueError):build_distinct_batch(many)
 def test_mixed_actions_same_actor_and_identity(self):
  raw=' '.join(SCRIPTS[x] for x in ('m-wave','m-cup','m-talk'))
  r=build_distinct_batch({'both-motion':raw,'other':SCRIPTS['m-wave']})['both-motion']
  self.assertEqual(r['cast']['asset'],M1)
  self.assertEqual(set(r['cast']['clips']),{'wave','talk','drink'})
  self.assertEqual({q['rocketbox_asset'] for q in r['plan']},{M1})
  self.assertEqual(len({q['actor_profile']['id'] for q in r['plan']}),1)
  original,original_tasks,original_manifest=build(raw)
  self.assertEqual(r['tasks'],original_tasks)
  self.assertEqual(r['manifest']['routes'],original_manifest['routes'])
  self.assertEqual([(q['text'],q['start'],q['frames'],q['actor_profile']) for q in r['plan']],
                   [(q['text'],q['start'],q['frames'],q['actor_profile']) for q in original])
 def test_prior_ledger_reserves_actual_model(self):
  with self.assertRaises(ValueError):
   build_distinct_batch({'cup':SCRIPTS['m-cup']},used_assets=[M1])
  a=build_distinct_batch({'wave':SCRIPTS['m-wave']},used_assets=[M1,M4])
  self.assertEqual(a['wave']['cast']['asset'],M12)
 def test_duplicate_story_text_rejected(self):
  with self.assertRaisesRegex(ValueError,'texts must differ'):
   build_distinct_batch({'a':SCRIPTS['m-wave'],'b':'  '+SCRIPTS['m-wave'].upper()})
 def test_unsupported_script_holds_batch(self):
  with self.assertRaises(ValueError):
   build_distinct_batch({'a':SCRIPTS['m-wave'],'b':'A forested mountain panorama in daylight.'})
 def test_invalid_arguments_and_ledger(self):
  for bad in ({},[],{'../x':SCRIPTS['m-wave']},{'x':''}, {str(i):SCRIPTS['m-wave'] for i in range(6)}):
   with self.subTest(bad=bad),self.assertRaises(ValueError):build_distinct_batch(bad)
  for bad in (M1,123,[None],[{}],['UNKNOWN'],[M1,M1]):
   with self.subTest(bad=bad),self.assertRaises(ValueError):build_distinct_batch({'a':SCRIPTS['m-wave']},used_assets=bad)
 def test_exact_search_backtracks_when_greedy_cannot(self):
  # First A candidate M1 prevents B/C from both selecting one of M1/M12.
  # Finite search must backtrack and reserve M4 for A, not fail greedily.
  options={'A':{M1:None,M4:None},'B':{M1:None,M12:None},'C':{M1:None,M12:None}}
  a=_match(options,set())
  self.assertEqual(a['A'],M4)
  self.assertEqual(len(set(a.values())),3)
 def test_tampered_actor_profile_or_route_held(self):
  q,_,_=build(SCRIPTS['m-talk'])
  bad=deepcopy(q);bad[1]['actor_profile']['id']='bad'
  with self.assertRaises(ValueError):_options(SCRIPTS['m-talk'],bad,set())
  bad=deepcopy(q);bad[0]['rocketbox_asset']=F1
  with self.assertRaises(ValueError):_options(SCRIPTS['m-talk'],bad,set())
 def test_no_input_mutation(self):
  original=deepcopy(SCRIPTS)
  build_distinct_batch(SCRIPTS)
  self.assertEqual(SCRIPTS,original)
 def test_door_and_cup_separate_female_scripts(self):
  door='In a dry forest in daylight, an adult woman knocks on a closed wooden cabin door.'
  r=build_distinct_batch({'door':door,'cup':SCRIPTS['f-cup']})
  self.assertEqual(r['cup']['cast']['asset'],F1)
  self.assertEqual(r['door']['cast']['asset'],F8)
  self.assertEqual(r['door']['cast']['clips'],('knock_door',))
  self.assertTrue(all(q.get('rocketbox_prop')=='fixed-door-v1' for q in r['door']['plan']))
  self.assertTrue(all(_eligible_route(q) for q in r['door']['plan']))
 def test_walk_and_cup_separate_male_scripts(self):
  walk='In a dry forest in daylight, an adult man walks along the trail.'
  r=build_distinct_batch({'walk':walk,'cup':SCRIPTS['m-cup']})
  self.assertEqual(r['cup']['cast']['asset'],M1)
  self.assertEqual(r['walk']['cast']['asset'],M12)
  self.assertEqual(r['walk']['cast']['clips'],('walk',))
  self.assertEqual(set(r['walk']['manifest']['routes']),{'rocketbox_walk'})
  self.assertTrue(all(_eligible_route(q) for q in r['walk']['plan']))
 def test_walk_door_cup_wave_same_female_identity(self):
  door='In a dry forest in daylight, an adult woman knocks on a closed wooden cabin door.'
  walk='In a dry forest in daylight, an adult woman walks along the trail.'
  raw=' '.join((door,walk,SCRIPTS['f-cup'],SCRIPTS['f-wave']))
  r=build_distinct_batch({'mixed':raw})['mixed']
  self.assertEqual(r['cast']['asset'],F1)
  self.assertEqual(set(r['cast']['clips']),{'knock_door','walk','drink','wave'})
  self.assertEqual({q['rocketbox_asset'] for q in r['plan']},{F1})
  self.assertEqual({q['actor_profile']['id'] for q in r['plan']},{r['cast']['actor_id']})
  self.assertEqual(set(r['manifest']['routes']),{'rocketbox','rocketbox_walk'})
  self.assertTrue(all(_eligible_route(q) for q in r['plan']))
  for q,route in zip(r['plan'],r['manifest']['routes']):
   if route=='rocketbox_walk':
    self.assertEqual(q['rocketbox_version'],'rocketbox-walk-v1')
    self.assertNotIn('rocketbox_prop',q)
    self.assertNotIn('rocketbox_source_start',q)
   else:self.assertEqual(q['rocketbox_version'],'rocketbox-stationary-v1')
 def test_walk_cup_constraints_cannot_recast_female_roles(self):
  walk='In a dry forest in daylight, an adult woman walks along the trail.'
  with self.assertRaises(ValueError):build_distinct_batch({'walk':walk,'cup':SCRIPTS['f-cup']})
  other='Subah sookhe jungle mein ek mahila raaste par chalti hai.'
  for text in (walk,other):
   p,_,m=build(text);self.assertEqual(set(m['routes']),{'rocketbox_walk'});self.assertEqual({q['rocketbox_asset'] for q in p},{F1})
  with self.assertRaises(ValueError):build_distinct_batch({'walk-a':walk,'walk-b':other})
 def test_walk_version_and_prop_tamper_held(self):
  raw='In a dry forest in daylight, an adult man walks along the trail.'
  p,_,_=build(raw)
  self.assertTrue(all(_eligible_route(q) for q in p))
  for edit in ({'rocketbox_version':'rocketbox-stationary-v1'}, {'rocketbox_prop':'held-cup-v1'}, {'rocketbox_source_start':0}, {'parked':True}):
   self.assertFalse(_eligible_route({**p[0],**edit}))
 def test_cli_five_actual_assets_and_hash_ledger(self):
  with tempfile.TemporaryDirectory() as temp:
   d=Path(temp);f=d/'scripts.json';f.write_text(json.dumps(SCRIPTS));out=d/'planned'
   env={**os.environ,'PYTHONPATH':str(HERE)+os.pathsep+str(HERE/'three')}
   cmd=[sys.executable,'-m','three.distinct_cast_batch','--input',str(f),'--output',str(out)]
   res=subprocess.run(cmd,env=env,cwd=HERE,text=True,capture_output=True)
   self.assertEqual(res.returncode,0,res.stderr)
   ledger=json.loads((out/'cast_ledger.json').read_text())
   digest=ledger.pop('ledger_sha256')
   self.assertEqual(sha256(json.dumps(ledger,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()).hexdigest(),digest)
   self.assertEqual({x['asset'] for x in ledger['stories'].values()},set(PINS['models']))
   self.assertEqual(len({x['asset_sha256'] for x in ledger['stories'].values()}),5)
   for sid,r in ledger['stories'].items():
    p=json.loads((out/sid/'plan.json').read_text())
    self.assertEqual(plan_id(p),r['plan_id'])
    self.assertEqual({q['rocketbox_asset'] for q in p},{r['asset']})
   again=subprocess.run(cmd,env=env,cwd=HERE,text=True,capture_output=True)
   self.assertNotEqual(again.returncode,0)
   self.assertIn('refusing overwrite',again.stderr)
 def test_cli_impossible_or_duplicate_json_exits_without_output(self):
  with tempfile.TemporaryDirectory() as temp:
   d=Path(temp);f=d/'scripts.json';out=d/'planned';env={**os.environ,'PYTHONPATH':str(HERE)+os.pathsep+str(HERE/'three')}
   cmd=[sys.executable,'-m','three.distinct_cast_batch','--input',str(f),'--output',str(out)]
   for raw in (json.dumps({'a':SCRIPTS['m-cup'],'b':'Subah sookhe jungle mein ek aadmi cup se peeta hai.'}),'{"a":"x","a":"y"}'):
    f.write_text(raw)
    res=subprocess.run(cmd,env=env,cwd=HERE,text=True,capture_output=True)
    self.assertNotEqual(res.returncode,0)
    self.assertFalse(out.exists())
 def test_non_batch_still_old_independent_assignment(self):
  # The explicit batch helper does not alter existing independent jobs or
  # promise uniqueness without sharing the completed allocation/ledger.
  a,_,_=build(SCRIPTS['m-cup'])
  b,_,_=build('Subah sookhe jungle mein ek aadmi cup se peeta hai.')
  self.assertEqual(a[0]['rocketbox_asset'],M1)
  self.assertEqual(b[0]['rocketbox_asset'],M1)
if __name__=='__main__':unittest.main()
