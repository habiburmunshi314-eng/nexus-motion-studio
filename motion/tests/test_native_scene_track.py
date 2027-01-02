"""Synthetic unit data tests exact gate behavior; no native scene claim."""
import copy
import math
import unittest
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parents[1];sys.path[:0]=[str(HERE),str(HERE/'three')]
from native_scene_track import validate_track,validate_spec,validate_introductions,VERSION

def sample():
    actor={'id':'7c2ad2331c2e5a37','sourceModelSha256':'a'*64,'sourceAnimationSha256':'b'*64}
    prop={'id':'chair-01','kind':'chair','geometrySha256':'c'*64,'anchor':[0,0,1],'yaw':math.pi}
    spec={'version':VERSION,'frames':3,'worldId':'world-1','actor':actor,
          'objects':[{**prop,'minGroundedLegs':4,'lifetime':[0,3]}],
          'maxRootStepM':.08,'maxYawStepRad':.1}
    rows=[{'worldId':'world-1','frame':n,'actor':{**actor,'root':[0,.89,.03*n],
           'yaw':math.pi-.02 if not n else -math.pi+.02*n},
           'objects':[{**prop,'groundedLegs':4}]} for n in range(3)]
    return spec,rows

class NativeSceneTrack(unittest.TestCase):
    def test_valid_exact_track_not_full_story_claim(self):
        s,r=sample();v=validate_track(s,r)
        self.assertFalse(v['full_story_verified']);self.assertEqual(v['frames'],3)
        self.assertAlmostEqual(v['maxRootStepM'],.03);self.assertAlmostEqual(v['maxYawStepRad'],.04)
    def test_reject_missing_popin_reappearance_tamper(self):
        for mutate in (
            lambda r:r[0]['objects'].clear(),
            lambda r:r[1]['objects'].clear(),
            lambda r:r[1]['objects'].append(copy.deepcopy(r[1]['objects'][0])),
            lambda r:r[1]['objects'][0].update(geometrySha256='d'*64),
            lambda r:r[1]['objects'][0].update(anchor=[0,0,1.001]),
            lambda r:r[1]['objects'][0].update(yaw=2.5),
            lambda r:r[1]['objects'][0].update(groundedLegs=3),
            lambda r:r[1]['actor'].update(id='recast'),
            lambda r:r[1]['actor'].update(root=[0,.89,3]),
            lambda r:r[1]['actor'].update(yaw=0),
            lambda r:r[1].update(worldId='new-world'),
            lambda r:r[1].update(frame=2),
            lambda r:r.pop(),
        ):
            s,r=sample();mutate(r)
            with self.assertRaises(ValueError):validate_track(s,r)
    def test_compliant_pad_does_not_change_static_base_identity(self):
        s,r=sample();r[2]['objects'][0]['padCompression']=.012
        self.assertEqual(validate_track(s,r)['frames'],3)
        r[2]['objects'][0]['padCompression']=.3
        with self.assertRaises(ValueError):validate_track(s,r)
    def test_planned_explicit_intro_not_unexplained_pop(self):
        s,r=sample();s['objects'][0]['lifetime']=[1,3];r[0]['objects']=[]
        self.assertEqual(validate_track(s,r)['objects'][0]['lifetime'],[1,3])
        r[0]['objects']=copy.deepcopy(r[1]['objects'])
        with self.assertRaises(ValueError):validate_track(s,r)
    def test_native_intro_mask_is_required_at_original_frame(self):
        s,r=sample();m={'worldId':'world-1','objectId':'chair-01','frame':0,
                        'visiblePixels':75,'totalPixels':100,'ratio':.75}
        self.assertFalse(validate_introductions(s,[m])['full_story_verified'])
        for change in ({'frame':1},{'visiblePixels':10,'ratio':.1},{'ratio':1},{'worldId':'other'}):
            with self.assertRaises(ValueError):validate_introductions(s,[{**m,**change}])
    def test_loose_motion_thresholds_and_unsupported_mobility_held(self):
        for mutate in (
            lambda s:s.update(maxRootStepM=5),
            lambda s:s.update(maxYawStepRad=math.pi),
            lambda s:s['objects'][0].update(lifetime=[0,2]),
            lambda s:s['objects'][0].update(mobility='movable'),
            lambda s:s['objects'][0].update(geometrySha256='arbitrary'),
        ):
            s,_=sample();mutate(s)
            with self.assertRaises(ValueError):validate_spec(s)
if __name__=='__main__':unittest.main()
