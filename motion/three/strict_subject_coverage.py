"""Narrow offline subject/action coverage gate; no renderer or general NLP.

Known high-risk requirements are detected in original clauses (not caption
fragments). A valid generic background plan is not proof that requested
subjects or actions exist. No raw script excerpts are included in reports.
"""
from collections import Counter
import re

MAX_FINDINGS=64
GENERIC_ROUTES=frozenset(('procedural','grounded','crowd'))
# Each rule is deliberately narrow. Only explicitly listed same-clause
# provenance-checked capabilities can clear a requirement. Future integrations must add
# a reviewed requirement-specific same-clause proof, not clear a requirement
# because some unrelated route exists elsewhere in the plan.
RULES={
 'horse_or_carriage':(r'horse(?:s)?(?!\s+chestnut)|horse-drawn|horseback|carriages?(?!\s+(?:return|bolt))|chariots?|ghodagadi|ghoda gaadi|ghode ki gaadi|ghod[aei]|ghor[aei]|rath|tanga|tonga',),
 'volcano_eruption':(r'volcano(?:es)?|volcanic|jwala ?mukhi|jwalamukhi',
                     r'erupt\w*|eruption\w*|lava\s+(?:flows?|spews?|bursts?|nikal\w*)|phat\w*|visphot'),
 'fish_swimming':(r'fish(?:es)?|machh?li|machhali|machhliyan|machliyan',
                  r'swim\w*|tair\w*'),
 'object_pickup':(r'pick(?:s|ed|ing)?\s+up|lift(?:s|ed|ing)?|grab(?:s|bed|bing)?|uthat\w*|utha\s+(?:liya|leti|leta|raha|rahi)|uthay\w*',
                  r'box(?:es)?|cartons?|dibba|dibbe|crates?|bottles?|cups?|mugs?|books?|phones?|bags?|stones?|rocks?|tools?|objects?|sticks?|baskets?|packages?|suitcases?|backpacks?|keys?|lamps?|glass|dabba|dabbe|peti|kitaab|kitab|botal|thaila|patthar|pathar|chabi|chaabi|kursi'),
 'bridge_crossing':(r'(?:foot)?bridges?|pul|setu',
                     r'cross(?:es|ed|ing)?|walk(?:s|ed|ing)?\s+(?:on|over|across)|(?:goes|go|went|pass(?:es|ed|ing)?|step(?:s|ped|ping)?)\s+(?:over|across|onto)|paar\s+(?:karta|karti|karte|kiya|kar\w*|gaya|gayi)|pul\s+(?:par|se)\s+chal\w*'),
}
# A small local negation check, not unrestricted meaning inference. No negated
# subject/action is promoted to exact support. Conjunctions break local scope.
NEG_BEFORE=re.compile(r'\b(?:no|not|without|never|bina|nahi|nahin|nhi)\s+(?:(?:a|an|the|any|ek|kisi|koi|old|small|large|wooden|real|actual|white|black|visible|little|single|red|brown|big)\s+){0,3}$',re.I)
NEG_AFTER=re.compile(r'^\s+(?:(?:bhi|bilkul|kahin|dikh|tha|thi|hai)\s+){0,2}(?:nahi|nahin|nhi|absent|none)\b',re.I)

def _positive(pattern,text):
    for m in re.finditer(r'\b(?:'+pattern+r')\b',text,re.I):
        if NEG_BEFORE.search(text[max(0,m.start()-70):m.start()]) or NEG_AFTER.search(text[m.end():m.end()+50]):continue
        yield m

# A co-occurrence anywhere in a lengthy sentence is not enough to assert
# that a given action applies to that subject. Require a short local span,
# no clause connector, and reject explicit alternative motion/object idioms.
PAIR_BREAK=re.compile(r'[,;:]|\b(?:and|but|while|then|however|aur|lekin|magar|phir|speed|pace|momentum|near|past|beside|toward|by)\b',re.I)

def _requested(patterns,clause):
    hits=[list(_positive(p,clause)) for p in patterns]
    if not all(hits):return False
    if len(hits)==1:return True
    # Both regex match lists are ordered; only scan the bounded nearby
    # window, not every possible pair in a long repeated-word clause.
    j=0
    for a in hits[0]:
        while j<len(hits[1]) and hits[1][j].end()<a.start()-70:j+=1
        k=j
        while k<len(hits[1]) and hits[1][k].start()<=a.end()+70:
            b=hits[1][k];k+=1
            lo,hi=(a.end(),b.start()) if a.start()<=b.start() else (b.end(),a.start())
            between=clause[lo:hi] if hi>=lo else ''
            if len(between)<=70 and len(between.split())<=8 and not PAIR_BREAK.search(between):
                return True
    return False

