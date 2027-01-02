"""Real planner/shard-plan smoke for the optional conservative aliases."""
from pathlib import Path
import sys, unittest
HERE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(HERE/'three'))
sys.path.insert(0,str(HERE))
from planner import plan,mountain_waterfall,coastal_fishing_boat
from plan_lab_job import build
from scene_route import resolve_route
from registry_examples import REGISTRY
from three.semantic_aliases import select_exact_alias

NEW=(
 ('At daybreak a mountain water cascade flows.','waterfall'),
 ('Savere pahaari ghati mein jharna behta hai.','waterfall'),
 ('At dawn a mountain waterfall flows.','waterfall'),
 ('A water cascade flows down a rocky mountain valley at sunrise.','waterfall'),
 ('At dawn a fishing craft glides across a tranquil sea.','ocean'),
 ('Savere shaant samundar mein fishing boat aage badhti hai.','ocean'),
 ('A fishing vessel glides across calm sea at daybreak.','ocean'),
 ('A fishing craft travels across a calm ocean at daybreak.','ocean'),
 ('At dawn, a fishing craft moves across a tranquil sea.','ocean'),
 ('At daybreak, a mountain water cascade flows.','waterfall'),
)
UNRELATED=(
 'In a dry forest in daylight, an adult man waves.',
 'A misty forested mountain panorama in daylight.',
 'A forested conifer mountain panorama in daylight.',
 'Imagined empty medieval market awnings sway in daylight.',
 'Subah pahaadi ghati mein bhaap ki train chalti hai.',
 'Subah pahaadi samundari tat par regional turboprop udta hai.',
 'Subah pahaadi jungle mein jharna behta hai.',
 'Subah shaant samundar mein fishing boat chalti hai.',
 'A non-rotating black hole with a glowing gas disk.',
 'Subah sookhi shaant shehri sadak par city bus chalti hai.',
 'In a dry forest in daylight, an adult woman knocks on a closed wooden cabin door.',
 'In a dry forest in daylight, an adult man walks along the trail.',
)
HELD=(
 'At daybreak a mountain water cascade does not flow.',
 'Savere pahaari ghati mein jharna nahi hai.',
 'A mountain water cascade flows at dawn and midnight.',
 'At dawn a woman watches a mountain water cascade.',
 'At dawn the Niagara mountain water cascade flows.',
 'A tropical mountain water cascade flows at dawn.',
 'At dawn a foggy mountain water cascade flows.',
 'At dawn a mountain water cascade flows on Mars.',
 'At dawn a mountain water cascade and a boat.',
 'At dawn a mountain water cascade and water cascade flows.',
 'At daybreak a city water cascade flows.',
 'At dawn a fishing craft glides across a tranquil sea in a storm.',
 'At dawn a fisherman watches a fishing craft glide on a calm sea.',
 'A fishing craft sinks in a tranquil sea at daybreak.',
 'A fishing craft glides in a tranquil lake at dawn.',
 'Two fishing craft glide across a tranquil sea at dawn.',
 'At dawn a fishing craft glides through a tranquil sea by Antarctica.',
 'At dawn a still fishing craft glides across a tranquil sea.',
 'At dawn a fishing craft glides across a dry sea in tranquil waters.',
 '[room] At daybreak a mountain water cascade flows.',
 '[forest] At dawn a fishing craft glides across a tranquil sea.',
)
def selector(s,forced=None):
 return select_exact_alias(s,forced,waterfall_guard=mountain_waterfall,ocean_guard=coastal_fishing_boat)
def outcome(s,on):
 try:return ('ok',build(s,semantic_synonyms=on))
 except ValueError as e:return ('held',str(e))

