"""Reusable typed clock compiler: source planning only, no synthetic receipts."""
from dataclasses import replace
from pathlib import Path
import sys
import unittest
HERE=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(HERE),str(HERE/'three')]
from three.scene_recipe_clock import *
from three.chair_chain_recipe_clock import fixed_recipe_inputs,build_fixed_recipe_clock


class TypedRecipeClock(unittest.TestCase):
    def setUp(self):self.x=fixed_recipe_inputs()

    def test_real_fixed_candidate_clock_parity(self):
        x=build_fixed_recipe_clock()
        r=x['recipe']
        self.assertEqual(x['candidate_plan_id'],'1e5cdf2d21392e30a9ece23f2ef79f7d156d9013470b1ae2fed9bae2baba2c64')
        self.assertEqual([s['start'] for s in r['stages']],[0,30,90,155,220,305])
        self.assertEqual([s['frames'] for s in r['stages']],[30,60,65,65,85,87])
        self.assertEqual([s['source_first_frame'] for s in r['stages']],[0,1,1,1,1,1])
        self.assertEqual([s['source_last_frame'] for s in r['stages']],[29,60,65,65,85,87])
        self.assertFalse(x['full_story_verified']);self.assertFalse(r['full_story_verified'])
        self.assertFalse(x['live_route_authorized']);self.assertFalse(r['live_route_authorized'])

    def test_deterministic_original_caption_and_native_seam_obligations(self):
        a=compile_scene_recipe(**self.x);b=compile_scene_recipe(**self.x)
        self.assertEqual(a,b)
        self.assertEqual([s['caption'] for s in a['stages']],[s.caption for s in self.x['beats']])
        self.assertEqual(a['objects'][0]['lifetime'],[0,392])
        for i,s in enumerate(a['stages']):
            self.assertEqual(s['object_ids'],['chair-01'])
            self.assertEqual(s['introduced_ids'],['chair-01'] if i==0 else [])
            if i:
                self.assertEqual(s['native_seam']['previous_original_last_frame'],s['start']-1)
                self.assertTrue(s['native_seam']['next_source_frame_zero_required'])
                self.assertFalse(s['native_seam']['actual_boundary_verified'])
            else:self.assertNotIn('native_seam',s)
        self.assertEqual(a['stages'][-1]['interacting_object_ids'],['chair-01'])

    def bad(self,**changes):
        self.assertRaises(ValueError,compile_scene_recipe,**{**self.x,**changes})

    def test_unsupported_source_clip_or_wrong_actor_hash(self):
        b=list(self.x['beats']);b[0]=replace(b[0],clip_id='unknown');self.bad(beats=b)
        for k in ('asset_id','model_sha256','animation_sha256','source_adapter_id','source_adapter_sha256'):
            self.bad(actor=replace(self.x['actor'],**{k:'f'*64}))

    def test_world_pin_seed_and_adapter_drift_does_not_reroute(self):
        for k,v in (('layout_seed',7),('source_adapter_id','wrong'),('source_adapter_sha256','f'*64),('source_environment_manifest_sha256','f'*64)):
            self.bad(world=replace(self.x['world'],**{k:v}))

    def test_no_raw_text_as_beats_or_ambiguous_ids(self):
        self.bad(beats=['a man walks'])
        b=list(self.x['beats']);b[1]=replace(b[1],beat_id=b[0].beat_id);self.bad(beats=b)
        b=list(self.x['beats']);b[1]=replace(b[1],caption=' ');self.bad(beats=b)

    def test_nominal_clip_duration_cannot_retime_or_pad(self):
        for v in (391,393,True,392.0):self.bad(target_frames=v)
        for fps in (0,24,60,True):self.bad(fps=fps,target_frames=None)
        clip=self.x['catalog']['wave'];cat={**self.x['catalog'],'wave':replace(clip,duration_seconds=2.81)}
        self.bad(catalog=cat)

    def test_missing_or_wrong_state_transition_is_not_automatically_filled(self):
        clip=self.x['catalog']['walk_stop']
        self.bad(catalog={**self.x['catalog'],'walk_stop':replace(clip,entry_state='seated')})
        b=list(self.x['beats']);b.pop(1);self.bad(beats=b,target_frames=None)
        b=list(self.x['beats']);b[0],b[1]=b[1],b[0];self.bad(beats=b)

    def test_missing_prop_early_use_duplicate_or_unmatched_role(self):
        self.bad(props=[])
        p=self.x['props'][0];self.bad(props=[p,p]);self.bad(props=[replace(p,kind='table')]);self.bad(props=[replace(p,introduced_in_beat='absent')])
        b=list(self.x['beats']);b[-1]=replace(b[-1],interacting_object_ids=());self.bad(beats=b)
        b=list(self.x['beats']);b[-1]=replace(b[-1],interacting_object_ids=('chair-01','chair-01'));self.bad(beats=b)
        b=list(self.x['beats']);b[0]=replace(b[0],interacting_object_ids=('chair-01',));self.bad(beats=b,props=[replace(p,introduced_in_beat='stop')])
        self.bad(props=[replace(p,anchor_m=(0,0,float('nan')))])

    def test_typed_later_introduction_requires_own_visible_beat(self):
        # Planning-only synthetic alternate lifetime, not authorized native route.
        p=self.x['props'][0];r=compile_scene_recipe(**{**self.x,'props':[replace(p,introduced_in_beat='wave')]})
        self.assertEqual(r['objects'][0]['lifetime'],[220,392]);self.assertFalse(r['full_story_verified'])
        self.assertEqual([s['object_ids'] for s in r['stages']],[[],[],[],[],['chair-01'],['chair-01']])
        self.assertIn('actual_introduction_visibility',r['stages'][4]['native_requirements'])

    def test_multiple_explicit_ids_persist_and_interaction_resolves_exactly(self):
        # Schema-only, hypothetical second prop. No new source action/route admitted.
        p=self.x['props'][0];extra=replace(p,object_id='chair-02',anchor_m=(2.,0.,1.),introduced_in_beat='stop')
        r=compile_scene_recipe(**{**self.x,'props':[p,extra]})
        self.assertEqual(r['objects'][1]['lifetime'],[30,392]);self.assertEqual(r['stages'][-1]['interacting_object_ids'],['chair-01'])
        self.assertEqual(r['stages'][-1]['object_ids'],['chair-01','chair-02']);self.assertFalse(r['live_route_authorized'])


if __name__=='__main__':unittest.main()
