"""Real local planner and immutable context checks; no new render."""
import copy
from pathlib import Path
import sys
import unittest
HERE=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(HERE),str(HERE/'three')]
from plan_lab_job import build
from script_preflight import preflight
from scene_route import validate_plan_routes
from three.story_context import scoped_weather

MALE='In a dry forest in daylight, an adult man walks along the trail.'
FEMALE='In a dry forest in daylight, an adult woman walks along the trail.'
AIR='Subah pahaadi samundari tat par regional turboprop udta hai.'
NET='A wet fishing net beside a mountain forest in daylight.'
RAIN='Gentle rain falls on empty woodland path with puddles in overcast daylight.'
BUS='At dawn, a municipal bus drives along a quiet dry road.'

class ContextEngine(unittest.TestCase):
    def test_scoped_weather_portable_vs_environment(self):
        for previous,text,expected in [
            (False,'A wet fishing net beside a path',False),
            (False,'A wet shirt beside a path',False),
            (True,'A dry shirt beside a path',True),
            (False,'A wet fishing net in a storm',True),
            (False,'A wet forest path',True),
            (False,'Heavy rain falls',True),
            (True,'A new dry road under a clear sky',False),
            (True,'Rain stopped',False),
            (False,'A wet bag beside a wet road',True),
            (True,'A dry bag in the rain',True),
            (True,'Wet rock lies on the ground',True),
        ]:
            self.assertEqual(scoped_weather(previous,text),expected,(previous,text))
    def test_portable_wet_cue_does_not_poison_next_aircraft(self):
        p,_,m=build(NET+'\n'+AIR)
        self.assertEqual(m['routes'],['procedural','civilian_aircraft'])
        self.assertEqual([x['wet'] for x in p],[False,False])
        self.assertEqual(' '.join(q['text'] for q in p),NET+' '+AIR)
        # Generic environment only; this is not proof a fishing net is rendered.
        with self.assertRaisesRegex(ValueError,'dry daylight'):
            build('A wet forest path in daylight.\n'+AIR)
    def test_current_clear_dry_reset_before_alias_and_native_guards(self):
        from unittest.mock import patch
        with patch('three.rain_selector.VISUAL_APPROVED',True),patch('rain_selector.VISUAL_APPROVED',True):
            p,_,m=build(RAIN+'\n'+BUS,semantic_synonyms=True)
            self.assertEqual(set(m['routes']),{'rain_path','city_bus'})
            self.assertTrue(p[0]['wet']);self.assertFalse(p[-1]['wet'])
            with self.assertRaisesRegex(ValueError,'dry daylight'):
                build(RAIN+'\n'+AIR)
    def test_two_sexes_same_exact_model_and_original_caption(self):
        for seed,suffix,expected in [(MALE,'He waves hello.','male'),(FEMALE,'She waves hello.','female'),
                                     (MALE,'Then he sits down on a chair.','male')]:
            with self.subTest(seed=seed,suffix=suffix):
                raw=seed+' '+suffix
                p,_,m=build(raw,semantic_context=True)
                self.assertEqual(' '.join(q['text'] for q in p),raw)
                self.assertEqual(len({q['rocketbox_asset'] for q in p}),1)
                self.assertEqual(len({q['actor_profile']['id'] for q in p}),1)
                self.assertEqual(len({q['layout'] for q in p}),1)
                self.assertEqual(p[-1]['context_binding']['sex'],expected)
                self.assertEqual(p[-1]['context_binding']['previous_group'],p[0]['rocketbox_group'])
                self.assertEqual(m['routes'][-1],'rocketbox_sit' if 'sits' in suffix else 'rocketbox')
                self.assertEqual(validate_plan_routes(p,'mixed'),m['routes'])
    def test_bound_chain_keeps_context_source_and_cast(self):
        raw=MALE+' He waves hello. Then he makes hand gestures.'
        p,_,m=build(raw,semantic_context=True)
        self.assertEqual(' '.join(q['text'] for q in p),raw)
        bound=[q for q in p if q.get('context_binding')]
        self.assertEqual(len(bound),2)
        self.assertEqual(bound[-1]['context_binding']['previous_group'],bound[0]['rocketbox_group'])
        self.assertEqual(len({q['rocketbox_asset'] for q in p}),1)
    def test_unsupported_or_ambiguous_context_held(self):
        for raw in [
          'He waves hello.',
          MALE+' She waves hello.',
          MALE+' They wave hello.',
          MALE+' He walks uphill.',
          MALE+' He does not wave.',
          MALE+' He waves near a named landmark.',
          MALE+' A new mountain valley appears. He waves hello.',
          MALE+' He waves in the rain.',
          MALE+' He sits down on a chair. He walks along the trail.',
          FEMALE+' She sits down on a chair.',
          MALE+' He puts down the carton.',
          'In a dry forest in daylight, an adult man sips from a cup. He waves hello.',
          MALE+'\n[room] He waves hello.',
        ]:
            with self.subTest(raw=raw),self.assertRaises(ValueError):build(raw,semantic_context=True)
    def test_context_binding_tampering_fails_closed(self):
        p,_,_=build(MALE+' He waves hello.',semantic_context=True)
        for k,v in [('sex','female'),('clip','walk'),('previous_group',9),('previous_caption_sha256','zero'),('world','city'),('version','unknown')]:
            x=copy.deepcopy(p);x[-1]['context_binding'][k]=v
            with self.subTest(k=k),self.assertRaises(ValueError):validate_plan_routes(x,'mixed')
        x=copy.deepcopy(p);del x[-1]['context_binding']
        with self.assertRaises(ValueError):validate_plan_routes(x,'mixed')
        x=copy.deepcopy(p);x[-1]['layout']+=1
        with self.assertRaises(ValueError):validate_plan_routes(x,'mixed')
        x=copy.deepcopy(p);x[0]['text']='Altered previous caption.'
        with self.assertRaises(ValueError):validate_plan_routes(x,'mixed')
    def test_default_and_preflight_optin_exposure(self):
        a=build(MALE);b=build(MALE,semantic_context=False)
        self.assertEqual(a,b);self.assertFalse(any('context_binding' in q for q in a[0]))
        before=preflight(MALE+' He waves hello.')
        after=preflight(MALE+' He waves hello.',semantic_context=True)
        self.assertEqual(before['status'],'plan_rejected')
        self.assertEqual(after['status'],'visual_review_held')
        self.assertEqual(after['plan_status'],'plan_valid_not_rendered')
        self.assertFalse(after['scene_continuity']['transition_physics_proven'])
        self.assertEqual(after['quality_unknown'],True)
        self.assertEqual(after['semantic_context']['status'],'bound_full_plan_not_rendered')
        self.assertEqual(len(after['semantic_context']['bindings']),1)
        self.assertFalse(after['semantic_context']['caption_rewritten'])
        with self.assertRaisesRegex(ValueError,'unchanged full plan'):
            build(MALE+' He waves hello.',semantic_context=True,smoke_frames=1)
if __name__=='__main__':unittest.main()