class SemanticSynonymTests(unittest.TestCase):
 def test_ten_exact_new_clauses_with_real_route_guards(self):
  for s,route in NEW:
   with self.subTest(script=s):
    self.assertEqual(selector(s),route)
    self.assertFalse((mountain_waterfall if route=='waterfall' else coastal_fishing_boat)(s))
    p,t,m=build(s,semantic_synonyms=True)
    self.assertEqual(set(m['routes']),{route})
    self.assertTrue(all(REGISTRY.resolve_plan(q).route==route for q in p))
    self.assertTrue(all(resolve_route(q,'mixed')==route for q in p))
    self.assertEqual(' '.join(q['text'] for q in p),s)
    self.assertTrue(all(q['actor_profile'] is None and q['crowd_count']==0 for q in p))
    self.assertNotEqual(outcome(s,False),outcome(s,True))
 def test_default_off(self):
  for s,_ in NEW:
   with self.subTest(script=s):
    self.assertEqual(plan(s,stationary=False),plan(s,stationary=False,semantic_synonyms=True))
    # Explicit false equals the legacy default.
    try:r=build(s)
    except ValueError as e:self.assertEqual(outcome(s,False),('held',str(e)))
    else:self.assertEqual(outcome(s,False),('ok',r))
 def test_canonical_existing_routes_byte_equal(self):
  for s in UNRELATED:
   with self.subTest(script=s):
    self.assertEqual(build(s),build(s,semantic_synonyms=True))
 def test_held_contexts_exactly_unchanged(self):
  for s in HELD:
   with self.subTest(script=s):
    self.assertIsNone(selector(s))
    self.assertEqual(outcome(s,True),outcome(s,False))
 def test_mixed_story_full_plan_smoke(self):
  raw='\n'.join((NEW[0][0],NEW[4][0],'Subah pahaadi ghati mein bhaap ki train chalti hai.',NEW[1][0]))
  p,t,m=build(raw,semantic_synonyms=True)
  self.assertEqual(set(m['routes']),{'waterfall','ocean','steam_rail'})
  self.assertEqual(' '.join(q['text'] for q in p),' '.join(raw.split()))
  self.assertEqual(t[0]['start'],0)
  self.assertTrue(all(a['end']==b['start'] for a,b in zip(t,t[1:])))
  self.assertEqual(t[-1]['end'],m['frames'])
  self.assertEqual(m['frames'],sum(q['frames'] for q in p))
 def test_caption_and_timing_no_rewrite(self):
  s=NEW[3][0]
  p,t,m=build(s,semantic_synonyms=True)
  self.assertGreater(len(p),1) # long enough to split captions
  self.assertEqual(tuple(q['start'] for q in p),(0,p[0]['frames']))
  self.assertEqual(' '.join(q['text'] for q in p),s)
  self.assertNotIn('morning', ' '.join(q['text'] for q in p))
  self.assertNotIn('waterfall', ' '.join(q['text'] for q in p))
  self.assertEqual(len({q['waterfall_group'] for q in p}),1)
 def test_repeated_call_determinism(self):
  for s,_ in NEW:self.assertEqual(build(s,semantic_synonyms=True),build(s,semantic_synonyms=True))
 def test_bad_option_and_explicit_forced_context(self):
  for v in ('true',1,None):
   with self.assertRaises(ValueError):build(NEW[0][0],semantic_synonyms=v)
  for tag in ('forest','mountain'):
   p,_,m=build(f'[{tag}] '+NEW[0][0],semantic_synonyms=True)
   self.assertEqual(m['routes'],['waterfall']);self.assertEqual(p[0]['text'],NEW[0][0])
  for tag in ('sea','ship'):
   p,_,m=build(f'[{tag}] '+NEW[4][0],semantic_synonyms=True)
   self.assertEqual(m['routes'],['ocean'])
 def test_inherited_wet_state_no_new_alias_route(self):
  raw='Rain on a forest.\n'+NEW[0][0]
  # Whole build may already hold wet terrain, but the lower planner must
  # not insert the newly proposed dry waterfall in that context.
  a=plan(raw,stationary=True)
  b=plan(raw,stationary=True,semantic_synonyms=True)
  self.assertEqual(a,b)

 def test_explicit_daylight_not_inherited(self):
  raw='A mountain forest in daylight.\nA fishing craft glides across a tranquil sea.'
  self.assertIsNone(selector('A fishing craft glides across a tranquil sea.'))
  self.assertEqual(plan(raw,stationary=True),plan(raw,stationary=True,semantic_synonyms=True))
 def test_ordinary_punctuation_preserves_context(self):
  for text,route in NEW[-2:]:
   p,t,m=build(text,semantic_synonyms=True)
   self.assertEqual(p[0]['text'],text)
   self.assertEqual(m['routes'],[route])
 def test_unrelated_continuation_never_invents_subject(self):
  for s in ('Then it glides across a tranquil sea at dawn.','At dawn it flows down the mountain.',
            'At dawn a mountain water cascade flows. Another one flows nearby.'):
   self.assertIsNone(selector(s))
 def test_registered_primary_rejects_new_capability_flags(self):
  p,_,_=build(UNRELATED[6]);q=p[0]
  for flags in ({'civilian_aircraft':'regional-turboprop-v1'},
                {'market_cloth_roles':['awning']},
                {'market_cloth_group':0},
                {'rocketbox_version':'rocketbox-stationary-v1'},
                {'rocketbox_group':0},
                {'scenic_mist':'valley-density-v1'},
                {'far_fir':'yomotsu-lod2-v1'},
                {'schwarzschild_route':'schwarzschild-disk-v1'},{'city_bus':'non-step-city-bus-v1'}):
   with self.subTest(flags=flags),self.assertRaises(ValueError):
    REGISTRY.resolve_plan({**q,**flags})
if __name__=='__main__':unittest.main()
