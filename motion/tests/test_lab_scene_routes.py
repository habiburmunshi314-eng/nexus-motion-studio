import unittest,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'three'))
from scene_route import resolve_route
from planner import plan
class SceneRoutes(unittest.TestCase):
    def test_coastal_rooms_survive_caption_split(self):
        shots=plan('Samundar ke paas ghar ki rasoi mein subah ki roshni hai.')
        self.assertEqual(len(shots),2)
        self.assertTrue(all(resolve_route(s,'mixed')=='interior' for s in shots))
        self.assertEqual(shots[0]['layout'],shots[1]['layout'])
    def test_mixed_reuses_correct_proven_world(self):
        shots=plan('Aadmi jungle mein chalta hai. Subah coastal rasoi mein roshni hai.')
        self.assertEqual([resolve_route(s,'mixed') for s in shots],['grounded','interior'])
    def test_refuse_generic_or_unsupported(self):
        for s in ('Purana mahal tha.','Coastal hall mein ek aadmi hai.','Coastal hall mein raat hai.','Aadmi bheed mein chalta hai.'):
            with self.assertRaises(ValueError):
                for q in plan(s):resolve_route(q,'mixed')

    def test_grounded_shard_recast_rejected(self):
        from shard_contract import ranges,validate_manifests
        q=plan('Aadmi jungle mein chalta hai.')[0];q['frames']=4;shots=[q]
        m=[]
        for a in ranges(shots,2):
            a.update(status='shard_rendered_lab',frames=2,size=[1080,1920],fps=30,backend='mixed',shots=[dict(shot=0,global_start=a['start'],global_end=a['end'],route='grounded',actor=q['actor_profile']['id'],modelSha256='a'*64)])
            m.append(a)
        self.assertEqual(validate_manifests(shots,m),m)
        m[1]['shots'][0]['modelSha256']='b'*64
        with self.assertRaises(ValueError):validate_manifests(shots,m)
