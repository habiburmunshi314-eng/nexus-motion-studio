import json,unittest
from pathlib import Path
from candidate import build,SCRIPT,REQ,PRIOR
ROOT=Path('../../nexus_motion_quality/motion/three').resolve()
class T(unittest.TestCase):
 def test_distinct_third_source(self):
  p=build(root=ROOT,opt_in=True);self.assertEqual(p,json.loads(Path('proposal.json').read_text()));s=p['source_binding']['source_identity'];self.assertEqual(s['source_asset'],'Male_Adult_12');self.assertNotIn(s['model_sha256'],[x['model_sha256']for x in PRIOR]);self.assertEqual(p['original_compiled']['total_ticks'],120);self.assertEqual(p['proposed_compiled']['worlds']['alpine']['seed'],1001454887)
 def test_hold_optin(self):
  with self.assertRaises(ValueError):build(root=ROOT)
 def test_hold_unrecognized_or_explicit_movement(self):
  for s in (SCRIPT.replace('modern','ancient'),SCRIPT.replace('2 seconds','2 metres'),SCRIPT.replace('walks forward','turns left')):
   with self.assertRaises(ValueError):build(script=s,root=ROOT,opt_in=True)
 def test_hold_identity_substitution(self):
  for q in ({**REQ,'source_asset':'Male_Adult_01'},{**REQ,'source_asset':'Female_Adult_01','sex':'female'},{**REQ,'appearance_policy':'exact_intent'}):
   with self.assertRaises(ValueError):build(req=q,root=ROOT,opt_in=True)
 def test_actual_source_pose_independent(self):
  r=json.loads(Path('actual_mountain_pose_receipt.json.txt').read_text());self.assertEqual(r['failures'],[]);self.assertEqual(r['source']['model'],'4fe5f281d0f15e50760e149c2526778a5a6b8a5f1633a381adf212d6e5b82aab');self.assertEqual(r['ticks'],121);self.assertEqual(r['rasterCount'],0);self.assertEqual(r['metrics']['totalSoleSamples'],48400)
if __name__=='__main__':unittest.main()
