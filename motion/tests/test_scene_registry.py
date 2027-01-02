"""Independent functional checks against real NEXUS planner + synthetic tiny fixtures."""
from pathlib import Path
import copy
from dataclasses import replace
import hashlib
import json
import sys
import unittest

HERE=Path(__file__).resolve().parents[1]/'three'
sys.path.insert(0,str(HERE))
sys.path.insert(0,str(HERE.parent))
from scene_registry import AssetPin, ProofPin, Registry, WorldEvidence, extract
from registry_examples import REGISTRY, WATERFALL, OCEAN
from plan_lab_job import build
from waterfall_contract import pose as fall_pose, ROCK_PINS, MODEL_PINS
from ocean_contract import pose as ocean_pose, SHA as BOAT_SHA
from math import sqrt

POSITIVE=[
 ('Subah pahaadi jungle mein jharna behta hai.', 'waterfall'),
 ('In daylight a mountain waterfall flows.', 'waterfall'),
 ('Subah shaant samundar mein fishing boat chalti hai.', 'ocean'),
 ('Fishing vessel travels across calm sea in daylight.', 'ocean'),
]
HELD=[
 ('Subah pahaadi ghati mein jharna nahi hai.', 'negation-unresolved'),
 ('The mountain waterfall flows at night.', 'required-context-or-audited-guard-failed'),
 ('A woman watches a mountain waterfall in daylight.', 'multiple-subjects'),
 ('A mountain waterfall and a calm fishing boat in daylight.', 'multiple-subjects'),
 ('The fishing boat sinks in a calm sea in daylight.', 'required-context-or-audited-guard-failed'),
 ('Fishing boat travels in storm on the sea in daylight.', 'required-context-or-audited-guard-failed'),
 ('Subah ladki jungle mein paidal chalti hai.', 'no-registered-capability'),
 ('The town market has a large cloth banner.', 'no-registered-capability'),
]
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()

