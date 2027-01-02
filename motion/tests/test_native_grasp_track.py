import unittest,copy,sys
from pathlib import Path
HERE=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(HERE),str(HERE/'three')]
from native_grasp_track import VERSION,validate_grasp_track

def sample():
    rest={'pos':[0,1,0],'quat':[0,0,0,1]}
    s={'version':VERSION,'worldId':'w','frames':4,'actorId':'actor','objectId':'carton','geometrySha256':'a'*64,
       'supportId':'table','gripId':'left-hand','graspFrame':2,'rest':rest,'maxStepM':.06,'maxRotationRad':.20,'minThumb':4,'minFingers':6}
    rows=[]
    for i in range(4):
        owned=i>=2
        row={k:s[k] for k in ('worldId','actorId','objectId','geometrySha256')}
        row.update(frame=i,pos=[0,1+(.03 if i==3 else 0),0],quat=[0,0,0,1],
                   owner='left-hand' if owned else 'table',supports=['table','left-hand'] if i==2 else ['left-hand'] if owned else ['table'],
                   event='grasp' if i==2 else None,supportGapM=.03 if i==3 else 0,
                   thumbContacts=4 if owned else 0,opposedFingerContacts=6 if owned else 0,
                   gripLocal={'pos':[0,0,0] if owned else [i,0,0],'quat':[0,0,0,1]},hardHits=0)
        rows.append(row)
    return s,rows
class NativeGrasp(unittest.TestCase):
    def test_exact_single_supported_handoff(self):
        s,r=sample();x=validate_grasp_track(s,r);self.assertFalse(x['full_story_verified']);self.assertAlmostEqual(x['maxStepM'],.03)
    def test_reject_pop_teleport_fake_grip_and_hard_hit(self):
        for change in (lambda r:r[0].update(objectId='other'),
                       lambda r:r[0].update(pos=[0,1.01,0]),
                       lambda r:r[2].update(supports=['left-hand']),
                       lambda r:r[2].update(thumbContacts=0),
                       lambda r:r[2].update(event=None),
                       lambda r:r[3].update(pos=[0,2,0]),
                       lambda r:r[3]['gripLocal'].update(pos=[0,.1,0]),
                       lambda r:r[3].update(opposedFingerContacts=1),
                       lambda r:r[1].update(hardHits=1),
                       lambda r:r.pop(1)):
            s,r=sample();change(r)
            with self.assertRaises(ValueError):validate_grasp_track(s,r)
    def test_quaternion_sign_not_false_rotation(self):
        s,r=sample();r[3]['quat']=[0,0,0,-1];r[3]['gripLocal']['quat']=[0,0,0,-1]
        self.assertEqual(validate_grasp_track(s,r)['maxRotationRad'],0)
if __name__=='__main__':unittest.main()
