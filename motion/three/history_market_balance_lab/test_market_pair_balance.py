import unittest
from market_pair_balance import exact_fixture,solve_route
class Tests(unittest.TestCase):
 def test_opt_in(self):
  with self.assertRaises(ValueError):solve_route({},[])
 def test_exact_original_failed_seed_no_gate_relaxation(self):
  p=exact_fixture();self.assertEqual(p['status'],'PASS_DATA_DENSITY');self.assertEqual(p['seed'],3338370601)
  self.assertEqual(p['added_buildings'],5);self.assertEqual(p['pair_candidates'],462)
  self.assertGreaterEqual(p['after']['frontage_ratio'],.60);self.assertLessEqual(p['after']['frontage_ratio'],.85)
  self.assertGreaterEqual(p['after']['qualifying_buildings'],5)
  self.assertTrue(all(s['coverage']>=.48 for s in p['after']['segments'] if s['length_m']>=4))
  self.assertTrue(p['visual_hold'])
if __name__=='__main__':unittest.main()
