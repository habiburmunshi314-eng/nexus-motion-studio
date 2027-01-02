import unittest
from three.script_preflight import preflight, MAX_DIAGNOSTICS
from three.plan_lab_job import build

class TestPreflight(unittest.TestCase):
    def test_exact_full_plan(self):
        script='Subah shaant samundari tat par car ferry chalti hai.\nA fictional old stone fort courtyard in daylight.'
        result=preflight(script)
        shots,tasks,m=build(script)
        self.assertEqual(result['status'],'plan_valid_not_rendered')
        self.assertEqual(result['plan_id'],m['plan_id'])
        self.assertEqual(result['frames'],sum(q['frames'] for q in shots))
        self.assertEqual(result['shards'],len(tasks))
        self.assertEqual(set(result['routes']),{'civilian_ferry','historical_fort'})
        self.assertTrue(result['quality_unknown'])
        reverse=preflight('A fictional old stone fort courtyard in daylight.\nSubah shaant samundari tat par car ferry chalti hai.')
        self.assertEqual(reverse['status'],'plan_valid_not_rendered')
        self.assertEqual(set(reverse['routes']),{'civilian_ferry','historical_fort'})
        fort_plan=build('A fictional old stone fort courtyard in daylight.',smoke_frames=1)[2]
        self.assertEqual(fort_plan['plan_id'],'090d4d72e5bac79b55a30e83b6f5bb407c500f61bdfc753988948497a38b977b')

    def test_no_silent_drop(self):
        secret='A car ferry docks on calm coastal waters in daylight.'
        result=preflight('A fictional old stone fort courtyard in daylight.\n'+secret)
        self.assertEqual(result['status'],'plan_rejected')
        self.assertEqual([r['status'] for r in result['lines']],['isolated_plan_valid','isolated_plan_rejected'])
        self.assertNotIn('plan_id',result)
        self.assertNotIn(secret,str(result))
    def test_bounded(self):
        result=preflight('\n'.join(['A car ferry docks on calm coastal waters in daylight.']*(MAX_DIAGNOSTICS+2)))
        self.assertEqual(len(result['lines']),MAX_DIAGNOSTICS)
        self.assertEqual(result['omitted_line_diagnostics'],2)
        self.assertEqual(preflight('x'*30001)['lines'],[])
    def test_actual_reserved_model_report(self):
        result=preflight('In a dry forest in daylight, an adult man waves.')
        self.assertEqual(result['status'],'plan_valid_not_rendered')
        self.assertEqual(len(result['actors']),1)
        self.assertTrue(next(iter(result['actors'].values()))['source_assets'][0].startswith('Male_Adult_'))
        self.assertEqual(sum(v['frames'] for v in result['routes'].values()),result['frames'])

if __name__=='__main__':unittest.main()
