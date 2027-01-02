import unittest,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'three'))
from woodland_continuity_contract import VERSION,verify_woodland_continuity
# Actual native walk screenshot evidence, seed 671492.
M=dict(version=VERSION,seed=671492,sourceCount=7,actualRoots=172,existingRoots=140,farRoots=32,deepTrailRoots=18,types={'rowan:2':34,'grey-alder:2':58,'hazel-shrub:1':12,'hazel-shrub:2':27,'heather-clump:1':19,'heather-clump:2':10,'grey-alder:1':12},botanicalTriangles=375458,ridgeVertices=4163,ridgeTriangles=7920,groundRayCount=172,rootError=3.552713678800501e-15,minLaneExtentClear=-1.5028418598329178,minLowLaneClear=.6220560263284838,minOriginExtentClear=6.757761741619967,originalTerrainBefore='57dd7ca2',originalTerrainAfter='57dd7ca2',noCastShadow=True,localGroups=72,layoutHash='e2427d42')
class ContinuityWoodlandTests(unittest.TestCase):
 def test_actual_evidence_and_tampering(self):
  self.assertTrue(verify_woodland_continuity(671492,M))
  for edit in ({'rootError':1},{'sourceCount':6},{'minLowLaneClear':.1},{'minOriginExtentClear':1},{'originalTerrainAfter':'deadbeef'},{'noCastShadow':False},{'botanicalTriangles':1},{'farRoots':2}):
   with self.assertRaises(ValueError):verify_woodland_continuity(671492,{**M,**edit})
 def test_wrong_seed(self):
  with self.assertRaises(ValueError):verify_woodland_continuity(1732887418,M)
if __name__=='__main__':unittest.main()
