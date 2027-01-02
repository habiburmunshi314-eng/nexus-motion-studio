"""Exact candidate plan/physics guard tests; no fake native proof."""
import copy
import hashlib
import math
from pathlib import Path
import sys
import shutil
import tempfile
import unittest

HERE=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(HERE),str(HERE/'three')]
from three import chair_chain_candidate as c


class FixedChairChain(unittest.TestCase):
    def setUp(self):
        self.plan,self.meta=c.build_candidate()

    def test_literal_plan_exact_clock_and_caps(self):
        self.assertTrue(c.validate_candidate_plan(self.plan,self.meta))
        self.assertEqual("\n".join(q['text'] for q in self.plan),c.SCRIPT)
        self.assertEqual(sum(q['frames'] for q in self.plan),392)
        self.assertEqual([q['start'] for q in self.plan],[0,30,90,155,220,305])
        self.assertEqual([q['frames'] for q in self.plan],[30,60,65,65,85,87])
        self.assertEqual(len({c.candidate_world_key(q) for q in self.plan}),1)
        self.assertEqual({q['rocketbox_group'] for q in self.plan},{0})
        self.assertEqual({q['actor_profile']['id'] for q in self.plan},{c.actor_profile()['id']})

    def test_model_source_verified_exact(self):
        r=c.verify_model_registry()
        self.assertEqual(r['model_sha256'],c.MODEL_SHA)
        self.assertEqual(r['animation_sha256'],c.ANIMATION_SHA)

    def test_exact_proof_source_closure_and_no_auto_route(self):
        route=c.resolve_fixed_proof_route(self.plan,self.meta)
        self.assertEqual(route['page'],c.PAGE)
        self.assertTrue(route['fixed_proof_only'])
        self.assertFalse(route['auto_select'])
        self.assertFalse(route['live_route_authorized'])
        src=Path(c.__file__).parent
        with tempfile.TemporaryDirectory() as tmp:
            dest=Path(tmp)
            for name in (*c.SOURCE_FILES,c.SOURCE_PIN_FILE):
                dst=dest/name;dst.parent.mkdir(parents=True,exist_ok=True)
                shutil.copyfile(src/name,dst)
            self.assertEqual(c.resolve_fixed_proof_route(self.plan,self.meta,dest),route)
            (dest/c.PAGE).write_text('changed')
            self.assertRaises(ValueError,c.resolve_fixed_proof_route,self.plan,self.meta,dest)
            shutil.copyfile(src/c.PAGE,dest/c.PAGE)
            (dest/c.SOURCE_PIN_FILE).write_text('{}')
            self.assertRaises(ValueError,c.resolve_fixed_proof_route,self.plan,self.meta,dest)

    def test_no_arbitrary_caption_rewrite(self):
        for raw in (c.SCRIPT+'\n',c.SCRIPT.replace('right','left',1),
                    c.SCRIPT.replace('adult man','adult woman'),
                    c.SCRIPT.replace('A chair','The chair'),
                    c.SCRIPT.replace('He sits','He does not sit'),
                    c.SCRIPT.replace('A chair waits','A table waits'),
                    'John walks into a forest. He waves. He sits.',None):
            with self.subTest(raw=raw):
                self.assertRaises(ValueError,c.build_candidate,raw)
                self.assertFalse(c.candidate_preflight(raw)['full_story_verified'])

    def test_planned_persistence_separate_from_actual_proof(self):
        g=self.meta['scene_graph_requirements']
        obj=g['objects'][0]
        self.assertEqual(obj['id'],c.OBJECT_ID)
        self.assertEqual(obj['lifetime'],[0,392])
        self.assertEqual(obj['introduced_at_frame'],0)
        self.assertTrue(obj['introduction_visible_required'])
        self.assertEqual(obj['anchor_m'],list(c.ANCHOR))
        self.assertEqual(obj['yaw_rad'],-math.pi)
        self.assertTrue(all(s['object_ids']==[c.OBJECT_ID] for s in g['stages']))
        self.assertFalse(g['native_state_adapter_verified'])
        self.assertFalse(g['continuous_native_story_authorized'])
        self.assertEqual(c.candidate_preflight(c.SCRIPT)['status'],'visual_continuity_held')
        self.assertFalse(c.REGISTRY['auto_select'])
        self.assertFalse(self.meta['live_route_authorized'])

    def test_exact_shot_mutation_rejected(self):
        changes={'start':1,'frames':1,'rocketbox_group':7,'rocketbox_frames':391,
                 'rocketbox_asset':'Male_Adult_04','rocketbox_clip':'walk','layout':8,
                 'parked':True,'wet':True,'scene':'city','location':'city','light':'night',
                 'crowd_count':2,'action':'walk','chair_anchor_m':[0,0,0],
                 'chair_yaw_rad':0,'persistent_chair_object_id':'chair-02',
                 'scene_state_world_id':'another','text':'changed','original_caption_sha256':'0'*64}
        for key,val in changes.items():
            q=copy.deepcopy(self.plan[0]);q[key]=val
            with self.subTest(key=key):
                self.assertFalse(c.eligible_candidate(q))
                self.assertRaises(ValueError,c.candidate_world_key,q)
                shots=copy.deepcopy(self.plan);shots[0]=q
                self.assertRaises(ValueError,c.validate_candidate_plan,shots,self.meta)

    def test_reordered_plan_and_forged_release_rejected(self):
        self.assertRaises(ValueError,c.validate_candidate_plan,list(reversed(self.plan)),self.meta)
        for key in ('full_story_verified','live_route_authorized','proof'):
            m=copy.deepcopy(self.meta);m[key]=True
            self.assertRaises(ValueError,c.validate_candidate_plan,self.plan,m)

    def test_exact_stage_mapping(self):
        for n in (0,29,30,89,90,154,155,219,220,304,305,391):
            self.assertLessEqual(c.stage_at(n).first,n)
            self.assertGreaterEqual(c.stage_at(n).last,n)
        for n in (-1,392,True,3.5):
            self.assertRaises(ValueError,c.stage_at,n)

    def chair_tick(self,**kw):
        contact={'tested':4803,'hits':0,'hardTriangleHits':0,'padTriangleHits':0,
                 'deepPadTriangleHits':0,'closest':.1,'padViolations':0,'penetration':0.,
                 'seatContact':0,'padCompression':0.,'seatGap':.01,'vertexSeatGap':.01,
                 'clippedSurfaceMinimum':None,'clippedSurfaceTriangles':0,'softPadContactTriangles':0,'supportNearTriangles':0}
        contact.update(kw)
        return {'chairClearance':contact,'sceneState':{'objects':[{'id':c.OBJECT_ID,'padCompression':contact['padCompression']}]}}
    
    def test_deep_triangle_missing_is_baseline_only(self):
        row=self.chair_tick();del row['chairClearance']['deepPadTriangleHits']
        c.validate_chair_tick(row,0,{ },baseline=True)
        self.assertRaises(ValueError,c.validate_chair_tick,row,0,{})
        self.assertRaises(ValueError,c.validate_chair_tick,self.chair_tick(deepPadTriangleHits=2),378,{})
        self.assertRaises(ValueError,c.validate_chair_tick,self.chair_tick(deepPadTriangleHits=False),378,{})

    def test_penetration_compression_support_and_contact_failures(self):
        for kv,n in (({'hits':1},0),({'hardTriangleHits':1},0),({'padTriangleHits':1},0),
                     ({'padCompression':.021},378),({'padCompression':.001},24),
                     ({'penetration':.0061},378),({'seatContact':2},342),
                     ({'seatContact':3,'seatGap':.007},342),
                     ({'seatContact':3,'seatGap':-.007},342)):
            self.assertRaises(ValueError,c.validate_chair_tick,self.chair_tick(**kv),n,{})

    def test_corrected_triangle_surface_compression_and_gap_recomputed(self):
        # Synthetic contract example: a triangle interior lies below every
        # original seat vertex, so actual clipped surface—not vertices—sets
        # required soft support compression.
        top=c.CHAIR_TOP;minimum=top-.012
        q=self.chair_tick(clippedSurfaceMinimum=minimum,clippedSurfaceTriangles=2,
                          softPadContactTriangles=2,supportNearTriangles=2,padCompression=.010,seatContact=3,
                          vertexSeatGap=.003,seatGap=-.002)
        c.validate_chair_tick(q,378,{})
        for key,value in (('clippedSurfaceMinimum',top-.014),
                          ('supportNearTriangles',0),
                          ('clippedSurfaceTriangles',0),('seatGap',.003),
                          ('padCompression',.009)):
            changed=copy.deepcopy(q);changed['chairClearance'][key]=value
            changed['sceneState']['objects'][0]['padCompression']=changed['chairClearance']['padCompression']
            self.assertRaises(ValueError,c.validate_chair_tick,changed,378,{})

    def test_prop_identity_never_replaced_with_equivalent(self):
        row=self.chair_tick()
        row['sceneState']['objects'][0]['id']='chair-02'
        self.assertRaises(ValueError,c.validate_chair_tick,row,0,{})

    def test_missing_native_setup_denied(self):
        self.assertRaises(ValueError,c.validate_native_meta,self.plan[0],{})
        self.assertRaises(ValueError,c.validate_native_ticks,self.plan,{},[])
        self.assertRaises(ValueError,c.validate_native_baseline_ticks,self.plan,{},[])

    def test_native_track_requires_static_anchor_actual_geometry_and_actor_sources(self):
        spec=c.native_track_spec()
        self.assertIn(c.OBJECT_ID,str(spec))
        self.assertIn(c.CHAIR_GEOMETRY_SHA,str(spec))
        self.assertIn(c.MODEL_SHA,str(spec))
        self.assertIn(c.ANIMATION_SHA,str(spec))


if __name__=='__main__':
    unittest.main()
