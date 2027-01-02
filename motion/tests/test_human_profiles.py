from pathlib import Path
import sys, unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'three'))
from scene_identity import _profile
from human_profiles import from_profile, apply_face_variation
class HumanProfileTest(unittest.TestCase):
    def test_cast_stable_and_distinct(self):
        scripts=['Aadmi jungle mein chalta hai','Ladki bus par baithti hai','Aadmi raaste par khada hai','Mahila bazaar mein paidal chalti hai','Aadmi office mein jaata hai']
        configs=[from_profile(_profile(s)) for s in scripts]
        self.assertEqual(len({c['name'] for c in configs}),5)
        for s,c in zip(scripts,configs):
            self.assertEqual(c,from_profile(_profile(s)))
            self.assertEqual(c['outfit'],'none')
            self.assertIn(c['top'],('techwear_jacket','fatigue_shirt','uniform_shirt_long'))
            self.assertNotEqual(c['bottom'],'none')
            self.assertEqual(c['weapon'],'none')
            self.assertTrue(c['underwear'])
            self.assertFalse(c['animations'])
            self.assertTrue(c['shoes'])
            self.assertFalse(c['accessories'])
    def test_face_variation_catalog_only(self):
        catalog={'sliders':[{'category':'Face','sliders':[{'id':'face'+str(i),'bipolar':bool(i%2)} for i in range(16)]},{'category':'Body','sliders':[{'id':'unallowed','bipolar':True}]}]}
        p=from_profile(_profile('Aadmi jungle mein chalta hai'))
        a=apply_face_variation(p,catalog)
        self.assertEqual(a,apply_face_variation(p,catalog))
        self.assertEqual(len(a['modifiers']),12)
        self.assertFalse('unallowed' in a['modifiers'])
        self.assertTrue(all(-.4<=x<=.4 for x in a['modifiers'].values()))
    def test_reject_unsupported(self):
        p=_profile('Aadmi jungle mein chalta hai')
        with self.assertRaises(ValueError):from_profile({**p,'age':17})
        with self.assertRaises(ValueError):from_profile({**p,'wardrobe':'historical'})
        with self.assertRaises(ValueError):from_profile({**p,'id':'../../outside'})
if __name__=='__main__':unittest.main()
