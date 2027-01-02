"""Bounded subject-first alias to old exact woodland walk, no new physics."""
import copy
from pathlib import Path
import sys
import unittest
HERE=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(HERE),str(HERE/'three')]
from three.walk_alias_selector import match_clause,VERSION,duration_for,verify_group
from three.rocketbox_contract import generic_gesture
from three.rocketbox_walk_contract import eligible_walk,walking_world_key
from three.scene_route import resolve_route,validate_plan_routes
from three.script_preflight import preflight
from plan_lab_job import build

EN='An adult man walks along a dry woodland trail in daylight.'
WOMAN='An adult woman walks on a dry forest path in daylight.'
ROMAN='Ek aadmi din mein sookhe jungle ke raaste par chalta hai.'
ROMAN_F='Ek mahila subah sookhe jangal ke raaste par chalti hai.'
CANON='In a dry woodland in daylight, an adult man walks along a trail.'

class WoodlandWalkAlias(unittest.TestCase):
    def test_exact_closed_english_roman_matches_old_guard(self):
        for raw,sex in ((EN,'male'),(WOMAN,'female'),(ROMAN,'male'),(ROMAN_F,'female')):
            m=match_clause(raw)
            self.assertIsNotNone(m);self.assertEqual(m.sex,sex)
            self.assertIsNone(generic_gesture(raw))
            self.assertEqual(generic_gesture(m.canonical),'walk')
        self.assertIsNone(match_clause(CANON));self.assertEqual(generic_gesture(CANON),'walk')

    def test_original_caption_world_actor_and_daylight(self):
        for raw,female in ((EN,False),(WOMAN,True),(ROMAN,False),(ROMAN_F,True)):
            p,t,m=build(raw,semantic_synonyms=True)
            self.assertEqual(set(m['routes']),{'rocketbox_walk'})
            self.assertEqual(' '.join(q['text'] for q in p),' '.join(raw.split()))
            self.assertEqual(sum(q['frames'] for q in p),duration_for(raw))
            self.assertEqual(len({walking_world_key(q) for q in p}),1)
            self.assertEqual({q['light'] for q in p},{'day'})
            self.assertEqual({q['location'] for q in p},{'forest'})
            self.assertEqual({q['actor_profile']['female'] for q in p},{female})
            self.assertEqual(len({q['rocketbox_asset'] for q in p}),1)
            self.assertTrue(all(q['walk_alias_version']==VERSION and q['walk_alias_clause']==raw and eligible_walk(q) for q in p))

    def test_opt_in_only_default_and_old_canonical_unchanged(self):
        old,_,m=build(EN)
        new,_,n=build(EN,semantic_synonyms=True)
        self.assertEqual(set(m['routes']),{'grounded'})
        self.assertNotEqual(m['plan_id'],n['plan_id'])
        self.assertEqual(old[0]['layout'],new[0]['layout'])
        self.assertEqual(old[0]['actor_profile']['id'],new[0]['actor_profile']['id'])
        self.assertFalse(any('walk_alias_version' in q for q in old))
        self.assertEqual(build(CANON),build(CANON,semantic_synonyms=True))

    def test_no_expansion_to_named_historical_child_group_bad_weather_slope_props_or_other_motion(self):
        bad=[
            'A child walks along a dry woodland trail in daylight.',
            'An adult man John walks along a dry woodland trail in daylight.',
            'An adult historian walks along a dry woodland trail in daylight.',
            'Two adult men walk along a dry woodland trail in daylight.',
            'An adult man walks along a wet woodland trail in daylight.',
            'An adult man walks along a dry woodland trail at night.',
            'An adult man runs along a dry woodland trail in daylight.',
            'An adult man walks uphill along a dry woodland trail in daylight.',
            'An adult man crosses a wooden bridge along a dry woodland trail in daylight.',
            'An adult man walks along a dry woodland trail with a suitcase in daylight.',
            'An adult man does not walk along a dry woodland trail in daylight.',
            'An adult man walks along a dry woodland trail in daylight and waves.',
            'An adult man walks along a dry woodland trail in daylight?',
            'Ek mahila subah sookhe jungle ke raaste par chalta hai.',
            'Ek aadmi din mein geele jungle ke raaste par chalta hai.',
        ]
        for raw in bad:
            with self.subTest(raw=raw):
                self.assertIsNone(match_clause(raw))
                try:p,_,_=build(raw,semantic_synonyms=True)
                except ValueError:continue
                self.assertFalse(any(q.get('walk_alias_version') for q in p))
        self.assertIsNone(match_clause(EN,'mountain'))
        self.assertIsNone(match_clause(EN,'city'))

    def test_no_alias_pronoun_continuity_or_missing_explicit_environment(self):
        # The alias authorizes only this isolated action route. Existing
        # canonical context binder has not been extended to assume a
        # separate physical transition.
        with self.assertRaises(ValueError):build(EN+'\nHe waves hello.',semantic_synonyms=True,semantic_context=True)
        self.assertIsNone(match_clause('He walks along a dry woodland trail in daylight.'))
        self.assertIsNone(match_clause('An adult man walks along a woodland trail.'))

    def test_actual_mixed_supported_multibeat_plan(self):
        raw='A fictional tropical jungle valley panorama in daylight.\n'+EN+'\nCascading water flows down a mountain cliff in daylight.'
        p,t,m=build(raw,semantic_synonyms=True)
        self.assertEqual(set(m['routes']),{'tropical_valley','rocketbox_walk','waterfall'})
        self.assertEqual(' '.join(q['text'] for q in p),' '.join(raw.split()))
        self.assertTrue(all(q.get('walk_alias_version') is not None for q,r in zip(p,m['routes']) if r=='rocketbox_walk'))

    def test_alias_tag_is_guarded_against_missing_or_forged_clause_competing_route_clock_and_cast(self):
        p,_,_=build(EN,semantic_synonyms=True)
        mutants={
            'walk_alias_version':'wrong','walk_alias_clause':'Man walks.',
            'rocketbox_frames':130,'light':'night','wet':True,'location':'mountain',
            'actor_profile':{**p[0]['actor_profile'],'female':True},'text':'rephrased',
            'bridge_version':'woodland-footbridge-v1','medaka_route':'bad',
            'sailing_yacht':'bad','context_binding':{},'unreviewed_prop':'chair',
        }
        for k,v in mutants.items():
            q=copy.deepcopy(p[0]);q[k]=v
            with self.subTest(field=k):
                self.assertFalse(eligible_walk(q))
                self.assertRaises(ValueError,resolve_route,q,'mixed')
        q=copy.deepcopy(p[0]);q.pop('rocketbox_version')
        self.assertRaises(ValueError,resolve_route,q,'mixed')
        q=copy.deepcopy(p[0]);q.pop('walk_alias_clause')
        self.assertFalse(eligible_walk(q))
        self.assertRaises(ValueError,resolve_route,p[0],'grounded')

    def test_group_requires_complete_caption_order_and_original_clock(self):
        p,_,_=build(EN,semantic_synonyms=True);verify_group(p)
        self.assertRaises(ValueError,verify_group,p[:1])
        self.assertRaises(ValueError,verify_group,list(reversed(p)))
        x=copy.deepcopy(p);x[0]['frames']-=1;x[1]['frames']+=1
        self.assertRaises(ValueError,verify_group,x)
        x=copy.deepcopy(p);x[1].pop('walk_alias_clause');x[1].pop('walk_alias_version')
        self.assertRaises(ValueError,validate_plan_routes,x,'mixed')
        for cap in (1,5,12):
            q,_,_=build(EN,semantic_synonyms=True,smoke_frames=cap)
            verify_group(q);self.assertEqual([s['frames'] for s in q],[cap,cap])

    def test_advisory_hint_uses_exact_route_and_original_caption(self):
        r=preflight(EN,semantic_synonyms=True,strict_subject_coverage=True,semantic_route_hints=True)
        h=r['route_hints']['clauses'][0]
        self.assertEqual(h['status'],'candidate_exact_existing_alias')
        self.assertEqual(h['route'],'rocketbox_walk')
        self.assertTrue(h['isolated_opt_in_caption_preserved'])
        self.assertEqual(generic_gesture(h['visual_prompt_example']),'walk')

if __name__=='__main__':unittest.main()
