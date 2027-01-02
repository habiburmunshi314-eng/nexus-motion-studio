import sys,unittest,json
from pathlib import Path
P=Path(__file__).resolve().parents[1]/'three';sys.path[:0]=[str(P),str(P.parent)]
from plan_lab_job import build
from rocketbox_backdrop_contract import VERSION,validate_tag,verify_meta
from rocketbox_contract import eligible
class TestBackdrop(unittest.TestCase):
 def test_only_wave_phone(self):
  for s in ('Subah sookhe jungle mein ek aadmi haath hilata hai.','Subah sookhe jungle mein ek mahila phone kaan se lagakar khadi hai.'):
   q=build(s,1)[0];self.assertTrue(all(x.get('rocketbox_background_depth')==VERSION and eligible(x) for x in q))
  for s in ('In a dry forest in daylight, an adult woman walks along a trail.','In a dry forest in daylight, an adult woman sips from a cup.','In a dry forest in daylight, an adult woman is seated on a chair.'):
   q=build(s)[0];self.assertTrue(all('rocketbox_background_depth' not in x for x in q))
 def test_missing_and_forged(self):
  q=build('Subah sookhe jungle mein ek aadmi haath hilata hai.',1)[0][0]
  for k,v in [('rocketbox_clip','drink'),('parked',False),('wet',True),('crowd_count',4)]:
   with self.assertRaises(ValueError):validate_tag({**q,k:v})
  with self.assertRaises(ValueError):verify_meta(q,{})
  with self.assertRaises(ValueError):verify_meta(q,{'backgroundDepth':VERSION})
if __name__=='__main__':unittest.main()
