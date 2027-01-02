"""Immutable source-only MIT fir core: verify exact transformed pins."""
import unittest,json,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]/'three'/'vendor'/'vegetation-fir'
SHA=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
class FirSourcePins(unittest.TestCase):
 def test_exact_vendored_sources(self):
  self.assertEqual(SHA(ROOT/'manifest.json'),'fb28504c254f4188310eb0af1bbef598e591cd43374923cce849790fa717e12b')
  m=json.loads((ROOT/'manifest.json').read_text())
  self.assertEqual(m['commit'],'aade61cb2eec00aa8297df683ebe2cd10d085504')
  self.assertEqual(m['license'],'MIT')
  self.assertEqual(SHA(ROOT/'LICENSE'),'810016299aa7b64e4514f89b7bdff65f7a46895716c7a75ff4d5c7b15f4685c0')
  self.assertEqual(len(m['files']),10)
  for row in m['files']:
   path=ROOT/row['output']
   self.assertTrue(path.is_file())
   self.assertEqual(SHA(path),row['outputSha256'])
if __name__=='__main__':unittest.main()
