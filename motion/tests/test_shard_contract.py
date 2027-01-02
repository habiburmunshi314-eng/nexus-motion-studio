from pathlib import Path
import sys,unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'three'))
from shard_contract import ranges,segments,plan_id,validate_manifests
class ShardContractTest(unittest.TestCase):
    def setUp(self):
        self.plan=[dict(frames=5,world='A',actor='one'),dict(frames=4,world='B',actor='two'),dict(frames=7,world='A',actor='one')]
    def test_absolute_world_clock_preserved(self):
        r=ranges(self.plan,6);self.assertEqual([(x['start'],x['end']) for x in r],[(0,6),(6,12),(12,16)])
        a=list(segments(self.plan,6,12,lambda q:q['world']))
        self.assertEqual([(s['shot'],s['start'],s['end'],s['offset']) for s in a],[(1,1,4,0),(2,0,3,5)])
        self.assertEqual(a[1]['q']['frames'],7)
    def test_join_requires_complete_exact_plan(self):
        m=[dict(x,status='shard_rendered_lab',frames=x['end']-x['start'],size=[1080,1920],fps=30) for x in ranges(self.plan,6)]
        self.assertEqual(validate_manifests(self.plan,list(reversed(m))),m)
        for bad in [m[1:],m[:-1],[m[0],m[0],*m[1:]],[{**m[0],'plan_id':'x'},*m[1:]]]:
            with self.assertRaises(ValueError):validate_manifests(self.plan,bad)
if __name__=='__main__':unittest.main()
