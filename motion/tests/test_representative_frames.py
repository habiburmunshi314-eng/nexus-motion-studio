import copy,unittest
from three.representative_frames import schedule
from three.script_preflight import build

class RepresentativeTests(unittest.TestCase):
    def test_full_clock_and_worlds(self):
        p,_,m=build('Subah shaant samundari tat par car ferry chalti hai.\nA fictional old stone fort courtyard in daylight.')
        before=copy.deepcopy((p,m))
        r=schedule(p,m,12)
        self.assertEqual((p,m),before)
        self.assertEqual(r['plan_id'],m['plan_id'])
        self.assertEqual(r['sample_count'],12)
        self.assertEqual(r['worlds_covered'],2)
        self.assertTrue(r['physics_ticks_not_validated'])
        self.assertFalse(r['concatenate_samples'])
        self.assertEqual({x['route'] for x in r['samples']},{'civilian_ferry','historical_fort'})
        self.assertEqual(r['samples'][0]['frame'],0)
        self.assertEqual(r['samples'][-1]['frame'],m['frames']-1)
        self.assertEqual(r,schedule(p,m,12))
    def test_actual_action_span_not_first_frames(self):
        p,_,m=build('Subah sookhe jungle mein ek aadmi jhukta hai, phir seedha khada hota hai, phir uchhalta hai.',textured_lead=True,textured_forest=True)
        r=schedule(p,m,10)
        self.assertEqual(r['full_frames'],205)
        self.assertEqual(r['samples'][-1]['frame'],204)
        self.assertEqual({x['shot'] for x in r['samples']},{0,1,2})
    def test_reject_smoke_or_wrong_budget(self):
        p,_,m=build('A snowy mountain panorama in daylight.',smoke_frames=1)
        with self.assertRaises(ValueError):schedule(p,m,12)
        p,_,m=build('A snowy mountain panorama in daylight.')
        with self.assertRaises(ValueError):schedule(p,m,16)
        with self.assertRaises(ValueError):schedule(p,{**m,'frames':-1},12)
if __name__=='__main__':unittest.main()
