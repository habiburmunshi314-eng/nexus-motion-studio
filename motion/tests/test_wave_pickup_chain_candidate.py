"""Exact dormant route plan/guard tests; no mock physical receipts."""
import copy
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest

HERE=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(HERE),str(HERE/'three')]
from three import wave_pickup_chain_candidate as c
from three.scene_route import resolve_route
from three.native_grasp_track import validate_spec,digest as grasp_digest


class FixedWavePickupChain(unittest.TestCase):
    def setUp(self):self.plan,self.meta=c.build_candidate()

    def test_exact_original_plan_and_clocks(self):
        self.assertTrue(c.validate_candidate_plan(self.plan,self.meta))
        self.assertEqual(self.meta['plan_id'],'40560fce98a77efc3b22d716d90f7ec189c4b1f568043b92ab53d999e7e2192b')
        self.assertEqual('\n'.join(q['text'] for q in self.plan),c.SCRIPT)
        self.assertEqual([q['start'] for q in self.plan],[0,86,146])
        self.assertEqual([q['frames'] for q in self.plan],[86,60,36])
        self.assertEqual(sum(q['frames'] for q in self.plan),182)
        self.assertEqual({q['rocketbox_frames'] for q in self.plan},{182})
        self.assertEqual({q['rocketbox_group'] for q in self.plan},{0})
        self.assertEqual(len({c.candidate_world_key(q) for q in self.plan}),1)
        self.assertEqual({q['actor_profile']['id'] for q in self.plan},{c.ACTOR_ID})
        self.assertTrue(all(c.eligible_candidate(q) for q in self.plan))

    def test_typed_clock_exact_adapter_spans(self):
        r=self.meta['typed_recipe']
        self.assertEqual([s['end']-1 for s in r['stages']],list(c.STAGE_ENDS))
        self.assertEqual([s['source_first_frame'] for s in r['stages']],[0,1,1])
        self.assertEqual([s['source_last_frame'] for s in r['stages']],[85,60,36])
        self.assertEqual([s['source_fps'] for s in r['stages']],[30]*3)
        self.assertEqual([s['entry_state'] for s in r['stages']],['standing','standing','pickup_ready'])
        self.assertEqual([s['exit_state'] for s in r['stages']],['standing','pickup_ready','holding'])
        self.assertEqual(r['actor']['source_animation_sha256'],c.WAVE_SHA)
        source=self.meta['motion_source_contract']
        self.assertEqual(source['motion_recipe_sha256'],c.RECIPE_SHA)
        self.assertEqual(source['pickup_donor_animation_sha256'],c.DONOR_SHA)
        self.assertEqual(source['retarget_bind_sha256'],c.MANNEQUIN_SHA)
        self.assertEqual(source['stage_sources'][2]['raw_tracks'],67)
        self.assertEqual(source['stage_sources'][2]['raw_duration_s'],.800000011920929)
        self.assertFalse(source['native_source_adapter_verified'])
        self.assertEqual(r['objects'][0]['id'],c.TABLE_ID)
        self.assertEqual(r['objects'][0]['lifetime'],[0,182])
        self.assertEqual([s['object_ids'] for s in r['stages']],[[c.TABLE_ID]]*3)
        self.assertFalse(r['stages'][1]['native_seam']['actual_boundary_verified'])
        self.assertFalse(r['stages'][2]['native_seam']['actual_boundary_verified'])
        self.assertEqual(r['stages'][2]['interacting_object_ids'],[c.TABLE_ID])
        self.assertFalse(r['full_story_verified'])

    def test_both_fixed_and_movable_object_introduction_lifetime(self):
        g=self.meta['scene_graph_requirements']
        table,carton=g['objects']
        self.assertEqual(table['anchor_m'],list(c.TABLE_ANCHOR))
        self.assertEqual(table['min_grounded_legs'],4)
        self.assertEqual(carton['rest_anchor_m'],list(c.CARTON_REST))
        self.assertEqual(carton['rest_quaternion'],list(c.CARTON_QUAT))
        for o in (table,carton):
            self.assertEqual(o['introduced_at_frame'],0)
            self.assertEqual(o['lifetime'],[0,182])
            self.assertTrue(o['introduction_visible_required'])
        self.assertEqual(carton['support_id'],c.TABLE_ID)
        self.assertEqual(carton['grip_id'],c.GRIP_ID)
        self.assertEqual(carton['acquire_frame'],161)
        self.assertEqual(carton['supported_until_inclusive_frame'],161)
        self.assertEqual(carton['held_from_inclusive_frame'],161)
        self.assertEqual(carton['held_until_exclusive_frame'],182)
        self.assertFalse(carton['native_state_adapter_verified'])
        self.assertEqual([s['object_ids'] for s in g['stages']],[[c.TABLE_ID,c.CARTON_ID]]*3)
        self.assertFalse(g['continuous_native_story_authorized'])

    def test_prior_reviewed_grasp_spec_exact_json_digest(self):
        spec=c.native_grasp_spec();validate_spec(spec)
        expected=json.loads((Path(c.__file__).parent/'rocketbox_wave_pickup_chain_provenance.json').read_text())['genericGraspSpec']
        self.assertEqual(spec,expected)
        self.assertEqual(grasp_digest(spec),'73d3649413e59e2e6b967f189f4c675eaa63a9dd255bdea3f4fbecde32c2f20b')
        self.assertEqual(grasp_digest(spec),grasp_digest(expected))

    def test_exact_fixture_only_no_rewrite(self):
        for raw in (None,c.SCRIPT+'\n',c.SCRIPT.replace('lifts','does not lift'),
                    c.SCRIPT.replace('carton','cup'),c.SCRIPT.replace('stance','walks'),
                    c.SCRIPT.replace('A man','A woman'),'Another man waves and picks up a carton.'):
            with self.subTest(raw=raw):
                self.assertRaises(ValueError,c.build_candidate,raw)
                v=c.candidate_preflight(raw)
                self.assertFalse(v['full_story_verified'])
                self.assertFalse(v['live_route_authorized'])

    def test_dormant_default_route_held(self):
        for q in self.plan:self.assertRaises(ValueError,resolve_route,q,'mixed')
        self.assertFalse(c.REGISTRY['auto_select'])
        self.assertFalse(self.meta['full_story_verified'])
        self.assertFalse(self.meta['live_route_authorized'])
        self.assertEqual(c.candidate_preflight(c.SCRIPT)['status'],'visual_continuity_held')

    def test_mutated_actor_world_prop_clock_and_caption_denied(self):
        changes={'text':'changed','start':1,'frames':1,'rocketbox_frames':181,'rocketbox_group':1,
                 'layout':123,'scene':'city','location':'city','light':'night','wet':True,'parked':True,
                 'action':'pick_up','crowd_count':2,'rocketbox_version':'rocketbox-v1','rocketbox_clip':'wave',
                 'rocketbox_asset':'Male_Adult_04','actor_profile':{**c.actor_profile(),'age':28},
                 'scene_state_world_id':'other-world','persistent_table_object_id':'table-02',
                 'persistent_carton_object_id':'carton-02','table_anchor_m':[0,0,0],
                 'carton_rest_anchor_m':[0,0,0],'carton_rest_quaternion':[0,0,0,1],
                 'camera':'pull','wave_pickup_chain_stage':'pickup',
                 'scene_graph_requirements_sha256':'0'*64,'original_caption_sha256':'0'*64,
                 'crowd_count':False}
        for k,v in changes.items():
            q=copy.deepcopy(self.plan[0]);q[k]=v
            with self.subTest(field=k):
                self.assertFalse(c.eligible_candidate(q))
                self.assertRaises(ValueError,c.candidate_world_key,q)
                plan=copy.deepcopy(self.plan);plan[0]=q
                self.assertRaises(ValueError,c.validate_candidate_plan,plan,self.meta)
        # A competing native route flag must never be admitted even if its
        # value would be ignored by the renderer.
        q={**self.plan[0],'rocketbox_prop':False}
        self.assertFalse(c.eligible_candidate(q))

    def test_metadata_no_forged_proof_dynamic_pop_in_or_grasp_shift(self):
        for key in ('proof','full_story_verified','live_route_authorized'):
            m=copy.deepcopy(self.meta);m[key]=True
            self.assertRaises(ValueError,c.validate_candidate_plan,self.plan,m)
        for k,v in (('lifetime',[146,182]),('acquire_frame',165),('support_id','other-table'),
                    ('grip_id','other-hand'),('introduced_at_frame',146),('geometry_sha256','f'*64)):
            m=copy.deepcopy(self.meta);m['scene_graph_requirements']['objects'][1][k]=v
            self.assertRaises(ValueError,c.validate_candidate_plan,self.plan,m)
        m=copy.deepcopy(self.meta);m['motion_source_contract']['motion_recipe_sha256']=c.WAVE_SHA
        self.assertRaises(ValueError,c.validate_candidate_plan,self.plan,m)
        m=copy.deepcopy(self.meta);m['proof']=0
        self.assertRaises(ValueError,c.validate_candidate_plan,self.plan,m)
        self.assertRaises(ValueError,c.validate_candidate_plan,list(reversed(self.plan)),self.meta)

    def test_source_exact_proof_resolver_not_live_route(self):
        r=c.resolve_fixed_proof_route(self.plan,self.meta)
        self.assertEqual(r['page'],c.PAGE)
        self.assertTrue(r['fixed_proof_only'])
        self.assertFalse(r['auto_select']);self.assertFalse(r['live_route_authorized'])
        self.assertEqual(r['source_manifest_sha256'],c.SOURCE_PIN_MANIFEST_SHA)
        src=Path(c.__file__).parent
        with tempfile.TemporaryDirectory() as name:
            dest=Path(name)
            for f in (*c.SOURCE_FILES,c.SOURCE_PIN_FILE):
                p=dest/f;p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src/f,p)
            self.assertEqual(c.resolve_fixed_proof_route(self.plan,self.meta,dest),r)
            (dest/c.PAGE).write_text('changed')
            self.assertRaises(ValueError,c.resolve_fixed_proof_route,self.plan,self.meta,dest)
            shutil.copyfile(src/c.PAGE,dest/c.PAGE)
            (dest/c.SOURCE_PIN_FILE).write_text('{}')
            self.assertRaises(ValueError,c.resolve_fixed_proof_route,self.plan,self.meta,dest)

if __name__=='__main__':unittest.main()
