"""Local, advisory route hints; never changes a script, plan or renderer.

Existing guards and exact reviewed aliases provide evidence. Generic scene
eligibility is not semantic support. No model, network, fuzzy guessing,
asset imports, or user text copied into suggested templates.
"""
from collections import Counter
from hashlib import sha256
import re

MAX_CLAUSES=32
GENERIC=frozenset(('grounded','procedural','crowd'))

def _digest(text):
    return sha256(text.encode('utf-8')).hexdigest()

def _clauses(raw):
    for i,line in enumerate(raw.replace('|','\n').splitlines(),1):
        if not line.strip() or line.lstrip().startswith('#'):continue
        for j,clause in enumerate(re.split(r'(?<=[.!?])\s+',line.strip()),1):
            if clause:yield i,j,clause

def _try_plan(raw,flags):
    from plan_lab_job import build
    from three.strict_subject_coverage import coverage_report
    try:
        shots,_,meta=build(raw,**flags)
        coverage=coverage_report(raw,shots,meta)
        evidence=coverage['route_evidence']
    except (ValueError,OSError):
        return None
    return {'plan_id':meta['plan_id'],'routes':sorted(set(meta['routes'])),
            'route_evidence':evidence,'shots':shots,'subject_coverage':coverage}

def _caption_preserved(plan,raw):
    if not plan:return False
    return ' '.join(' '.join(q['text'].split()) for q in plan['shots'])==' '.join(raw.split())

def _guard_evidence(plan):
    if not plan:return None
    routes=plan['routes']
    if len(routes)!=1 or routes[0] in GENERIC:return None
    r=routes[0]
    return {'route':r, 'route_evidence':plan['route_evidence'][r]}

def _route_hint(clause,flags,known):
    from planner import (calm_coastal_ferry,quiet_city_bus,windmill_requested,
                         fort_requested,mountain_waterfall,coastal_fishing_boat)
    from three.explicit_route_aliases import match_clause
    from three.semantic_aliases import select_exact_alias
    from three.walk_alias_selector import match_clause as match_walk_alias
    literal=_try_plan(clause,dict(flags,semantic_synonyms=False))
    # Same-clause strict coverage is authoritative. Only a currently admitted
    # exact capability with its registered source/route evidence may clear
    # a previous known subject hold (e.g. the bounded carton pickup).
    if known and (not literal or literal['subject_coverage']['known_requirements_held']):
        return {'status':'held_known_subject_action','requirements':sorted(known)}
    exact=_guard_evidence(literal)
    if exact:
        # Existing route guards can still be narrower than the requested story.
        # Do not claim an arbitrary named event/actor was literally reproduced.
        return {'status':'existing_route_guard_admitted',**exact}
    alias=match_clause(clause,None,{'civilian_ferry':calm_coastal_ferry,
          'city_bus':quiet_city_bus,'windmill':windmill_requested,'historical_fort':fort_requested})
    walk_alias=match_walk_alias(clause) if not alias else None
    expected=alias.route if alias else 'rocketbox_walk' if walk_alias else select_exact_alias(clause,None,
           waterfall_guard=mountain_waterfall,ocean_guard=coastal_fishing_boat)
    if expected:
        opt=_try_plan(clause,dict(flags,semantic_synonyms=True))
        proof=_guard_evidence(opt)
        if proof and proof['route']==expected and _caption_preserved(opt,clause):
            row={'status':'candidate_exact_existing_alias',**proof,
                 'action':'review existing semantic_synonyms opt-in using unchanged script',
                 'isolated_opt_in_caption_preserved':True}
            if alias or walk_alias:
                alternative=alias or walk_alias
                canon=_guard_evidence(_try_plan(alternative.canonical,dict(flags,semantic_synonyms=False)))
                if canon and canon['route']==expected:
                    row.update(visual_prompt_example=alternative.canonical,
                               visual_prompt_scope='review-only canonical route wording; never replace narration/caption; may simplify lighting')
            return row
    if literal:
        return {'status':'ambiguous_generic_or_mixed_plan','routes':literal['routes'],
                'action':'review subject/action coverage before rendering'}
    return {'status':'held_no_exact_route_hint','action':'need an audited supported capability; no substitute suggested'}

def hint_manifest(raw,*,textured_lead=False,textured_forest=False):
    """Advisory local manifest, independent clause hints plus whole story check.

    An exact alias is proposed only when existing alias + route guards and
    original caption retention pass. Isolated success does not repair a story.
    The optional whole-story check still has no render/visual proof.
    """
    from three.strict_subject_coverage import find_requirements
    report={'version':'semantic-route-hints-v1','scope':'bounded existing route/alias evidence, not generic semantic recognition or render QA',
            'automatic_changes':False,'clauses':[]}
    if not isinstance(raw,str) or not raw.strip() or len(raw)>30000:
        report['status']='held_invalid_input';return report
    report['original_script_sha256']=_digest(raw)
    _,known_total,_=find_requirements(raw)
    flags=dict(textured_lead=textured_lead,textured_forest=textured_forest)
    count=0;prior_weather_cue=None
    for i,j,clause in _clauses(raw):
        count+=1
        if count>MAX_CLAUSES:continue
        row={'line':i,'clause':j,'original_caption_sha256':_digest(clause),
          **_route_hint(clause,flags,[x['requirement'] for x in find_requirements(clause)[0]])}
        # Advisory flags, not recovered referents or a scene selector. They
        # explain why isolated planning can differ from whole story planning.
        flags_found=[]
        if re.search(r'^(?:(?:then|afterward|phir|fir|ab)\s+)?(?:he|she|they|it|woh|wo|yeh|usne|ve)\b',clause,re.I):
            flags_found.append('pronoun_referent_requires_story_context')
        if re.search(r'\b(?:then|again|continues?|returns?|phir|dobara|wapas)\b',clause,re.I):
            flags_found.append('continuation_requires_prior_world_or_actor_review')
        dry=bool(re.search(r'\b(?:dry|sookh\w*|clear sky|rain stopped|(?:baarish|barish|rain) (?:ruk|band|nahi|nahin))\b',clause,re.I))
        wet=bool(re.search(r'\b(?:rain|rainy|storm|toofan\w*|baarish|barish|bheeg\w*|wet)\b',clause,re.I))
        if prior_weather_cue is not None and not dry:
            flags_found.append('earlier_wet_cue_may_affect_full_story')
            row['prior_wet_cue_clause']=prior_weather_cue
        if wet and re.search(r'\bwet\s+(?:fishing net|net|coat|clothes|bag|book|object|rocks?|hair|shirt)\b',clause,re.I):
            flags_found.append('wet_object_may_be_mistaken_for_global_weather')
        if dry:prior_weather_cue=None
        elif wet:prior_weather_cue={'line':i,'clause':j}
        if flags_found:row['context_review_flags']=flags_found
        report['clauses'].append(row)
    report['clause_count']=count
    report['omitted_clauses']=max(0,count-MAX_CLAUSES)
    counts=Counter(x['status'] for x in report['clauses'])
    report['counts']=dict(sorted(counts.items()))
    if counts['candidate_exact_existing_alias']:
        opt=_try_plan(raw,dict(flags,semantic_synonyms=True))
        valid=bool(opt)
        report['whole_story_opt_in']={'status':'plan_valid_not_rendered' if valid else 'plan_rejected',
            'routes':opt['routes'] if valid else [],
            'plan_id':opt['plan_id'] if valid else None,
            'known_subject_actions_held':bool(opt['subject_coverage']['known_requirements_held']) if valid else bool(known_total),
            'original_script_used':True,
            'review_required':True}
    report['status']='advisory_review_required'
    return report
