import unittest
from planner import plan
class PlanningTests(unittest.TestCase):
    def test_hinglish_walking_and_location(self):
        shots=plan('Ek ladki ghane jungle mein chalti hai. | Woh paidal pahaad ki taraf chal rahi hai.')
        self.assertTrue(all(q['actor_profile'] for q in shots),shots)
        self.assertTrue(all(q['scene']=='walk' for q in shots),shots)
        self.assertEqual(shots[0]['actor_profile']['id'],shots[-1]['actor_profile']['id'])
        self.assertEqual(shots[-1]['location'],'mountain')
    def test_market_crowd_and_isolation(self):
        crowded=plan('Ek aadmi busy market mein paidal chalta hai.')[0]
        self.assertEqual(crowded['location'],'city')
        self.assertGreaterEqual(crowded['crowd_count'],14)
        isolated=plan('Ek aadmi akela jungle mein paidal chalta hai.')[0]
        self.assertEqual(isolated['crowd_count'],0)
