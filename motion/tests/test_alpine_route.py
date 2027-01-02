import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'three'))
from plan_lab_job import build
from scene_route import resolve_route
from alpine_contract import VERSION,eligible,verify_alpine,verify_frame

class AlpineRouteTests(unittest.TestCase):
    def test_exact_ordinary_and_mixed_world(self):
        script='A snowy mountain panorama in daylight.'
        p,t,m=build(script,smoke_frames=1)
        self.assertEqual(m['routes'],['alpine_snow'])
        self.assertEqual(p[0]['layout'],3687508178)
        self.assertIsNone(p[0]['actor_profile'])
        self.assertTrue(eligible(p[0]))
        self.assertEqual(p[0]['alpine_fictional'],True)
        p,t,m=build('Subah shaant samundari tat par car ferry chalti hai.\n'+script,smoke_frames=1)
        self.assertEqual(m['routes'],['civilian_ferry','alpine_snow'])
        self.assertEqual([q['location'] for q in p],['sea','ice'])
    def test_no_named_event_or_unsupported_context(self):
        for s in ['A snowy Mount Everest panorama in daylight.','A snowy mountain panorama in daylight with a climber.','A snowy mountain panorama at night.','A snowy mountain avalanche in daylight.']:
            try: _,_,m=build(s,smoke_frames=1)
            except ValueError: continue
            self.assertNotIn('alpine_snow',m['routes'])
        p,_,_=build('A snowy mountain panorama in daylight.',smoke_frames=1)
        for edit in [{'wet':True},{'alpine_fictional':False},{'actor_profile':{}},{'location':'sea'}]:
            with self.assertRaises(ValueError):resolve_route({**p[0],**edit},'mixed')
    def test_geometry_contract_tamper(self):
        p,_,_=build('A snowy mountain panorama in daylight.',smoke_frames=1);q=p[0]
        m=dict(actor=None,version=VERSION,seed=q['layout'],grid=[310,264],vertices=81840,triangles=162534,peaks=13,minHeight=0,maxHeight=800,steepVertices=11000,snowVertices=53000)
        self.assertTrue(verify_alpine(q,m))
        with self.assertRaises(ValueError):verify_alpine(q,{**m,'triangles':1})
        r=dict(actor=None,alpineFrame=0,alpineVersion=VERSION,alpineSeed=q['layout'],triangles=162534,alpineCamera=dict(eye=[-75,195,180],target=[-9.75,165,-740],cameraGround=100,clearance=95))
        self.assertEqual(verify_frame(q,0,r)['frame'],0)
        r['alpineCamera']['eye'][1]=194
        with self.assertRaises(ValueError):verify_frame(q,0,r)
if __name__=='__main__':unittest.main()