class RegistryTests(unittest.TestCase):
 def test_twelve_independent_contexts(self):
  self.assertEqual(len(POSITIVE)+len(HELD),12)
  for text,route in POSITIVE:
   with self.subTest(text=text):
    intent=extract(text);decision=REGISTRY.select(intent)
    self.assertEqual((decision.status,decision.route),('selected',route))
    plan,tasks,meta=build(text)
    self.assertEqual(meta['routes'],[route])
    self.assertEqual(REGISTRY.resolve_plan(plan[0]).route,route)
    # No original caption/timing/identity changes from diagnostic selection.
    self.assertEqual(plan[0]['text'],text)
  for text,reason in HELD:
   with self.subTest(text=text):
    d=REGISTRY.select(extract(text))
    self.assertIsNone(d.route)
    self.assertIn(reason,d.reasons)
 def test_exact_synonyms_added_without_removing_original(self):
  # New phrases previously held by old regexes; preserve original captions
  # and require the same native contract. No fuzzy substitutions.
  from scene_registry import selector_text
  from planner import mountain_waterfall, coastal_fishing_boat
  variants=[
    ('At daybreak a mountain water cascade flows.','waterfall',mountain_waterfall),
    ('Savere pahaari ghati mein jharna behta hai.','waterfall',mountain_waterfall),
    ('At dawn a fishing craft glides across a tranquil sea.','ocean',coastal_fishing_boat),
    ('Savere shaant samundar mein fishing boat aage badhti hai.','ocean',coastal_fishing_boat),
  ]
  for text,route,old_guard in variants:
   with self.subTest(text=text):
    self.assertFalse(old_guard(text))
    alias=selector_text(text)
    self.assertEqual(alias[0],text)
    self.assertTrue(alias[-1].startswith(text))
    d=REGISTRY.select(extract(text))
    self.assertEqual((d.route,d.reasons),(route,('exact-synonym-audited-guard',)))
    # Assemble equivalent native plan from already verified route, preserve raw text.
    original=build(POSITIVE[0 if route=='waterfall' else 2][0])[0][0]
    spec=REGISTRY.specs[route];q={**original,'text':text,**spec.patch(0)}
    spec.validate_plan(q);self.assertEqual(q['text'],text)
  for text in [
    'At daybreak a mountain waterfall does not flow.',
    'A mountain water cascade flows at dawn and midnight.',
    'At dawn a person watches a mountain waterfall.',
    'A fishing craft sinks in a tranquil sea at daybreak.',
    'At daybreak a fishing craft glides across a tranquil sea in a storm.',
  ]:
   with self.subTest(bad=text):self.assertIsNone(REGISTRY.select(extract(text)).route)
 def test_history_actor_and_conservative_continuation(self):
  a=extract('Subah ladki jungle mein chalti hai.',story_id='story-a')
  b=extract('Phir woh paidal chalti hai.',previous=a,story_id='story-a')
  c=extract('Ladki raaste mein rukti hai.',previous=b,story_id='story-a')
  other=extract('Subah ladki jungle mein chalti hai.',story_id='story-b')
  self.assertTrue(b.inherited_subject and b.inherited_place)
  self.assertEqual(a.actor_ref,b.actor_ref);self.assertEqual(c.actor_ref,a.actor_ref)
  self.assertNotEqual(a.actor_ref,other.actor_ref)
  self.assertIsNone(extract('Another woman walks.',previous=a,story_id='story-a').actor_ref)
  base=extract('Subah shaant samundar mein fishing boat chalti hai.')
  continuation=extract('Phir woh chalti hai.',previous=base)
  self.assertIn('fishing_boat',continuation.subjects)
  note=REGISTRY.select(continuation);self.assertIsNone(note.route)
  self.assertIn('continuation-needs-verified-guard',note.reasons)
  reset=extract('Woh nahi chalti hai.',previous=base)
  self.assertFalse(reset.inherited_subject)
 def test_determinism_duplicate_and_dangerous_configuration(self):
  text=POSITIVE[0][0]
  for _ in range(20):self.assertEqual(extract(text),extract(text))
  with self.assertRaises(ValueError):Registry((WATERFALL,WATERFALL))
  with self.assertRaises(ValueError):replace(WATERFALL,page='https://outside.invalid/x.html')
  with self.assertRaises(ValueError):replace(WATERFALL,page='../x.html')
  with self.assertRaises(ValueError):replace(WATERFALL,prepare=('prepare_foo.py; rm -rf /',))
  with self.assertRaises(ValueError):replace(WATERFALL,pins=())
  with self.assertRaises(ValueError):replace(WATERFALL,previous_method='fetch')
  with self.assertRaises(ValueError):replace(WATERFALL,flag='text')
  with self.assertRaises(ValueError):AssetPin('bad','x'*64,'CC0-1.0','https://example.org/model')
  with self.assertRaises(ValueError):AssetPin('bad','a'*64,'unknown','https://example.org/model')
  with self.assertRaises(ValueError):ProofPin('b'*64,'c'*64,9)
 def test_real_plan_and_static_dispatch(self):
  plan,_,_=build(POSITIVE[0][0]);q=plan[0];original=copy.deepcopy(q)
  spec=REGISTRY.resolve_plan(q);self.assertEqual(spec,WATERFALL)
  task=spec.native_page(q)
  self.assertEqual(task,'waterfall_scene.html?seed='+str(q['layout']))
  self.assertEqual(spec.prepare,('prepare_waterfall.py','prepare_tevy_trees.py'))
  tasks=spec.chunks(q,17)
  self.assertEqual(tasks[0]['start'],17)
  self.assertEqual(tasks[-1]['end'],17+q['frames'])
  self.assertEqual(sum(t['end']-t['start'] for t in tasks),q['frames'])
  self.assertTrue(all(0<t['end']-t['start']<=24 for t in tasks))
  self.assertEqual(q,original)
  self.assertIn(spec.pin_digest,spec.world_key(q))
  self.assertEqual(spec.patch(q['waterfall_group'])['waterfall_route'],q['waterfall_route'])
  self.assertNotIn('text',spec.patch(q['waterfall_group']))
  self.assertIsNone(REGISTRY.resolve_plan({'scene':'walk'}))
  for edit in [{'frames':152},{'layout':True},{'layout':'../../x'}, {'actor_profile':{'id':'x'}},{'wet':True},{'waterfall_route':'unknown'},{'waterfall_group':-1},{'ocean_route':'fishing-boat-v1'},{'steam_rail':'mountain-steam-v1'}]:
   with self.subTest(edit=edit),self.assertRaises(ValueError):REGISTRY.resolve_plan({**q,**edit})
 def test_synthetic_waterfall_world_and_boundary(self):
  # Deliberately synthetic small fixture; no copied frames or private timeline.
  q=build(POSITIVE[0][0],smoke_frames=4)[0][0]
  h=18.1;T=sqrt(2*h/9.81)
  m={'actor':None,'world':'mountain-fall-v1-'+str(q['layout'])+'-'+str(q['waterfall_group']),
     'seed':q['layout'],'fallH':h,'fallTime':T,'footZ':-3.9+3.3*T,
     'treeMetrics':{'count':120,'triangles':700000,'maxRootError':.02,'lods':[30,90]},
     'rockPins':ROCK_PINS,'modelPins':MODEL_PINS,'fallGroundClearance':1.1,'fallGroundProbes':135,
     'rimGap':.4,'poolDepth':2.4,'rockEvidence':{'cliffTriangles':27360,'cliffVertices':13937,'cliffCorridor':.5},
     'frontProbes':110,'minFrontGap':.8}
  rows=[]
  for i in range(4):
   row={'frame':i,'minY':.03,'maxY':h,'maxError':1e-9,'maxGeometryError':1e-7,
     'minSplashY':.022,'maxSplashY':.8,'splashError':1e-8,'fallTime':T,'impact':.02,
     'impactSpeed':sqrt(2*9.81*h),'samples':[0,1+.2*i,1,0,2,1,0,3,1,0,4,1,0,.4,1,0,.6,1]}
   rows.append({**row,'pose':fall_pose(row,h)})
  row=rows[0]
  actual={'frame':0,'seed':q['layout'],'world':m['world'],'treeMetrics':m['treeMetrics'],
      'rockEvidence':m['rockEvidence'],'modelPins':m['modelPins'],'triangles':100000,'evidence':{k:v for k,v in row.items() if k!='pose'}}
  self.assertEqual(WATERFALL.native_row(q,0,actual,m),row)
  self.assertEqual(WATERFALL.prior_digest(actual['evidence'],m),row['pose'])
  w=WorldEvidence(WATERFALL,q);kw={'meta':m,'pin_digest':WATERFALL.pin_digest}
  pose=w.append(start=0,rows=rows[:2],previous_pose=None,**kw)
  for start,prev,pin in [(3,pose,WATERFALL.pin_digest),(2,'0'*64,WATERFALL.pin_digest),(2,pose,'0'*64)]:
   with self.assertRaises(ValueError):w.append(start=start,rows=rows[2:],previous_pose=prev,meta=m,pin_digest=pin)
   self.assertEqual(w.next_frame,2)
  bad=copy.deepcopy(rows[2:]);bad[1]['pose']='0'*64
  with self.assertRaises(ValueError):w.append(start=2,rows=bad,previous_pose=pose,**kw)
  self.assertEqual(w.next_frame,2)
  changed=copy.deepcopy(m);changed['rockPins'][0]='0'*64
  with self.assertRaises(ValueError):w.append(start=2,rows=rows[2:],previous_pose=pose,meta=changed,pin_digest=WATERFALL.pin_digest)
  with self.assertRaises(ValueError):w.finish(4)
  self.assertEqual(w.append(start=2,rows=rows[2:],previous_pose=pose,**kw),rows[-1]['pose'])
  w.finish(4)
 def test_synthetic_ocean_native_contract(self):
  # Original numeric fixture for code behavior; actual render verification is separate.
  q=build(POSITIVE[2][0],smoke_frames=2)[0][0]
  m={'actor':None,'world':'coastal-fishing-v1-'+str(q['layout'])+'-'+str(q['ocean_group']),
     'boatSha':BOAT_SHA,'wave_count':12,'significantHeight':1.3,'vertices':14000}
  rows=[]
  for i in range(2):
   support=[.12,.04,.05,.09];target=sum(support)/4;bodyY=target+.01
   v={'frame':i,'z':i/30*1.6,'bodyY':bodyY,'target':target,'heaveError':abs(bodyY-target),
      'normal':[0,1,0],'support':support}
   rows.append({'frame':i,'z':v['z'],'heave':bodyY,'heaveError':v['heaveError'],'normal':v['normal'],
      'support':support,'meshErrors':[.001,.002,.001,.001],'pose':ocean_pose(v)})
  # Route-owned collector converts raw browser output to normalized evidence.
  r=rows[-1]
  actual={'frame':1,'seed':q['layout'],'sha':BOAT_SHA,'world':m['world'],'meshErrors':r['meshErrors'],
      'heave':r['heave'],'vertices':m['vertices'],'physical':v}
  self.assertEqual(OCEAN.native_row(q,1,actual,m),r)
  self.assertEqual(OCEAN.prior_digest(v,m),r['pose'])
  w=WorldEvidence(OCEAN,q);kw={'meta':m,'pin_digest':OCEAN.pin_digest}
  first=w.append(start=0,rows=[rows[0]],previous_pose=None,**kw)
  tampered=copy.deepcopy(rows[1]);tampered['pose']='0'*64
  with self.assertRaises(ValueError):w.append(start=1,rows=[tampered],previous_pose=first,**kw)
  self.assertEqual(w.next_frame,1)
  w.append(start=1,rows=[rows[1]],previous_pose=first,**kw);w.finish(2)
 def test_proof_index_and_no_external_runtime(self):
  for name,spec in [('waterfall',WATERFALL),('ocean',OCEAN)]:
   self.assertEqual(sha(HERE/'registry_proofs'/(name+'_sample_proof_index.json')),spec.proof.sample_index_sha256)
   self.assertEqual(sha(HERE/'registry_proofs'/(name+'_native_proof_index.json')),spec.proof.native_index_sha256)
  # Verify registry itself isn't importing research packages or network clients.
  imports=(HERE/'scene_registry.py').read_text()
  for not_allowed in ('requests','urllib.request','spacy','pyro','openai','anthropic','eval(','exec('):
   self.assertNotIn(not_allowed,imports)

if __name__=='__main__':unittest.main(verbosity=2)
