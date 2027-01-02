import unittest,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'three'))
from quality_render import route_url
from plan_lab_job import build
class RoutePagesTests(unittest.TestCase):
 def test_non_market_route_never_reads_market_fields(self):
  for script,expected in [
    ('Subah sookhe jungle mein ek aadmi haath hilata hai.','rocketbox_route.html'),
    ('Subah sookhe jungle mein ek aadmi cup se peeta hai.','rocketbox_route.html'),
    ('Subah pahaadi ghati mein bhaap ki train chalti hai.','steam_rail_scene.html?seed='),
    ('Subah pahaadi samundari tat par regional turboprop udta hai.','turboprop_scene.html?seed='),
    ('Subah dhund bhara pahaadi jangal ka nazara hai.','quality.html'),
    ('Subah shaant samundar mein fishing boat chalti hai.','ocean_scene.html?seed='),
  ]:
   p,_,m=build(script,smoke_frames=1);self.assertNotIn('market_cloth_roles',p[0]);self.assertTrue(route_url(p[0],m['routes'][0]).startswith(expected))
 def test_market_roles_are_route_local_and_required(self):
  p,_,m=build('Imagined empty medieval market awnings sway in daylight.',smoke_frames=1)
  self.assertIn('roles=awning',route_url(p[0],m['routes'][0]))
  q={k:v for k,v in p[0].items() if k!='market_cloth_roles'}
  with self.assertRaises(KeyError):route_url(q,'market_cloth')
  with self.assertRaises(ValueError):route_url(q,'unverified')
if __name__=='__main__':unittest.main()
