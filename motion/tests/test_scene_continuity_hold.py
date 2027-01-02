"""No claim that independently rendered actor action clocks form a physical story."""
import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'three'))
from plan_lab_job import build
from script_preflight import preflight
FIRST='In a dry forest in daylight, an adult man walks along the trail.'

class ContinuityHold(unittest.TestCase):
    def test_context_plan_keep_identity_but_hold_chair_and_root(self):
        raw=FIRST+' He waves hello. Then he sits down on a chair.'
        shots,_,m=build(raw,semantic_context=True)
        self.assertEqual(len({q['rocketbox_asset'] for q in shots}),1)
        r=preflight(raw,semantic_context=True,strict_subject_coverage=True)
        self.assertEqual(r['status'],'visual_review_held')
        self.assertEqual(r['plan_status'],'plan_valid_not_rendered')
        self.assertEqual(r['plan_id'],m['plan_id'])
        reasons=r['scene_continuity']['requirements']
        self.assertEqual(sum(x['reason']=='unverified_actor_root_and_pose_transition' for x in reasons),2)
        self.assertEqual(sum(x['reason']=='unverified_persistent_chair_anchor_and_approach' for x in reasons),1)
        self.assertFalse(r['scene_continuity']['persistent_world_proven'])
        self.assertFalse(r['scene_continuity']['object_lifetimes_proven'])
        gate=r['scene_state_ledger']
        self.assertEqual(gate['status'],'visual_continuity_held')
        self.assertFalse(gate['full_story_verified'])
        self.assertTrue(any(x.get('kind')=='persistent_interaction_object' and x.get('object_kind')=='chair' for x in gate['requirements']))

    def test_no_false_full_story_hold_on_single_exact_action(self):
        r=preflight(FIRST,semantic_context=True)
        self.assertEqual(r['status'],'plan_valid_not_rendered')
        self.assertEqual(r['scene_continuity']['status'],'no_inherited_action_chain')

    def test_same_actor_does_not_prove_global_position(self):
        r=preflight(FIRST+' He waves hello.',semantic_context=True)
        self.assertEqual(r['status'],'visual_review_held')
        self.assertEqual(r['scene_continuity']['requirements'][0]['reason'],'unverified_actor_root_and_pose_transition')

if __name__=='__main__':unittest.main()
