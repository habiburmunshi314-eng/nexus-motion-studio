import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'three'))
from plan_lab_job import build
from scene_route import resolve_route,route_world_key
from ocean_contract import pose,render_row,verify_row,SHA
class OceanTests(unittest.TestCase):
    def test_plain_script_selects_actual_boat(self):
        q,_,m=build('Subah shaant samundar mein fishing boat chalti hai.')
        self.assertEqual(m['routes'],['ocean']);self.assertIsNone(q[0]['actor_profile'])
        self.assertFalse(m['needs_cast'])
        for d in [{'wet':True},{'parked':True},{'light':'night'},{'action':'sink'},{'actor_profile':{'id':'x'}}]:
            with self.assertRaises(ValueError):resolve_route({**q[0],**d},'mixed')
    def test_no_false_sinking_or_people(self):
        for t in ['A fishing boat sinks in a calm sea in daylight.','A fisherman sails a fishing boat on a calm sea in daylight.','A fishing boat sails on a calm sea in the rain in daylight.']:
            with self.assertRaises(ValueError):build(t)
    def test_surface_evidence_fail_closed(self):
        m={'boatSha':SHA,'wave_count':12,'significantHeight':1.3,'vertices':12345,'world':'w'}
        p={'frame':30,'z':1.6,'bodyY':.1,'target':.15,'heaveError':.05,'normal':[0,1,0],'support':[.1,.1,.2,.2]}
        row={'frame':30,'sha':SHA,'seed':15,'world':'w','meshErrors':[0.002]*4,'vertices':12345,'heave':.1,'physical':p}
        x=render_row({'layout':15},30,row,m);self.assertEqual(x['pose'],pose(p));verify_row(x,30)
        with self.assertRaises(ValueError):render_row({'layout':15},30,{**row,'meshErrors':[0,0,0,.15]},m)
if __name__=='__main__':unittest.main()
