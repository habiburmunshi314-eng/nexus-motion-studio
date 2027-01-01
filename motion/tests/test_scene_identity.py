import unittest
from planner import plan
from scene_identity import population

class SceneIdentityTests(unittest.TestCase):
    def test_same_script_keeps_same_identity(self):
        script='[walk] Ek aadmi jungle mein chal raha tha. | [walk] Woh gaon mein chala. | [walk] Woh shehar mein chala.'
        actors=[s['actor_profile'] for s in plan(script)]
        self.assertTrue(all(a is not None for a in actors))
        self.assertTrue(all(a==actors[0] for a in actors))
        self.assertEqual(plan(script),plan(script))

    def test_five_scripts_distinct(self):
        samples=['Ek aadmi jungle mein chala.', 'Ek ladki barf mein chali.', 'Ek aadmi registan mein chala.', 'Ek woman gaon mein chali.', 'Ek aadmi pahad mein chala.']
        looks=[plan('[walk] '+s)[0]['actor_profile'] for s in samples]
        self.assertEqual(len({a['id'] for a in looks}),5)
        self.assertEqual(len({(a['seed'],a['height_m'],a['shirt'],a['hair_style']) for a in looks}),5)

    def test_appropriate_crowds(self):
        self.assertEqual(population('Akeli ladki jungle mein','forest'),0)
        self.assertEqual(population('Empty city street','city'),0)
        self.assertGreater(population('Bheed se bhara bazaar','city'),population('Shehar ki sadak','city'))
        self.assertEqual(population('Pahar aur jungle','forest'),0)
        self.assertEqual(plan('[satellite] Orbital satellite.')[0]['actor_profile'],None)

    def test_explicit_height(self):
        self.assertEqual(plan('[walk] 106 cm lamba insaan jungle mein chala.')[0]['actor_profile']['height_m'],1.06)

if __name__=='__main__':unittest.main()
