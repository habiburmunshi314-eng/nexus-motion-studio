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
            a.update(status='shard_rendered_lab',frames=2,size=[1080,1920],fps=30,backend='mixed',shots=[dict(shot=0,global_start=a['start'],global_end=a['end'],world_offset=0,world_frame_start=a['start'],world_frame_end=a['end'],route='grounded',actor=q['actor_profile']['id'],modelSha256='a'*64)])
            m.append(a)
        self.assertEqual(validate_manifests(shots,m),m)
        m[1]['shots'][0]['world_frame_start']=0
        with self.assertRaises(ValueError):validate_manifests(shots,m)
        m[1]['shots'][0]['world_frame_start']=2
        m[1]['shots'][0]['modelSha256']='b'*64
        with self.assertRaises(ValueError):validate_manifests(shots,m)
    def test_fictional_planet_route_and_real_objects_fail_closed(self):
        from scene_route import resolve_route
        from planner import plan
        cases=[('Kalpanik grah antariksh mein ghoomta hai.','terran'),('Kalpanik ringed planet ghoom raha hai.','ringed'),('Kalpanik taara chamakta hai.','sun'),('Kalpanik grah ka chand orbit karta hai.','orbit')]
        for text,preset in cases:
            q=plan(text)
            self.assertTrue(q and all(resolve_route(x,'mixed')=='planet' and x['space_preset']==preset for x in q))
        for text in ('Asli Earth antariksh mein ghoomti hai.','Kalpanik Saturn ring ke saath.'):
            with self.assertRaises(ValueError):
                for q in plan(text):resolve_route(q,'mixed')
    def test_generic_crowd_and_lead_context(self):
        from scene_route import validate_plan_routes
        from planner import plan
        q=plan('Bheed jungle mein paidal chal rahi hai.')
        self.assertEqual(q[0]['crowd_count'],32)
        self.assertIsNone(q[0]['actor_profile'])
        self.assertEqual(validate_plan_routes(q,'mixed'),['crowd'])
        q=plan('Subah aadmi jungle mein chalta hai. | Aadmi jungle ki bheed mein chalta hai.')
        self.assertEqual(q[0]['actor_profile'],q[1]['actor_profile'])
        self.assertEqual(validate_plan_routes(q,'mixed'),['grounded','crowd'])
        q[1]['frames']=151
        with self.assertRaises(ValueError):validate_plan_routes(q,'mixed')
    def test_dynamic_shards_cover_full_timeline(self):
        from plan_lab_job import build
        s='Subah aadmi jungle mein chalta hai. | Aadmi jungle ki bheed mein paidal chalta hai. | Subah coastal rasoi mein roshni hai. | Kalpanik grah ka chand orbit karta hai. | Woh jungle mein paidal chalta hai.'
        q,t,m=build(s)
        self.assertEqual(m['routes'],['grounded','crowd','interior','planet','grounded'])
        self.assertEqual(t[0]['start'],0)
        self.assertEqual(t[-1]['end'],sum(x['frames'] for x in q))
        self.assertTrue(all(a['end']==b['start'] for a,b in zip(t,t[1:])))
        self.assertTrue(all((x['end']-x['start'])<=15 for x in t if x['route']=='crowd'))
        q,t,m=build(s,3)
        self.assertEqual(m['frames'],15);self.assertTrue(m['proof']);self.assertEqual(len(t),5)
