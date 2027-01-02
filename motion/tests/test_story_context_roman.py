"""Roman Hinglish actor context keeps exact original captions, not translations."""
import copy,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'three'))
from plan_lab_job import build
from scene_route import validate_plan_routes
from script_preflight import preflight

MALE='Din mein sookhe jungle mein ek aadmi raaste par chalta hai.'
FEMALE='Din mein sookhe jungle mein ek mahila raaste par chalti hai.'

class RomanStory(unittest.TestCase):
    def test_exact_original_roman_chain_keeps_same_actor(self):
        cases=[(MALE+' Woh haath hilata hai. Phir woh kursi par baithta hai.','male','rocketbox_sit'),
               (FEMALE+' Wo haath hilati hai. Phir woh baat karte hue haath se ishara karti hai.','female','rocketbox')]
        for raw,sex,last in cases:
            with self.subTest(sex=sex):
                p,_,m=build(raw,semantic_context=True)
                self.assertEqual(' '.join(x['text'] for x in p),raw)
                self.assertEqual(len({x['rocketbox_asset'] for x in p}),1)
                self.assertEqual(len({x['actor_profile']['id'] for x in p}),1)
                self.assertEqual(len({x['layout'] for x in p}),1)
                self.assertEqual(m['routes'][-1],last)
                self.assertEqual(p[-1]['context_binding']['sex'],sex)
                self.assertEqual(validate_plan_routes(p,'mixed'),m['routes'])
                self.assertEqual(preflight(raw,semantic_context=True)['status'],'plan_valid_not_rendered')

    def test_conflicting_or_unverified_roman_actions_hold(self):
        for raw in ['Woh haath hilata hai.',MALE+' Woh haath hilati hai.',
                    FEMALE+' Woh haath hilata hai.',MALE+' Woh pahad par chalta hai.',
                    MALE+' Woh haath nahi hilata hai.',MALE+' Phir wo kursi par baithta hai. Woh raaste par chalta hai.',
                    FEMALE+' Woh kursi par baithti hai.',MALE+' Usne haath hilaya.',
                    MALE+' A new mountain valley appears. Phir woh haath hilata hai.',
                    MALE+' Woh baarish mein haath hilata hai.']:
            with self.subTest(raw=raw),self.assertRaises(ValueError):build(raw,semantic_context=True)

    def test_roman_actor_marker_tampering_rejected(self):
        p,_,_=build(MALE+' Woh haath hilata hai.',semantic_context=True)
        x=copy.deepcopy(p);x[-1]['text']='Woh haath hilati hai.'
        with self.assertRaises(ValueError):validate_plan_routes(x,'mixed')
        x=copy.deepcopy(p);x[-1]['context_binding']['sex']='female'
        with self.assertRaises(ValueError):validate_plan_routes(x,'mixed')

    def test_original_exact_roman_default_unchanged(self):
        for raw in (MALE,FEMALE):
            p,_,m=build(raw);q,_,n=build(raw,semantic_context=False)
            self.assertEqual((p,m),(q,n))
            self.assertTrue(all('context_binding' not in x for x in p))

if __name__=='__main__':unittest.main()
