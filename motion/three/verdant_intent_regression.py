"""Bounded exact highland grammar regression, no render."""
import unittest,hashlib,json
from motion.three.script_to_scene_intent import script_to_intent
class VerdantIntent(unittest.TestCase):
 def test_exact_fixture(self):
  s='In a wide modern tropical highland valley called verdant, Soren walks forward for 2 seconds. Soren walks forward for 2 seconds.'
  p=script_to_intent(s);w=p['compiled']['worlds']['verdant'];self.assertEqual((w['seed'],w['biome'],w['relief_m'],w['vegetation_cover']),(2098952104,'tropical_forest',260,.83));self.assertFalse(p['native_render_authorized']);self.assertEqual(hashlib.sha256((json.dumps(p,indent=2)+'\n').encode()).hexdigest(),'53c82a1b34e1ee79cc13dc71ff13bdd6676e9f6794b70fdf724e67d5833b826e')
 def test_plain_jungle_unchanged(self):
  p=script_to_intent('In a wide modern tropical forest called kapok, Mira walks forward for 2 seconds. Mira walks forward for 2 seconds.');self.assertEqual(p['compiled']['worlds']['kapok']['relief_m'],36);self.assertEqual(p['compiled']['worlds']['kapok']['vegetation_cover'],.89)
 def test_unknown_phrase_holds(self):
  with self.assertRaises(ValueError):script_to_intent('In a wide modern highland cloudy valley called bad, Soren walks forward for 2 seconds.')
if __name__=='__main__':unittest.main()
