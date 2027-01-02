"""Closed route equivalences, actual offline preflight, no render or downloads."""
from pathlib import Path
import json,sys,unittest
HERE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(HERE));sys.path.insert(0,str(HERE/'three'))
from planner import plan,calm_coastal_ferry,quiet_city_bus,windmill_requested,fort_requested
from plan_lab_job import build
from script_preflight import preflight
from scene_route import resolve_route,route_world_key
from locations import seed
from three.explicit_route_aliases import match_clause
from three.registry_metadata import METADATA,describe_existing
from registry_examples import REGISTRY

GUARDS={'civilian_ferry':calm_coastal_ferry,'city_bus':quiet_city_bus,'windmill':windmill_requested,'historical_fort':fort_requested}
CASES=(
 ('A car-carrying ferry glides across tranquil coastal waters at dawn.','civilian_ferry'),
 ('Savere shaant samundari tat par gaadi wali ferry chalti hai.','civilian_ferry'),
 ('A civilian ferry glides along quiet coastal waters at dawn.','civilian_ferry'),
 ('At dawn, a municipal bus drives along a quiet dry road.','city_bus'),
 ('Savere shehar ki sookhi sunsaan sadak par bus chalti hai.','city_bus'),
 ('A municipal bus rolls on a quiet dry street in daylight.','city_bus'),
 ('A traditional wind-powered mill turns in a mountain meadow at daybreak.','windmill'),
 ('Savere pahaadi maidan mein purani hawa ki chakki ghoomti hai.','windmill'),
 ('Imagined old stone fortress courtyard in daylight.','historical_fort'),
 ('Kalpanik patthar ke kile ka aangan din mein.','historical_fort'),
 ('A fictional stone fort courtyard at dawn.','historical_fort'),
)
CANONICAL=(
 'A car ferry sails through calm coastal waters in daylight.',
 'Subah sookhi shaant shehri sadak par city bus chalti hai.',
 'Subah pahaadi maidan mein purani hawa ki chakki ghoomti hai.',
 'A fictional stone fort courtyard in daylight.',
 'At daybreak a mountain water cascade flows.',
 'At dawn a fishing craft glides across a tranquil sea.',
 'A non-rotating black hole with a glowing gas disk.',
 'In a dry forest in daylight, an adult man walks along the trail.',
 'Subah sookhe jungle mein ek aadmi kursi par baithta hai.',
)
HELD=(
 'A civilian ferry glides along quiet coastal waters at dawn near Titanic.',
 'A car-carrying ferry glides across tranquil coastal waters at dawn during a real disaster.',
 'A car-carrying ferry sinks in tranquil coastal waters at dawn.',
 'Two car-carrying ferries glide across tranquil coastal waters at dawn.',
 'A car-carrying ferry glides across tranquil coastal waters at night.',
 'Savere shaant samundari tat par gaadi wali ferry nahi chalti hai.',
 'A municipal bus rolls on a quiet dry street at dawn with passengers.',
 'A municipal bus rolls on a quiet dry street at dawn in Kolkata.',
 'A municipal bus crashes on a quiet dry street at dawn.',
 'A municipal bus rolls on a wet crowded street in daylight.',
 'A municipal bus drives along a quiet dry road.',
 'Savere shehar ki sookhi sunsaan sadak par bus nahi chalti hai.',
 'A traditional wind-powered mill turns in a mountain meadow at dawn with villagers.',
 'A modern wind-powered mill turns in a mountain meadow at dawn.',
 'A traditional wind-powered mill turns in a mountain meadow at dawn in Kinderdijk.',
 'A traditional wind-powered mill stops in a mountain meadow at dawn.',
 'Savere pahaadi maidan mein purani hawa ki chakki nahi ghoomti hai.',
 'Imagined old stone Red Fort courtyard in daylight.',
 'A fictional stone fort courtyard at dawn with soldiers.',
 'A real stone fort courtyard at dawn.',
 'A fictional ruined stone fort courtyard at dawn.',
 'Kalpanik patthar ke kile ka aangan raat mein.',
 '[room] A car-carrying ferry glides across tranquil coastal waters at dawn.',
 '[forest] At dawn, a municipal bus drives along a quiet dry road.',
 '[sea] A traditional wind-powered mill turns in a mountain meadow at daybreak.',
 '[city] A fictional stone fort courtyard at dawn.',
)
def outcome(text,on):
 try:return ('ok',build(text,semantic_synonyms=on))
 except ValueError as e:return ('held',str(e))
