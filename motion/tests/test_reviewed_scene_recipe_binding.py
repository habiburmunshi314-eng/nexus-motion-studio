"""Known physically reviewed motion clock can be matched, not fabricated."""
import hashlib
import sys
import unittest
from pathlib import Path
HERE=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(HERE),str(HERE/'three')]
from three.reviewed_scene_recipe_binding import propose_reviewed_recipe
from three.chair_chain_candidate import SCRIPT,STAGES,FULL_FRAMES,ASSET

ENGLISH="""A chair stands on a dry forest path.
An adult man approaches and stops in daylight.
He turns to the right.
He turns to the right again.
He waves a hand.
He sits down on the same chair."""
HINGLISH="""Sookhe jungle ke raaste par ek kursi rakhi hai.
Din ki roshni mein ek aadmi paas aakar rukta hai.
Woh daayein mudta hai.
Phir woh daayein mudta hai.
Woh haath hilata hai.
Woh usi kursi par baithta hai."""

CARTON_ENGLISH = """In a dry forest in daylight, an adult man waves beside a table with a carton on it.
He takes two short steps.
He picks up the same carton with his left hand."""
CARTON_HINGLISH = """Din ki roshni mein sookhe jungle mein ek aadmi mez par rakhe carton ke paas haath hilata hai.
Woh do chhote kadam leta hai.
Woh usi carton ko baayein haath se uthata hai."""

class ReviewedRecipeBinding(unittest.TestCase):
    def test_original_and_alternative_captions_preserved(self):
        for raw in (SCRIPT,ENGLISH,HINGLISH):
            x=propose_reviewed_recipe(raw)
            self.assertEqual(x['status'],'reviewed_recipe_match_not_rendered')
            self.assertEqual(x['source']['asset'],ASSET)
            self.assertEqual(x['frames'],FULL_FRAMES)
            self.assertEqual([s['start'] for s in x['caption_map']],[s.first for s in STAGES])
            self.assertEqual([s['caption'] for s in x['caption_map']],raw.splitlines())
            self.assertEqual([s['caption'] for s in x['recipe']['stages']],raw.splitlines())
            self.assertEqual(x['script_sha256'],hashlib.sha256(raw.encode()).hexdigest())
            self.assertEqual(x['recipe']['objects'][0]['lifetime'],[0,FULL_FRAMES])
            self.assertFalse(x['live_route_authorized'])
            self.assertFalse(x['full_story_verified'])
            self.assertTrue(x['caption_timing_review_required'])
            self.assertEqual(x['source']['fixed_plan_id'],'1e5cdf2d21392e30a9ece23f2ef79f7d156d9013470b1ae2fed9bae2baba2c64')

    def test_nearby_but_incompatible_inputs_held(self):
        for raw in (ENGLISH.replace('dry','wet'), ENGLISH.replace('adult man','old woman'),
                    ENGLISH.replace('turns to the right.','turns to the left.'),
                    ENGLISH.replace('same chair','another chair'),
                    ENGLISH.replace('He waves a hand.','He waves a hand and picks up a bag.'),
                    ENGLISH.replace('daylight','night'),ENGLISH.replace('adult man','tall man'),
                    ENGLISH.replace('forest path','beach'),ENGLISH.replace('stands','vanishes'),
                    ENGLISH.replace('He waves a hand.','He never waves a hand.'),
                    ENGLISH+'\nHe runs off.', ENGLISH.replace('He turns to the right again.\n','')):
            x=propose_reviewed_recipe(raw)
            self.assertEqual(x['status'],'held_no_reviewed_recipe', raw)
            self.assertFalse(x['live_route_authorized'])
            self.assertNotIn('recipe',x)
            self.assertNotIn('caption_map',x)

    def test_do_not_recast_same_source_across_reserved_stories_or_retime(self):
        self.assertEqual(propose_reviewed_recipe(ENGLISH,reserved_assets=(ASSET,))['reason'],'verified_asset_already_reserved')
        self.assertEqual(propose_reviewed_recipe(ENGLISH,required_frames=393)['reason'],'requested_duration_differs_from_source_clock')
        self.assertEqual(propose_reviewed_recipe(ENGLISH,required_frames=392)['status'],'reviewed_recipe_match_not_rendered')
        for kw in ({'required_frames':True},{'required_frames':392.0},{'reserved_assets':ASSET}):
            with self.assertRaises(ValueError):propose_reviewed_recipe(ENGLISH,**kw)

    def test_preflight_local_opt_in_does_not_change_generic_plan_status(self):
        from three.script_preflight import preflight
        baseline=preflight(HINGLISH,semantic_context=True)
        bound=preflight(HINGLISH,semantic_context=True,reviewed_recipe=True)
        self.assertEqual(bound['reviewed_recipe']['status'],'reviewed_recipe_match_not_rendered')
        self.assertFalse(bound['reviewed_recipe']['live_route_authorized'])
        self.assertEqual({k:v for k,v in bound.items() if k!='reviewed_recipe'},baseline)

    def test_verified_table_carton_recipe_binding(self):
        for raw in (CARTON_ENGLISH,CARTON_HINGLISH):
            x=propose_reviewed_recipe(raw)
            self.assertEqual(x['status'],'reviewed_recipe_match_not_rendered')
            self.assertEqual(x['source']['route'],'rocketbox_wave_pickup_chain')
            self.assertEqual(x['frames'],182)
            self.assertEqual([s['start'] for s in x['caption_map']],[0,86,146])
            self.assertEqual([s['caption'] for s in x['recipe']['stages']],raw.splitlines())
            self.assertEqual(x['source']['fixed_plan_id'],'40560fce98a77efc3b22d716d90f7ec189c4b1f568043b92ab53d999e7e2192b')
            self.assertEqual(x['physical_objects'][1]['lifetime'],[0,182])
            self.assertEqual(x['physical_objects'][1]['acquire_frame'],161)
            self.assertEqual(x['physical_objects'][1]['support_id'],'table-01')
            self.assertEqual(x['physical_objects'][1]['grip_id'],'87e0b964a8ff1452:left-hand')
            self.assertFalse(x['live_route_authorized'])
        for raw in (CARTON_ENGLISH.replace('left','right'), CARTON_ENGLISH.replace('same carton','another carton'),
                    CARTON_ENGLISH.replace('dry','wet'),CARTON_ENGLISH.replace('two short steps','runs ten steps'),
                    CARTON_HINGLISH.replace('baayein','daayein'),CARTON_ENGLISH.replace('adult man','adult woman'),
                    CARTON_ENGLISH.replace('picks up','throws')):
            self.assertEqual(propose_reviewed_recipe(raw)['status'],'held_no_reviewed_recipe')

    def test_held_output_never_contains_untrusted_text(self):
        raw='A unique private script about an unsupported idea.'
        x=propose_reviewed_recipe(raw)
        self.assertNotIn(raw,str(x))
        self.assertNotIn('source',x)

if __name__=='__main__':unittest.main()