def find_requirements(raw):
    """Return bounded requirement IDs/location indices, never source quotes."""
    if not isinstance(raw,str) or len(raw)>30000:return [],0,False
    rows=[];total=0
    for line_no,line in enumerate(raw.replace('|','\n').splitlines(),1):
        if not line.strip() or line.lstrip().startswith('#'):continue
        # Keep commas and words spanning caption cuts in the same clause.
        for clause_no,clause in enumerate(re.split(r'(?<=[.!?])\s+',line.strip()),1):
            for requirement,patterns in RULES.items():
                if _requested(patterns,clause):
                    total+=1
                    if len(rows)<MAX_FINDINGS:
                        rows.append({'line':line_no,'clause':clause_no,'requirement':requirement,
                                     'status':'visual_review_held','reason':'no_verified_exact_subject_action_capability'})
    return rows,total,True

def route_evidence(shots,meta):
    """Classify what the actual existing route guard proves, not scene quality.

    Generic terrain/actor/crowd remain generic even if a registered overlay is
    present. Explicit metadata is independently checked where available.
    """
    from scene_route import resolve_route
    from registry_examples import REGISTRY
    from three.registry_metadata import describe_existing
    counts={}
    checked={}
    routes=meta['routes']
    if len(routes)!=len(shots):raise ValueError('Route evidence count mismatch')
    for q,route in zip(shots,routes):
        record=counts.setdefault(route,{'shots':0,'frames':0,'evidence':Counter(),'registered_contracts':set()})
        record['shots']+=1;record['frames']+=q['frames']
        if resolve_route(q,'mixed')!=route:raise ValueError('Route evidence mismatch')
        contracts=[]
        try:
            if route in ('waterfall','ocean'):
                spec=REGISTRY.resolve_plan(q)
                if spec is not None:contracts.append(spec.route)
            else:
                for d in describe_existing(q,resolve_route=resolve_route):
                    if d.name not in checked:
                        try:d.verify_provenance()
                        except (ValueError,OSError):checked[d.name]=False
                        else:checked[d.name]=True
                    if checked[d.name]:contracts.append(d.name)
        except ValueError:
            # A separate catalog cannot authorize a live route. Report
            # missing independent registry evidence rather than claiming it.
            contracts=[]
        record['registered_contracts'].update(contracts)
        if route in GENERIC_ROUTES:
            label='generic_environment_or_actor_only'
        elif contracts:
            label='registered_exact_route_contract_checked'
        else:
            label='explicit_route_guard_checked_not_catalog_verified'
        record['evidence'][label]+=1
    return {r:{'shots':v['shots'],'frames':v['frames'],'evidence':dict(sorted(v['evidence'].items())),
               'registered_contracts':sorted(v['registered_contracts'])} for r,v in sorted(counts.items())}

def _clear_exact_pickups(raw,findings,shots,meta,routes):
    # Only same literal clause + complete exact route group, never unrelated
    # pickup elsewhere. Preserve all generic/unknown pickup findings.
    if not shots or not meta or not isinstance(raw,str):return findings,0
    coverage=routes.get('rocketbox_pickup',{})
    if 'rocketbox_pickup' not in coverage.get('registered_contracts',[]):return findings,0
    from rocketbox_contract import generic_gesture
    from rocketbox_pickup_contract import eligible_pickup
    groups={}
    for q,route in zip(shots,meta['routes']):
        if route=='rocketbox_pickup' and eligible_pickup(q):
            groups.setdefault(q['rocketbox_group'],[]).append(q)
    norm=lambda text:' '.join(text.strip().rstrip('.!?').casefold().split())
    tokens=Counter(norm(' '.join(q['text'] for q in sorted(v,key=lambda q:q['start']))) for v in groups.values()
                   if sum(q['frames'] for q in v)==37)
    clauses={(line_no,clause_no):c for line_no,line in enumerate(raw.replace('|','\n').splitlines(),1)
             if line.strip() and not line.lstrip().startswith('#')
             for clause_no,c in enumerate(re.split(r'(?<=[.!?])\s+',line.strip()),1)}
    kept=[];cleared=0
    for f in findings:
        c=clauses.get((f['line'],f['clause']),'');k=norm(c)
        if f['requirement']=='object_pickup' and generic_gesture(c)=='pickup_carton' and tokens[k]>0:
            tokens[k]-=1;cleared+=1
        else:kept.append(f)
    return kept,cleared

