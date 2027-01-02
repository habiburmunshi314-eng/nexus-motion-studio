import unittest,copy
from pathlib import Path
from script_locomotion_binding import build_locomotion_binding,validate_locomotion_binding
ROOT=Path(__file__).resolve().parents[1]
S='In a wide modern woodland called cedar, Arin walks forward for 2 seconds. Arin waits for 2 seconds. Arin walks forward for 2 seconds.'
REQ={'appearance_policy':'source_native_identity_only','sex':'any','wardrobe':'modern_neutral','source_asset':'Male_Adult_01'}
class Binding(unittest.TestCase):
 def test_clock_and_source(self):
  r=build_locomotion_binding(S,REQ,root=ROOT)
  self.assertEqual([(a['start_tick'],a['end_tick'])for a in r['actions']],[(0,60),(60,120),(120,180)])
  self.assertEqual(r['actions'][0]['end'],r['actions'][1]['start'])
  self.assertEqual(r['actions'][1]['end'],r['actions'][2]['start'])
  self.assertFalse(r['render_authorized'])
  self.assertIn('authored_speed_differs_from_verified_native_clip',r['actions'][0]['reasons'])
  self.assertIn('no_verified_generic_standing_idle_or_walk_stop_transition',r['actions'][1]['reasons'])
  self.assertTrue(validate_locomotion_binding(S,REQ,r,root=ROOT))
 def test_tamper(self):
  r=build_locomotion_binding(S,REQ,root=ROOT)
  for key in ('source_identity','actions','compiled'):
   q=copy.deepcopy(r);q[key]=None
   with self.assertRaises(ValueError):validate_locomotion_binding(S,REQ,q,root=ROOT)
 def test_reject_unsupported(self):
  for s in ('In a wide modern woodland, Arin turns left.','In a wide medieval woodland, Arin walks forward.','In a wide modern woodland beside a stream, Arin walks forward.','In a wide modern woodland, Arin walks forward for 10 seconds.','In a wide modern woodland called cedar, Arin walks forward. In a wide modern grassland called field, Arin walks forward.'):
   with self.subTest(s=s),self.assertRaises(ValueError):build_locomotion_binding(s,REQ,root=ROOT)
 def test_no_automatic_source_substitution(self):
  for req in (dict(REQ,source_asset='Male_Adult_04'),dict(REQ,appearance_policy='exact_intent')):
   with self.assertRaises(ValueError):build_locomotion_binding(S,req,root=ROOT)
if __name__=='__main__':unittest.main()
