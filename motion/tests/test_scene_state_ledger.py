"""Scene graph plan contract; no new native scene/pose proof."""
import copy
from pathlib import Path
import sys
import unittest
HERE=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(HERE),str(HERE/'three')]
from three.scene_state_ledger import (
    continuity_requirements,continuity_gate,validate_ledger,draft_chair_ledger,
    prior_native_diagnostic,digest
)

def group(n,clip,prior=None):
    q={'rocketbox_group':n,'rocketbox_clip':clip,'layout':42,'actor_profile':{'id':'fixed'},
       'rocketbox_asset':'Male_Adult_01','text':'synthetic','start':n,'frames':10}
    if prior is not None:q['context_binding']={'previous_group':prior}
    return q

class SceneStateLedger(unittest.TestCase):
    def test_contextual_walk_wave_sit_releases_no_false_story(self):
        p=[group(0,'walk'),group(10,'wave',0),group(20,'sit_idle',10)]
        r=continuity_requirements(p)
        self.assertEqual([x['kind'] for x in r],['native_action_boundary','native_action_boundary','persistent_interaction_object'])
        self.assertEqual(r[-1]['object_id'],'chair-01')
        self.assertIn('actual_actor_object_contact',r[-1]['required_evidence'])
        for graph in (None,draft_chair_ledger()):
            result=continuity_gate(p,graph)
            self.assertEqual(result['status'],'visual_continuity_held')
            self.assertFalse(result['full_story_verified'])
    def test_generic_obligations_for_future_props_and_repeated_references(self):
        p=[group(0,'walk'),group(10,'pickup_carton',0),group(20,'drink',10),group(30,'phone_talk',20),group(40,'knock_door',30),group(50,'drink',40)]
        result=continuity_gate(p,draft_chair_ledger())
        self.assertEqual(result['status'],'visual_continuity_held')
        self.assertEqual({x['kind'] for x in result['missing_object_kinds']},{'table','carton','cup','phone','door'})
        self.assertIn('object_reference_requires_explicit_resolution',{x['kind'] for x in result['requirements']})
    def test_valid_draft_visible_intro_immutable_lifetime_and_turn(self):
        g=draft_chair_ledger();r=validate_ledger(g)
        self.assertFalse(r['full_story_verified'])
        self.assertEqual(r['status'],'planned_scene_graph_schema_valid_not_native_proof')
        self.assertEqual(r['ledger_sha256'],digest(g))
        o=g['objects'][0];beats=g['beats']
        self.assertEqual(o['anchor_m'],[1.50,0,2.50])
        self.assertEqual(o['lifetime'],[0,505])
        self.assertEqual(beats[0]['introduces'],['chair-01'])
        self.assertTrue(all('chair-01' in b['objects'] for b in beats))
        self.assertEqual([b['action'] for b in beats],['establish','walk','stop','wave','approach','turn','sit'])
        self.assertGreater(beats[-1]['root_end']['root_m'][0],beats[-1]['root_start']['root_m'][0])
        self.assertEqual(beats[-1]['root_start']['state'],'standing')
        self.assertEqual(beats[-1]['root_end']['state'],'seated')
    def test_real_renderer_profile_id_may_start_with_digit(self):
        g=draft_chair_ledger();g['actor']['id']='7c2ad2331c2e5a37'
        for b in g['beats']:b['actor_id']=g['actor']['id']
        self.assertFalse(validate_ledger(g)['full_story_verified'])

    def test_pop_in_missing_intro_early_retirement_and_wrong_world_rejected(self):
        for mutant in (
            lambda g:g['beats'][0]['objects'].clear(),
            lambda g:g['beats'][0]['introduces'].clear(),
            lambda g:g['beats'][2]['objects'].clear(),
            lambda g:g['objects'][0].update(lifetime=[237,505]),
            lambda g:g['objects'][0].update(world_id='different'),
            lambda g:g['objects'][0].update(anchor_m=[0,1,2]),
            lambda g:g['objects'][0].update(mobility='movable'),
            lambda g:g['objects'][0].update(geometry_recipe_sha256='unknown'),
            lambda g:g['beats'][0]['native_requirements'].remove('actual_introduction_visibility'),
        ):
            g=draft_chair_ledger();mutant(g)
            with self.assertRaises(ValueError):validate_ledger(g)
    def test_teleport_yaw_pose_and_missing_transition_not_authorized(self):
        for mutant in (
            lambda g:g['beats'][3]['root_start'].update(root_m=[0,0,0]),
            lambda g:g['beats'][5]['root_start'].update(yaw_rad=0),
            lambda g:g['beats'][3]['root_start'].update(state='seated'),
            lambda g:g['beats'][2]['native_requirements'].remove('actual_source_pose_or_blend'),
            lambda g:g['beats'][6]['native_requirements'].remove('actual_actor_object_contact'),
            lambda g:g['beats'][6].update(actor_id='recast'),
            lambda g:g['beats'][6].update(start=0),
        ):
            g=draft_chair_ledger();mutant(g)
            with self.assertRaises(ValueError):validate_ledger(g)
    def test_prior_local_teleport_diagnostic_not_world_pose_proof(self):
        actual=[{'route':'walk','meta':{},'rows':[{'position':[0,0,2.478]}]},
                {'route':'wave','meta':{},'rows':[{'position':[0,0,0]}]},
                {'route':'sit','meta':{'chair':{'local_z':-.485}},'rows':[{'pose':[0]*567}]}]
        r=prior_native_diagnostic(actual)
        self.assertAlmostEqual(r['boundaries'][0]['local_horizontal_gap_m'],2.478)
        self.assertEqual(r['chair_native_metadata_seen_in'],['sit'])
        self.assertFalse(r['chair_persistent_absolute_anchor_verified'])
        self.assertFalse(r['full_story_verified'])
    def test_explicit_same_world_groups_also_held_and_prior_prop_disposition(self):
        p=[group(0,'sit_idle'),group(10,'walk')]
        r=continuity_gate(p)
        self.assertEqual(r['status'],'visual_continuity_held')
        kinds={x['kind'] for x in r['requirements']}
        self.assertIn('native_action_boundary',kinds)
        self.assertIn('prior_interaction_prop_disposition',kinds)
        self.assertIn('required_native_stand_up_or_explicit_seated_action',kinds)

    def test_isolated_action_not_complete_story(self):
        r=continuity_gate([group(0,'sit_idle')])
        self.assertEqual(r['status'],'not_applicable_no_contextual_action_boundary')
        self.assertFalse(r['full_story_verified'])
if __name__=='__main__':unittest.main()