def _clear_exact_medaka(raw,findings,shots,meta,routes):
    # Same literal original clause and a complete exact, provenance-checked
    # medaka route group. No clearance from an unrelated route elsewhere.
    if not shots or not meta or not isinstance(raw,str):return findings,0
    coverage=routes.get('medaka',{})
    if 'medaka' not in coverage.get('registered_contracts',[]):return findings,0
    from medaka_selector import requested as medaka_requested,eligible as medaka_eligible
    groups={}
    for q,route in zip(shots,meta['routes']):
        if route=='medaka' and medaka_eligible(q):groups.setdefault(q['medaka_group'],[]).append(q)
    norm=lambda text:' '.join(text.strip().rstrip('.!?').casefold().split())
    tokens=Counter()
    for group in groups.values():
        ordered=sorted(group,key=lambda q:q['start'])
        if not ordered or not 1<=sum(q['frames'] for q in ordered)<=181 or any(a['start']+a['frames']!=b['start'] for a,b in zip(ordered,ordered[1:])):continue
        original=' '.join(q['text'] for q in ordered)
        if medaka_requested(original):tokens[norm(original)]+=1
    clauses={(line_no,clause_no):c for line_no,line in enumerate(raw.replace('|','\n').splitlines(),1)
             if line.strip() and not line.lstrip().startswith('#')
             for clause_no,c in enumerate(re.split(r'(?<=[.!?])\s+',line.strip()),1)}
    kept=[];cleared=0
    for f in findings:
        c=clauses.get((f['line'],f['clause']),'');k=norm(c)
        if f['requirement']=='fish_swimming' and medaka_requested(c) and tokens[k]>0:
            tokens[k]-=1;cleared+=1
        else:kept.append(f)
    return kept,cleared

def _clear_exact_volcanoes(raw,findings,shots,meta,routes):
    # Same literal original clause and a complete exact, provenance-checked
    # volcanic route group. No clearance from an unrelated route elsewhere.
    if not shots or not meta or not isinstance(raw,str):return findings,0
    coverage=routes.get('volcano',{})
    if 'volcano' not in coverage.get('registered_contracts',[]):return findings,0
    from volcano_selector import requested as volcano_requested,eligible as volcano_eligible
    groups={}
    for q,route in zip(shots,meta['routes']):
        if route=='volcano' and volcano_eligible(q):groups.setdefault(q['volcano_group'],[]).append(q)
    norm=lambda text:' '.join(text.strip().rstrip('.!?').casefold().split())
    tokens=Counter()
    for group in groups.values():
        ordered=sorted(group,key=lambda q:q['start'])
        if not ordered or not 1<=sum(q['frames'] for q in ordered)<=181 or any(a['start']+a['frames']!=b['start'] for a,b in zip(ordered,ordered[1:])):continue
        original=' '.join(q['text'] for q in ordered)
        if volcano_requested(original):tokens[norm(original)]+=1
    clauses={(line_no,clause_no):c for line_no,line in enumerate(raw.replace('|','\n').splitlines(),1)
             if line.strip() and not line.lstrip().startswith('#')
             for clause_no,c in enumerate(re.split(r'(?<=[.!?])\s+',line.strip()),1)}
    kept=[];cleared=0
    for f in findings:
        c=clauses.get((f['line'],f['clause']),'');k=norm(c)
        if f['requirement']=='volcano_eruption' and volcano_requested(c) and tokens[k]>0:
            tokens[k]-=1;cleared+=1
        else:kept.append(f)
    return kept,cleared

