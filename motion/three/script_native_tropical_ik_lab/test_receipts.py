import json,hashlib,unittest
from pathlib import Path
def read(n):return json.loads(Path(n).read_text())
class Tests(unittest.TestCase):
 def test_original_hold_immutable(self):
  p=Path('original_pose_hold.json.txt')
  self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(),'0f812d2cf53e72d2151c5db92ebaffbc3e737c3078b0f92aa04077be37741bf3')
  self.assertEqual(read(p)['status'],'HOLD_actual_walk_pose')
 def test_exact_skin_contact_improved(self):
  a=read('original_pose_hold.json.txt');b=read('corrected_pose_receipt.json.txt')
  self.assertEqual(a['limits'],b['limits'])
  self.assertEqual(a['source'],b['source'])
  self.assertEqual(a['curveProposal'],b['curveProposal'])
  self.assertEqual(a['terrain'],b['terrain'])
  self.assertEqual(b['failures'],[])
  self.assertLessEqual(b['metrics']['maxSlip'],.022)
  self.assertEqual(b['metrics']['totalSoleSamples'],41745)
  self.assertEqual(b['rasterCount'],0)
 def test_exact_bounded_pose_and_root_preservation(self):
  a=read('original_pose_hold.json.txt');b=read('corrected_pose_receipt.json.txt')
  self.assertEqual([x['tick']for x,y in zip(a['rows'],b['rows'])if x!=y],[101,102,103])
  self.assertEqual([x['hip']for x in a['rows']],[x['hip']for x in b['rows']])
  self.assertEqual([x['rootY']for x in a['rows']],[x['rootY']for x in b['rows']])
  c=b['correction'];self.assertEqual(c['poseViolations'],[]);self.assertEqual(c['metrics']['maxNonChainBoneChange'],0)
  self.assertLessEqual(c['metrics']['maxBoneLengthChange'],1e-7);self.assertLessEqual(c['metrics']['maxActualAnkleMove'],.0011)
 def test_corrected_tracking_camera_gate(self):
  c=read('corrected_tracking_receipt.json.txt')
  self.assertEqual(c['status'],'actual_bounded_tracking_camera_geometry_pass')
  self.assertEqual(c['failedTicks'],[]);self.assertEqual(len(c['actualBoxes']),121)
  self.assertFalse(c['renderAuthorized']);self.assertEqual(c['rasterCount'],0)
  self.assertGreaterEqual(c['metrics']['minMargin'],.10)
 def test_exact_pinned_ik_source(self):
  for name,h in [('TwoBoneIK.ts','138b2c828bbdfde068b2c036405086f07811d60f66ccff3672a00818cadb987b'),('pose.ts','b5f965fa4164faa43327ebdeb674ca4d75dda3235a9125eb760590c11bb34e30'),('LICENSE','bd50c5c224350d10f66415aae40f62cadf80ee8006aac7ddea16869d6898d2af')]:
   self.assertEqual(hashlib.sha256(Path(name).read_bytes()).hexdigest(),h)
if __name__=='__main__':unittest.main()
