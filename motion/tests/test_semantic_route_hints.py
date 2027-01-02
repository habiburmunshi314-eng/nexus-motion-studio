import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
HERE=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(HERE),str(HERE/'three')]
from script_preflight import preflight
from three.semantic_route_hints import hint_manifest,MAX_CLAUSES

ALIASES=[
 ('A car-carrying ferry glides across tranquil coastal waters at dawn.','civilian_ferry',True),
 ('At dawn, a municipal bus drives along a quiet dry road.','city_bus',True),
 ('Savere pahaadi maidan mein purani hawa ki chakki ghoomti hai.','windmill',True),
 ('Imagined old stone fortress courtyard in daylight.','historical_fort',True),
 ('At daybreak a mountain water cascade flows.','waterfall',False),
 ('At dawn a fishing craft glides across a tranquil sea.','ocean',False),
]
EXACT=[
 ('A fictional old stone fort courtyard in daylight.','historical_fort'),
 ('Subah pahaadi samundari tat par regional turboprop udta hai.','civilian_aircraft'),
 ('In a dry forest in daylight, an adult man walks along the trail.','rocketbox_walk'),
 ('A non-rotating black hole with a glowing gas disk.','schwarzschild'),
]
KNOWN=[
 ('A woman crosses a small wooden bridge over a forest stream.','bridge_crossing'),
 ('An empty wooden carriage rolls along an old paved road.','horse_or_carriage'),
 ('A man picks up a small box in a forest clearing in daylight.','object_pickup'),
 ('A volcano erupts in a mountainous landscape in daylight.','volcano_eruption'),
 ('Fish swim through a clear river in a forest.','fish_swimming'),
]
NEGATIVE=[
 'A civilian ferry glides along quiet coastal waters at dawn near Titanic.',
 'Savere shaant samundari tat par gaadi wali ferry nahi chalti hai.',
 'A municipal bus rolls on a wet crowded street in daylight.',
 'A traditional wind-powered mill turns in a mountain meadow at dawn in Kinderdijk.',
 'A real stone fort courtyard at dawn.',
 'Ocean waves wash onto an empty sandy shore at sunrise.',
 'A woman walks beside a tropical rainforest river in the rain.',
 'A forested mountain panorama in daylight.',
]

class RouteHints(unittest.TestCase):
    def first(self,text):return hint_manifest(text)['clauses'][0]
    def test_six_existing_aliases(self):
        for text,route,rewrite in ALIASES:
            with self.subTest(text=text):
                r=self.first(text)
                self.assertEqual(r['status'],'candidate_exact_existing_alias')
                self.assertEqual(r['route'],route)
                self.assertTrue(r['isolated_opt_in_caption_preserved'])
                self.assertEqual('visual_prompt_example' in r,rewrite)
                self.assertFalse(hint_manifest(text)['automatic_changes'])
    def test_supported_guard_evidence(self):
        for text,route in EXACT:
            with self.subTest(text=text):
                r=self.first(text)
                self.assertEqual(r['status'],'existing_route_guard_admitted')
                self.assertEqual(r['route'],route)
                self.assertNotIn('visual_prompt_example',r)
    def test_five_known_false_green(self):
        for text,req in KNOWN:
            r=self.first(text)
            self.assertEqual(r['status'],'held_known_subject_action')
            self.assertIn(req,r['requirements'])
            self.assertNotIn('route',r)
    def test_negative_context_never_suggests_rewrite(self):
        for text in NEGATIVE:
            with self.subTest(text=text):
                r=self.first(text)
                self.assertNotEqual(r['status'],'candidate_exact_existing_alias')
                self.assertNotIn('visual_prompt_example',r)
    def test_generic_is_not_exact(self):
        self.assertEqual(self.first(NEGATIVE[-1])['status'],'ambiguous_generic_or_mixed_plan')
    def test_default_report_and_optin_status_unchanged(self):
        for t,_,_ in ALIASES:
            default=preflight(t,strict_subject_coverage=True)
            advisory=preflight(t,strict_subject_coverage=True,semantic_route_hints=True)
            h=advisory.pop('route_hints')
            self.assertEqual(advisory,default)
            self.assertEqual(h['whole_story_opt_in']['status'],'plan_valid_not_rendered')
            self.assertTrue(h['whole_story_opt_in']['original_script_used'])
    def test_combined_story_does_not_clear_known_gap(self):
        raw=ALIASES[0][0]+'\n'+KNOWN[3][0]
        h=hint_manifest(raw)
        self.assertEqual(h['clauses'][0]['status'],'candidate_exact_existing_alias')
        self.assertEqual(h['clauses'][1]['status'],'held_known_subject_action')
        self.assertTrue(h['whole_story_opt_in']['known_subject_actions_held'])
        self.assertTrue(h['whole_story_opt_in']['review_required'])
    def test_manifest_bounded_no_private_text(self):
        text='A uniquely named ZZZ story in daylight.'
        h=hint_manifest(text+'\n'+('\n'.join([NEGATIVE[-1]]*(MAX_CLAUSES+2))))
        self.assertNotIn('ZZZ',json.dumps(h))
        self.assertEqual(len(h['clauses']),MAX_CLAUSES)
        self.assertEqual(h['omitted_clauses'],3)
    def test_fail_closed_on_missing_alias_probe(self):
        with patch('three.semantic_route_hints._try_plan',return_value=None):
            r=self.first(ALIASES[0][0])
        self.assertEqual(r['status'],'held_no_exact_route_hint')
    def test_invalid_inputs(self):
        for text in (None,'','x'*30001):
            self.assertEqual(hint_manifest(text)['status'],'held_invalid_input')
        with self.assertRaises(ValueError):
            preflight('test',semantic_route_hints='yes')
if __name__=='__main__':unittest.main()