def _clear_exact_horse_carts(raw,findings,shots,meta,routes):
    # Only the complete registered generic horse-cart route can clear its
    # same literal exact original clause. Never clear horseback or an
    # unsupported animal/carriage, or infer a recurring cast from this scene.
    if not shots or not meta or not isinstance(raw,str):return findings,0
    coverage=routes.get('horse_cart',{})
    if 'horse_cart' not in coverage.get('registered_contracts',[]):return findings,0
    from planner import generic_horse_cart,plan
    from scene_route import horse_cart_eligible,route_world_key
    groups={}
    for q,route in zip(shots,meta['routes']):
        if route=='horse_cart' and horse_cart_eligible(q):groups.setdefault(q['carriage_group'],[]).append(q)
    norm=lambda text:' '.join(text.strip().rstrip('.!?').casefold().split())
    tokens=Counter()
    for group,values in groups.items():
        ordered=sorted(values,key=lambda q:q['start'])
        if (not ordered or ordered[0]['start']!=group or not 1<=sum(q['frames'] for q in ordered)<=151
            or len({route_world_key(q) for q in ordered})!=1
            or any(a['start']+a['frames']!=b['start'] for a,b in zip(ordered,ordered[1:]))):continue
        original=' '.join(q['text'] for q in ordered)
        if not generic_horse_cart(original):continue
        # Recheck complete unshortened literal caption segmentation, not a smoke
        # frame cap or forged partial group; safe offline existing planner only.
        try:expected=plan(original,stationary=True)
        except ValueError:continue
        if [(q['text'],q['frames']) for q in ordered]!=[(q['text'],q['frames']) for q in expected]:continue
        if not all(horse_cart_eligible(q) for q in expected):continue
        tokens[norm(original)]+=1
    clauses={(line_no,clause_no):c for line_no,line in enumerate(raw.replace('|','\n').splitlines(),1)
             if line.strip() and not line.lstrip().startswith('#')
             for clause_no,c in enumerate(re.split(r'(?<=[.!?])\s+',line.strip()),1)}
    kept=[];cleared=0
    for f in findings:
        c=clauses.get((f['line'],f['clause']),'');k=norm(c)
        if f['requirement']=='horse_or_carriage' and generic_horse_cart(c) and tokens[k]>0:
            tokens[k]-=1;cleared+=1
        else:kept.append(f)
    return kept,cleared

def _clear_exact_bridges(raw,findings,shots,meta,routes):
    if not shots or not meta or not isinstance(raw,str):return findings,0
    if 'rocketbox_walk' not in routes.get('rocketbox_walk',{}).get('registered_contracts',[]):return findings,0
    from bridge_selector import requested,eligible_tag,DURATION
    from rocketbox_walk_contract import eligible_walk
    groups={}
    for q,route in zip(shots,meta['routes']):
        if route=='rocketbox_walk' and q.get('bridge_version') and eligible_tag(q) and eligible_walk(q):
            groups.setdefault(q['rocketbox_group'],[]).append(q)
    norm=lambda text:' '.join(text.strip().rstrip('.!?').casefold().split())
    tokens=Counter()
    for group in groups.values():
        ordered=sorted(group,key=lambda q:q['start'])
        if sum(q['frames'] for q in ordered)!=DURATION or any(a['start']+a['frames']!=b['start'] for a,b in zip(ordered,ordered[1:])):continue
        original=' '.join(q['text'] for q in ordered)
        if requested(original) and all(norm(q['bridge_clause'])==norm(original) for q in ordered):tokens[norm(original)]+=1
    clauses={(line_no,clause_no):c for line_no,line in enumerate(raw.replace('|','\n').splitlines(),1)
             if line.strip() and not line.lstrip().startswith('#')
             for clause_no,c in enumerate(re.split(r'(?<=[.!?])\s+',line.strip()),1)}
    kept=[];cleared=0
    for f in findings:
        c=clauses.get((f['line'],f['clause']),'');k=norm(c)
        if f['requirement']=='bridge_crossing' and requested(c) and tokens[k]>0:tokens[k]-=1;cleared+=1
        else:kept.append(f)
    return kept,cleared

def coverage_report(raw,shots=None,meta=None):
    findings,total,scanned=find_requirements(raw)
    routes=route_evidence(shots,meta) if shots is not None and meta is not None else {}
    findings,cleared=_clear_exact_bridges(raw,findings,shots,meta,routes);total-=cleared
    findings,cleared=_clear_exact_pickups(raw,findings,shots,meta,routes);total-=cleared
    findings,cleared=_clear_exact_volcanoes(raw,findings,shots,meta,routes);total-=cleared
    findings,cleared=_clear_exact_medaka(raw,findings,shots,meta,routes);total-=cleared
    findings,cleared=_clear_exact_horse_carts(raw,findings,shots,meta,routes);total-=cleared
    if total:status='visual_review_held'
    elif not scanned or not routes:status='not_planned'
    elif any(r in GENERIC_ROUTES for r in routes):status='generic_environment_or_mixed_route_only'
    else:status='bounded_route_contracts_checked_not_rendered'
    report={'status':status,'scope':'five known subject/action families; exact carton pickup, fictional volcano, generic wooden horse cart and exact wooden-footbridge crossing and freshwater medaka only when same literal clause and pinned route checked; not comprehensive semantic or rendered visual validation',
            'scanned_original_clauses':scanned,'known_requirements_held':total,'findings':findings,'route_evidence':routes}
    if total>len(findings):report['omitted_findings']=total-len(findings)
    return report
