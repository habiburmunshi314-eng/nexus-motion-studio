import unittest,copy
from pathlib import Path
from script_walk_speed_proposal import propose_source_speed,validate_source_speed
ROOT=Path(__file__).resolve().parents[1]
S='In a wide modern woodland called cedar, Arin walks forward for 2 seconds. Arin walks forward for 2 seconds.'
R={'appearance_policy':'source_native_identity_only','sex':'any','wardrobe':'modern_neutral','source_asset':'Male_Adult_01'}
class Proposal(unittest.TestCase):
 def test_exact_source_clock(self):
  p=propose_source_speed(S,R,root=ROOT,opt_in=True)
  a,b=p['original_compiled'],p['proposed_compiled']
  self.assertEqual(a['total_ticks'],120);self.assertEqual(b['total_ticks'],120)
  self.assertEqual([s['caption'] for s in a['shots']],[s['caption'] for s in b['shots']])
  self.assertEqual(a['shots'][-1]['cast'][0]['actions'][0]['end']['xz_m'],[0,4.6])
  self.assertEqual(b['shots'][-1]['cast'][0]['actions'][0]['end']['xz_m'],[0,4.048])
  self.assertEqual(b['shots'][0]['cast'][0]['actions'][0]['end'],b['shots'][1]['cast'][0]['actions'][0]['start'])
  self.assertFalse(p['render_authorized']);self.assertTrue(validate_source_speed(S,R,p,root=ROOT,opt_in=True))
 def test_held_inputs(self):
  with self.assertRaises(ValueError):propose_source_speed(S,R,root=ROOT)
  for s in ['In a wide modern woodland, Arin walks forward 2 meters.','In a wide modern woodland, Arin walks forward at 2 meters per second.','In a wide modern woodland, Arin waits.','In a wide modern woodland, Arin turns left.']:
   with self.subTest(s=s),self.assertRaises(ValueError):propose_source_speed(s,R,root=ROOT,opt_in=True)
 def test_tamper(self):
  p=propose_source_speed(S,R,root=ROOT,opt_in=True)
  for k in ['original_compiled','proposed_compiled','source_binding']:
   q=copy.deepcopy(p);q[k]=None
   with self.assertRaises(ValueError):validate_source_speed(S,R,q,root=ROOT,opt_in=True)
if __name__=='__main__':unittest.main()
