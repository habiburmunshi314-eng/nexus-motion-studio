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
    def test_quiet_city_requires_explicit_approved_context(self):
        from plan_lab_job import build
        from scene_route import validate_plan_routes
        text='Shaam ka modern khaali shehar aur sadak.'
        q,t,m=build(text)
        self.assertEqual(m['routes'],['city'])
        self.assertIsNone(q[0]['actor_profile']);self.assertEqual(q[0]['crowd_count'],0)
        self.assertTrue(all(x['end']-x['start']<=12 for x in t))
        for s in ('Shaam ka modern shehar aur bheed bhari sadak.','Subah ka modern khaali shehar aur sadak.',
                  'Shaam ka purana khaali shehar aur sadak.','Shaam ka modern khaali shehar aur sadak jahan log hain.',
                  'Shaam ka modern khaali shehar aur sadak par gaadi nahi.','Shaam ka modern khaali shehar aur sadak par baarish.'):
            with self.assertRaises(ValueError):build(s)
        q[0]['frames']=121
        with self.assertRaises(ValueError):validate_plan_routes(q,'mixed')
    def test_city_shard_requires_seed_collision_clock_evidence(self):
        from shard_contract import ranges,validate_manifests
        q=plan('Shaam ka modern khaali shehar aur sadak.')[0];q['frames']=4;shots=[q]
        m=[]
        for a in ranges(shots,2):
            a.update(status='shard_rendered_lab',frames=2,size=[1080,1920],fps=30,backend='mixed',shots=[dict(shot=0,global_start=a['start'],global_end=a['end'],world_offset=0,world_frame_start=a['start'],world_frame_end=a['end'],route='city',actor=None,citySeed=q['layout'],city_collisions=0,city_clock=a['end']/30)])
            m.append(a)
        self.assertEqual(validate_manifests(shots,m),m)
        m[1]['shots'][0]['city_clock']=0
        with self.assertRaises(ValueError):validate_manifests(shots,m)
        m[1]['shots'][0]['city_clock']=4/30;m[1]['shots'][0]['city_collisions']=1
        with self.assertRaises(ValueError):validate_manifests(shots,m)
    def test_textured_lead_is_deterministic_and_explicit(self):
        from plan_lab_job import build
        from wardrobe_profiles import candidate
        s='Subah aadmi jungle mein chalta hai. | Aadmi jungle ki bheed mein chalta hai. | Shaam ka modern khaali shehar aur sadak.'
        q,t,m=build(s,3,textured_lead=True)
        self.assertTrue(m['textured_lead']);self.assertEqual(m['routes'],['grounded','crowd','city'])
        self.assertTrue(q[0]['textured_lead'] and q[1]['textured_lead'])
        self.assertNotIn('textured_lead',q[2])
        a,b=candidate(q[0]['actor_profile']),candidate(q[1]['actor_profile'])
        self.assertEqual(a,b);self.assertEqual(a['detail'],'high')
        self.assertIn(a['outfit'],{'male_casualsuit01','male_casualsuit03','male_casualsuit05'})
        self.assertNotIn('textured_lead',build(s,3)[2])
        with self.assertRaises(ValueError):candidate({**q[0]['actor_profile'],'role':'background-00'})
    def test_dunes_are_explicit_generic_empty_illustration(self):
        from plan_lab_job import build
        q,t,m=build('Shaam ka khaali registan aur ret ke teele.')
        self.assertEqual(m['routes'],['dune']);self.assertIsNone(q[0]['actor_profile'])
        self.assertTrue(q[0]['dune_illustration'])
        for text in ('Shaam ka khaali Sahara registan aur ret ke teele.',
                     'Shaam ka khaali registan aur ret ke teele par insaan.',
                     'Subah ka khaali registan aur ret ke teele.',
                     'Shaam ka khaali registan aur ret ke teele par oont.'):
            with self.assertRaises(ValueError):build(text)
    def test_dune_native_shard_seed_clock_clearance(self):
        from shard_contract import ranges,validate_manifests
        q=plan('Shaam ka khaali registan aur ret ke teele.')[0];q['frames']=4;shots=[q]
        m=[]
        for a in ranges(shots,2):
            a.update(status='shard_rendered_lab',frames=2,size=[1080,1920],fps=30,backend='mixed',shots=[dict(shot=0,global_start=a['start'],global_end=a['end'],world_offset=0,world_frame_start=a['start'],world_frame_end=a['end'],route='dune',actor=None,duneSeed=q['layout'],dune_clearance=24,dune_time=(a['end']-1)/30,dune_triangles=387200)])
            m.append(a)
        self.assertEqual(validate_manifests(shots,m),m)
        m[1]['shots'][0]['dune_clearance']=0
        with self.assertRaises(ValueError):validate_manifests(shots,m)

    def test_run_gait_track_preserves_world_and_fails_closed(self):
        from plan_lab_job import build
        from scene_route import validate_plan_routes,route_world_key
        s='Subah aadmi jungle mein chalta hai. | Woh jungle mein daudta hai. | Woh jungle mein paidal chalta hai.'
        q,t,m=build(s,3,textured_lead=True)
        self.assertEqual(m['routes'],['grounded']*3)
        self.assertEqual(len({route_world_key(x) for x in q}),1)
        self.assertEqual(len({x['actor_profile']['id'] for x in q}),1)
        track=[dict(start=0,end=3,gait='walk'),dict(start=3,end=6,gait='run'),dict(start=6,end=9,gait='walk')]
        self.assertTrue(all(x['gait_track']==track for x in q))
        q[1]['gait_track']=[dict(start=0,end=3,gait='run')]
        with self.assertRaises(ValueError):validate_plan_routes(q,'mixed')
        for text in ('Subah aadmi jungle ki bheed mein daudta hai.','Subah aadmi shehar mein bhaagta hai.','Subah 17 saal ki ladki jungle mein daudti hai.'):
            with self.assertRaises(ValueError):build(text,3)
        self.assertNotIn('gait',build('Subah aadmi jungle mein daud nahi raha hai.',3)[0][0])

    def test_run_shard_requires_gait_evidence(self):
        from plan_lab_job import build
        from shard_contract import ranges,validate_manifests
        q,_,_=build('Subah aadmi jungle mein daudta hai.',3)
        a=ranges(q,3)[0];a.update(status='shard_rendered_lab',frames=3,size=[1080,1920],fps=30,backend='mixed',shots=[dict(shot=0,global_start=0,global_end=3,world_offset=0,world_frame_start=0,world_frame_end=3,route='grounded',actor=q[0]['actor_profile']['id'],modelSha256='a'*64,gait='run',gait_speed_start=0.,gait_speed_end=.2,gait_speed_max=.2,gait_min_sole_gap=-.009,gait_max_trail_offset=.003,gait_flight_frames=0)])
        self.assertEqual(q[0].get('gait_camera_version'),'clearance-v1')
        with self.assertRaises(ValueError):validate_manifests(q,[a])
        a['shots'][0].update(gait_visibility_samples=[dict(world_frame=i,visiblePixels=100,actorPixels=100,ratio=1) for i in range(3)],gait_min_visibility=1)
        self.assertEqual(validate_manifests(q,[a]),[a])
        a['shots'][0]['gait_visibility_samples'][1].update(visiblePixels=45,ratio=.45)
        with self.assertRaises(ValueError):validate_manifests(q,[a])
        a['shots'][0]['gait_visibility_samples'][1].update(visiblePixels=100,ratio=1)
        a['shots'][0]['gait_min_sole_gap']=-.021
        with self.assertRaises(ValueError):validate_manifests(q,[a])
        a['shots'][0]['gait_min_sole_gap']=-.009;a['shots'][0]['gait']='walk'
        with self.assertRaises(ValueError):validate_manifests(q,[a])

    def test_textured_forest_is_only_opted_in_on_solo_forest(self):
        from plan_lab_job import build
        from scene_route import validate_plan_routes
        s='Subah aadmi jungle mein chalta hai. | Aadmi jungle ki bheed mein paidal chalta hai. | Shaam ka khaali registan aur ret ke teele.'
        q,t,m=build(s,3,textured_lead=True,textured_forest=True)
        self.assertEqual(m['routes'],['grounded','crowd','dune'])
        self.assertTrue(q[0]['tevy_forest'] and t[0]['tevy'])
        self.assertNotIn('tevy_forest',q[1]);self.assertNotIn('tevy_forest',q[2])
        self.assertNotIn('tevy_forest',build(s,3)[0][0])
        q[1]['tevy_forest']=True
        with self.assertRaises(ValueError):validate_plan_routes(q,'mixed')

    def test_historical_town_is_narrow_illustrative_route(self):
        from plan_lab_job import build
        q,t,m=build('Subah kalpanik khaali madhyakaleen shehar ki gali.',3)
        self.assertEqual(m['routes'],['historical'])
        self.assertTrue(q[0]['historical_town']);self.assertIsNone(q[0]['actor_profile'])
        self.assertTrue(t[0]['tevy']);self.assertEqual(t[0]['route'],'historical')
        for text in ('Subah asli madhyakaleen shehar ki gali.','Subah kalpanik madhyakaleen shehar ki bheed bhari gali.','Subah kalpanik khaali madhyakaleen shehar ki gali mein aadmi.','Raat ko kalpanik khaali madhyakaleen shehar ki gali.','Subah kalpanik khaali modern shehar ki gali.'):
            with self.assertRaises(ValueError):build(text,3)

    def test_historical_shard_requires_actual_contact_evidence(self):
        from plan_lab_job import build
        from shard_contract import ranges,validate_manifests
        q,_,_=build('Subah kalpanik khaali madhyakaleen shehar ki gali.',3)
        a=ranges(q,3)[0];a.update(status='shard_rendered_lab',frames=3,size=[1080,1920],fps=30,backend='mixed',shots=[dict(shot=0,global_start=0,global_end=3,world_offset=0,world_frame_start=0,world_frame_end=3,route='historical',actor=None,townSeed=q[0]['layout'],town_houses=8,town_props=4,town_footprints=32,town_door_error_m=.001,town_house_gap_m=2.,town_door_clearance_m=3.4,town_barrel_error_m=.01,town_time=2/30,fictional=True)])
        self.assertEqual(validate_manifests(q,[a]),[a])
        a['shots'][0]['town_house_gap_m']=0
        with self.assertRaises(ValueError):validate_manifests(q,[a])

    def test_moss_forest_preserves_single_world_and_requires_explicit_material(self):
        from plan_lab_job import build
        from scene_route import validate_plan_routes
        s='Subah aadmi kaai wale jungle mein chalta hai. | Woh jungle mein daudta hai. | Woh jungle mein paidal chalta hai.'
        q,t,m=build(s,3,textured_lead=True,textured_forest=True)
        self.assertTrue(all(x.get('moss_forest') is True for x in q))
        self.assertTrue(all(x['tevy'] for x in t))
        self.assertFalse(any(x.get('moss_forest') for x in build(s,3,textured_lead=True,textured_forest=False)[0]))
        self.assertFalse(any(x.get('moss_forest') for x in build('Subah aadmi jungle mein daudta hai.',3,textured_lead=True,textured_forest=True)[0]))
        q[0]['tevy_forest']=False
        with self.assertRaises(ValueError):validate_plan_routes(q,'mixed')
