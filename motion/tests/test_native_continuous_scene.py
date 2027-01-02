"""Cross-track persistence: a grasp must belong to the same measured world/actor."""
import copy
import sys
import unittest
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(HERE), str(HERE/'three')]
from native_scene_track import VERSION as STATIC_VERSION
from native_grasp_track import VERSION as GRASP_VERSION
from native_continuous_scene import validate_continuous_scene


def fixtures():
    actor = {'id':'actor-01','sourceModelSha256':'a'*64,'sourceAnimationSha256':'b'*64}
    table = {'id':'table-01','kind':'table','geometrySha256':'c'*64,
             'anchor':[0,0,0],'yaw':0,'minGroundedLegs':4,'lifetime':[0,4]}
    static_spec = {'version':STATIC_VERSION,'frames':4,'worldId':'forest-01','actor':actor,
                   'objects':[table], 'maxRootStepM':.06,'maxYawStepRad':.10}
    static_rows = []
    for f in range(4):
        static_rows.append({'worldId':'forest-01','frame':f,
                            'actor':{**actor,'root':[0,.9,.01*f],'yaw':0},
                            'objects':[{k:v for k,v in table.items() if k not in ('minGroundedLegs','lifetime')}]})
        static_rows[-1]['objects'][0]['groundedLegs']=4
    hand='actor-01:left-hand'
    grasp = {'version':GRASP_VERSION,'worldId':'forest-01','frames':4,'actorId':actor['id'],
             'objectId':'carton-01','geometrySha256':'d'*64,'supportId':table['id'],'gripId':hand,
             'graspFrame':2,'rest':{'pos':[0,1,0],'quat':[0,0,0,1]},
             'maxStepM':.06,'maxRotationRad':.15,'minThumb':1,'minFingers':1}
    rows=[]
    for f in range(4):
        owner=table['id'] if f<2 else hand
        rows.append({**{k:grasp[k] for k in ('worldId','actorId','objectId','geometrySha256')},
                     'frame':f,'pos':[0,1 if f<=2 else 1.03,0],'quat':[0,0,0,1],
                     'owner':owner,'supports':[table['id'],hand] if f==2 else [owner],
                     'event':'grasp' if f==2 else None,'supportGapM':.03 if f==3 else 0,
                     'thumbContacts':1 if f>=2 else 0,'opposedFingerContacts':1 if f>=2 else 0,
                     'gripLocal':{'pos':[0,0,0],'quat':[0,0,0,1]},'hardHits':0})
    return static_spec,static_rows,grasp,rows


class NativeContinuousScene(unittest.TestCase):
    def test_same_clock_identity_grounded_support_and_grasp(self):
        x=validate_continuous_scene(*fixtures())
        self.assertEqual(x['status'],'reviewed_native_persistent_support_grasp_checked')
        self.assertEqual(x['frames'],4)
        self.assertEqual(x['supportId'],'table-01')
        self.assertEqual(x['graspFrame'],2)
        self.assertFalse(x['full_story_verified'])
        self.assertFalse(x['live_route_authorized'])

    def test_individually_coherent_tracks_cannot_be_spliced_between_worlds(self):
        s,sr,g,gr=fixtures()
        g['worldId']='other'
        for r in gr:r['worldId']='other'
        with self.assertRaisesRegex(ValueError,'same world'):validate_continuous_scene(s,sr,g,gr)

    def test_individually_coherent_track_cannot_be_spliced_between_actors(self):
        s,sr,g,gr=fixtures();g['actorId']='actor-02'
        for r in gr:r['actorId']='actor-02'
        with self.assertRaisesRegex(ValueError,'same world'):validate_continuous_scene(s,sr,g,gr)

    def test_fixture_cannot_spawn_when_interaction_begins(self):
        s,sr,g,gr=fixtures();s['objects'][0]['lifetime']=[2,4]
        sr[0]['objects']=[];sr[1]['objects']=[]
        with self.assertRaisesRegex(ValueError,'frame zero'):validate_continuous_scene(s,sr,g,gr)

    def test_unknown_support_or_duplicate_object_id_fails(self):
        s,sr,g,gr=fixtures();g['supportId']='imaginary-table'
        with self.assertRaisesRegex(ValueError,'support'):validate_continuous_scene(s,sr,g,gr)
        s,sr,g,gr=fixtures();g['objectId']='table-01'
        with self.assertRaisesRegex(ValueError,'distinct'):validate_continuous_scene(s,sr,g,gr)

    def test_wrong_hand_id_fails(self):
        s,sr,g,gr=fixtures();g['gripId']='another:left-hand'
        with self.assertRaisesRegex(ValueError,'hand'):validate_continuous_scene(s,sr,g,gr)

    def test_original_clock_mismatch_fails(self):
        s,sr,g,gr=fixtures();s['frames']=5;s['objects'][0]['lifetime']=[0,5]
        with self.assertRaisesRegex(ValueError,'same world'):validate_continuous_scene(s,sr,g,gr)

    def test_do_not_ignore_independent_hard_collision_or_fixture_movement(self):
        s,sr,g,gr=fixtures();gr[3]['hardHits']=1
        with self.assertRaises(ValueError):validate_continuous_scene(s,sr,g,gr)
        s,sr,g,gr=fixtures();sr[2]['objects'][0]=copy.deepcopy(sr[2]['objects'][0])
        sr[2]['objects'][0]['anchor']=[.1,0,0]
        with self.assertRaises(ValueError):validate_continuous_scene(s,sr,g,gr)

if __name__=='__main__':unittest.main()
