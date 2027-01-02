import unittest
from pathlib import Path
import sys
MOTION=Path(__file__).resolve().parents[1]
if (MOTION/"three").is_dir():sys.path[:0]=[str(MOTION/"three"),str(MOTION)]
from windmill_selector import windmill_requested,windmill_fields,windmill_eligible
class Selection(unittest.TestCase):
    def test_accept(self):
        for text in ['Old windmill turns in mountain meadow in daylight.','Purani pawan chakki pahaadi maidan mein subah ghoomti hai.']:
            self.assertTrue(windmill_requested(text));f=windmill_fields(text,group=0);self.assertTrue(windmill_eligible({**f,'location':'mountain','layout':5,'crowd_count':0,'camera':'push','frames':120,'action':'default','light':'day'}))
    def test_reject(self):
        for t in ['Modern wind turbine spins over a mountain meadow in daylight.',
                  'Old windmill turns in a mountain meadow at night.',
                  'Old windmill turns in meadow in daylight.',
                  'Old windmill sails do not turn in a mountain meadow in daylight.',
                  'Old windmill turns in a mountain meadow in daylight with people.',
                  'Old windmill turns in mountain meadow in daylight storm.',
                  'Old windmill turns in mountain meadow in daylight, Netherlands.',
                  'Old windmill stands still in mountain meadow in daylight.']:
            self.assertFalse(windmill_requested(t),t)
        with self.assertRaises(ValueError):windmill_fields('Old windmill turns in mountain meadow in daylight.',wet=True)
if __name__=='__main__':unittest.main()
