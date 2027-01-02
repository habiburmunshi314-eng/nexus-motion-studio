"""Independent proof gate unit tests, not native frame evidence."""
import unittest,sys
from copy import deepcopy
from pathlib import Path
HERE=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(HERE),str(HERE/'three')]
from representative_native_chair_chain import FULL_SAMPLES,SMOKE_SAMPLES,check_visibility,track_spec,GEOMETRY_SHA,image_info,compare_soft_revision

class ChairProofHelpers(unittest.TestCase):
    def test_original_frame_budget_and_nonduplicate_remote_smoke(self):
        self.assertEqual(len(FULL_SAMPLES),15)
        self.assertEqual(FULL_SAMPLES,tuple(sorted(set(FULL_SAMPLES))))
        self.assertEqual(len(SMOKE_SAMPLES),2)
        self.assertEqual(SMOKE_SAMPLES,(378,391))
        self.assertEqual(set(SMOKE_SAMPLES)&set(FULL_SAMPLES),{391}) # revised failed pad frame, not repeat of successful proof
        self.assertEqual((FULL_SAMPLES[0],FULL_SAMPLES[-1]),(0,391))
    def test_introduction_visibility_and_natural_seat_occlusion(self):
        m={'world':'w','actor':'a'}
        v={'world':'w','actor':'a','frame':0,
           'actorVisibility':{'actorPixels':400,'visiblePixels':400,'ratio':1},
           'chairVisibility':{'actorPixels':100,'visiblePixels':75,'ratio':.75}}
        self.assertEqual(check_visibility(v,0,m)['frame'],0)
        v['chairVisibility'].update(visiblePixels=20,ratio=.20)
        with self.assertRaises(ValueError):check_visibility(v,0,m)
        v['frame']=391
        self.assertEqual(check_visibility(v,391,m)['frame'],391)
        v['actorVisibility'].update(visiblePixels=300,ratio=.75)
        with self.assertRaises(ValueError):check_visibility(v,391,m)
    def test_visibility_wrong_actor_clock_and_counts_rejected(self):
        m={'world':'w','actor':'a'}
        for change in ('frame','actor','world','ratio'):
            v={'world':'w','actor':'a','frame':0,'actorVisibility':{'actorPixels':400,'visiblePixels':400,'ratio':1},
               'chairVisibility':{'actorPixels':100,'visiblePixels':75,'ratio':.75}}
            if change=='ratio':v['chairVisibility']['ratio']=1
            else:v[change]='bad'
            with self.assertRaises(ValueError):check_visibility(v,0,m)
    def test_cushion_revision_cannot_hide_actor_or_camera_change(self):
        old=[{'frame':n,'pose':[n],'chairClearance':{'hardTriangleHits':0,'padCompression':0},
              'sceneState':{'objects':[{'id':'chair-01','padCompression':0}]},
              'cameraProof':{'position':[0,1,3],'maxChairX':.5,'maxChairY':.4}} for n in range(392)]
        revised=deepcopy(old);revised[378]['chairClearance'].update(padCompression=.008,deepPadTriangleHits=0)
        revised[378]['sceneState']['objects'][0]['padCompression']=.008
        self.assertEqual(compare_soft_revision(old,revised,{}, {})['changed_cushion_frames'],[378])
        for field in ('pose','camera','chair'):
            q=deepcopy(revised)
            if field=='pose':q[378]['pose']=[1]
            elif field=='camera':q[378]['cameraProof']['position']=[1,1,3]
            else:q[378]['sceneState']['objects'][0]['id']='chair-02'
            with self.assertRaises(ValueError):compare_soft_revision(old,q,{}, {})
    def test_track_spec_uses_planned_anchor_not_actual_self_report(self):
        q={'chair_anchor_m':[0,0,1],'scene_state_world_id':'fixed'}
        p={'scene_graph_requirements':{'actor':{'id':'a','source_model_sha256':'a'*64,'source_animation_sha256':'b'*64},
           'objects':[{'id':'chair-01','mobility':'static','lifetime':[0,392],'anchor_m':[0,0,1],'yaw_rad':0}]}}
        spec=track_spec(q,p);self.assertEqual(spec['objects'][0]['geometrySha256'],GEOMETRY_SHA)
        p['scene_graph_requirements']['objects'][0]['lifetime']=[2,392]
        with self.assertRaises(ValueError):track_spec(q,p)
if __name__=='__main__':unittest.main()
