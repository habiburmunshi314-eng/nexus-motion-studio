"""Advisory semantic context bridge only; never route/rewrite user prose."""
import sys
import unittest
from pathlib import Path
HERE=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(HERE),str(HERE/'three')]
from three.semantic_route_hints import hint_manifest
from script_preflight import preflight

PICKUP='In a dry forest in daylight, an adult man picks up a slim carton from a table.'
UNKNOWN='A woman picks up a small box in a forest clearing.'
BOAT='A car-carrying ferry glides across tranquil coastal waters at dawn.'
AIRCRAFT='Subah pahaadi samundari tat par regional turboprop udta hai.'

class StoryContextHints(unittest.TestCase):
    def test_same_clause_registered_carton_clearance(self):
        r=hint_manifest(PICKUP)['clauses'][0]
        self.assertEqual(r['status'],'existing_route_guard_admitted')
        self.assertEqual(r['route'],'rocketbox_pickup')
        strict=preflight(PICKUP,strict_subject_coverage=True)
        self.assertEqual(strict['status'],'plan_valid_not_rendered')
        self.assertEqual(strict['subject_coverage']['known_requirements_held'],0)
    def test_distinct_unsupported_pickup_stays_held(self):
        rows=hint_manifest(PICKUP+'\n'+UNKNOWN)['clauses']
        self.assertEqual(rows[0]['route'],'rocketbox_pickup')
        self.assertEqual(rows[1]['status'],'held_known_subject_action')
        self.assertIn('object_pickup',rows[1]['requirements'])
    def test_prior_wet_object_and_pronoun_risks(self):
        raw='A fisher lifts a wet fishing net onto the deck.\nShe returns.\n'+AIRCRAFT
        a,b,c=hint_manifest(raw)['clauses']
        self.assertIn('wet_object_may_be_mistaken_for_global_weather',a['context_review_flags'])
        self.assertIn('pronoun_referent_requires_story_context',b['context_review_flags'])
        self.assertIn('continuation_requires_prior_world_or_actor_review',b['context_review_flags'])
        self.assertIn('earlier_wet_cue_may_affect_full_story',c['context_review_flags'])
        self.assertEqual(c['prior_wet_cue_clause'],{'line':1,'clause':1})
    def test_dry_cue_resets_advisory_scope(self):
        raw='Rain falls on a woodland path.\nA dry woodland path in daylight.\n'+AIRCRAFT
        _,b,c=hint_manifest(raw)['clauses']
        self.assertNotIn('earlier_wet_cue_may_affect_full_story',b.get('context_review_flags',[]))
        self.assertNotIn('earlier_wet_cue_may_affect_full_story',c.get('context_review_flags',[]))
    def test_default_unchanged_and_existing_alias(self):
        default=preflight(BOAT,strict_subject_coverage=True)
        report=preflight(BOAT,strict_subject_coverage=True,semantic_route_hints=True)
        h=report.pop('route_hints')
        self.assertEqual(default,report)
        self.assertEqual(h['clauses'][0]['status'],'candidate_exact_existing_alias')
        self.assertTrue(h['clauses'][0]['isolated_opt_in_caption_preserved'])
        self.assertFalse(h['automatic_changes'])
if __name__=='__main__':unittest.main()