def alias(s,forced=None):return match_clause(s,forced,GUARDS)
class ExplicitAliases(unittest.TestCase):
 def test_11_new_actual_routes_and_exact_guard(self):
  for text,route in CASES:
   with self.subTest(text=text):
    a=alias(text);self.assertEqual(a.route,route)
    self.assertFalse(GUARDS[route](text));self.assertTrue(GUARDS[route](a.canonical))
    p,t,m=build(text,semantic_synonyms=True)
    self.assertEqual(set(m['routes']),{route})
    self.assertEqual(' '.join(q['text'] for q in p),text)
    self.assertTrue(all(q['actor_profile'] is None and q['crowd_count']==0 for q in p))
    self.assertTrue(all(resolve_route(q,'mixed')==route for q in p))
    self.assertTrue(all(q['layout']==seed(text,q['location']) for q in p))
    self.assertEqual(len({route_world_key(q) for q in p}),1)
    self.assertTrue(all(describe_existing(q,resolve_route=resolve_route)==(METADATA[route],) for q in p))
    self.assertLessEqual(m['frames'],151)
    self.assertNotEqual(outcome(text,False),outcome(text,True))
 def test_actual_preflight_route_map(self):
  for text,route in CASES:
   a=preflight(text);b=preflight(text,semantic_synonyms=True)
   self.assertEqual(b['status'],'plan_valid_not_rendered')
   self.assertEqual(set(b['routes']),{route})
   self.assertTrue(b['quality_unknown'])
   self.assertNotEqual(a,b)
 def test_26_named_event_negative_contexts_unchanged(self):
  for text in HELD:
   with self.subTest(text=text):
    self.assertIsNone(alias(text));self.assertEqual(outcome(text,False),outcome(text,True))
 def test_canonical_and_prior_alias_paths_unchanged(self):
  for text in CANONICAL:
   with self.subTest(text=text):
    if text in CANONICAL[4:6]:continue # prior opt-in aliases still work
    self.assertEqual(build(text),build(text,semantic_synonyms=True))
  for text in CANONICAL[4:6]:
   p,t,m=build(text,semantic_synonyms=True)
   self.assertIn(m['routes'][0],('waterfall','ocean'))
 def test_default_no_change_to_nonlab_planner(self):
  for text,route in CASES:
   self.assertEqual(plan(text,stationary=False),plan(text,stationary=False,semantic_synonyms=True))
 def test_fort_alias_native_guard_revalidates_raw_text(self):
  p,_,_=build(CASES[-2][0],semantic_synonyms=True);q=p[0]
  self.assertEqual(q['fort_alias'],'explicit-route-alias-v1')
  for edit in ({'fort_alias':'invented'}, {'fort_alias':None}, {'text':'Actual Red Fort courtyard in daylight.'},
               {'text':'A fictional stone fort courtyard in daylight.'}, {'actor_profile':{'id':'x'}}, {'city_bus':'non-step-city-bus-v1'}, {'windmill_group':0}):
   with self.subTest(edit=edit),self.assertRaises(ValueError):resolve_route({**q,**edit},'mixed')
  orphan={k:v for k,v in q.items() if k not in ('fort_version','fort_fictional')}
  with self.assertRaises(ValueError):resolve_route(orphan,'mixed')
 def test_preserve_four_world_mixed_story(self):
  raw='\n'.join(CASES[i][0] for i in (0,3,6,9))
  p,t,m=build(raw,semantic_synonyms=True)
  self.assertEqual(set(m['routes']),set(GUARDS))
  self.assertEqual(' '.join(q['text'] for q in p),' '.join(raw.split()))
  self.assertEqual({q['location'] for q in p},{'sea','city','mountain','card'})
  self.assertTrue(all(q['layout']==seed(raw,q['location']) for q in p))
  self.assertTrue(all(a['end']==b['start'] for a,b in zip(t,t[1:])))
  self.assertEqual(t[-1]['end'],m['frames'])
 def test_fort_alias_after_mountain_resets_world(self):
  raw=CASES[6][0]+'\n'+CASES[9][0]
  p,t,m=build(raw,semantic_synonyms=True)
  self.assertEqual(m['routes'][-1],'historical_fort')
  self.assertEqual(p[-1]['location'],'card')
  self.assertEqual(p[-1]['layout'],seed(raw,'card'))
 def test_same_alias_with_valid_forced_context(self):
  for text,route in CASES:
   forced={'civilian_ferry':'sea','city_bus':'city','windmill':'mountain','historical_fort':'card'}[route]
   p,t,m=build('['+forced+'] '+text,semantic_synonyms=True)
   self.assertEqual(set(m['routes']),{route})
   self.assertEqual(' '.join(q['text'] for q in p),text)
 def test_inherited_wet_context_never_adds_alias(self):
  raw='Rain on a forest.\n'+CASES[0][0]
  self.assertEqual(plan(raw,stationary=True),plan(raw,stationary=True,semantic_synonyms=True))
 def test_new_route_flags_cannot_coexist_with_existing_waterfall_registry(self):
  p,_,_=build('Subah pahaadi jungle mein jharna behta hai.')
  for fields in ({'civilian_ferry':'car-ferry-v1'},{'ferry_group':0},{'windmill_group':0},{'fort_alias':'explicit-route-alias-v1'}):
   with self.assertRaises(ValueError):REGISTRY.resolve_plan({**p[0],**fields})
if __name__=='__main__':unittest.main()
