import unittest
from three.ridge_overlook_lab.ridge_intent import bind_ridge_intent
from three.script_to_scene_intent import script_to_intent

S="In a wide modern tropical ridge overlook called sunridge, Eden walks forward for 2 seconds. Eden walks forward for 2 seconds."
class RidgeIntent(unittest.TestCase):
    def test_explicit_new_route(self):
        data=bind_ridge_intent(S,lab_only=True)
        w=data["compiled"]["worlds"]["sunridge"]
        self.assertEqual(w["relief_m"],260)
        self.assertEqual(w["vegetation_cover"],.83)
        self.assertEqual(data["compiled"]["shots"][0]["caption"],S.split(". ")[0]+".")
        self.assertEqual(data["compiled"]["total_ticks"],120)
        self.assertEqual(len(data["compiled"]["actors"]),1)
        self.assertFalse(data["render_authorized"])
        self.assertEqual(data,bind_ridge_intent(S,lab_only=True))
    def test_opt_in_and_no_guess(self):
        for s in [S.replace("ridge overlook","highland valley"),S.replace("modern","ancient"),S.replace("Eden walks forward for 2 seconds.","Eden jumps.",1),S+" In a wide modern grassland called field, Eden walks forward."]:
            with self.assertRaises(ValueError):bind_ridge_intent(s,lab_only=True)
        with self.assertRaises(ValueError):bind_ridge_intent(S)
    def test_original_never_changed(self):
        original=S.replace("ridge overlook","highland valley")
        self.assertEqual(script_to_intent(original)["compiled"]["worlds"]["sunridge"]["relief_m"],260)
        with self.assertRaises(ValueError):script_to_intent(S)
