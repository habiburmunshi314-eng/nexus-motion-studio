"""Opt-in exact subject-first alias of an already-proven flat woodland walk.

No new physics, arbitrary terrain, people, props, running, turning or
cross-action continuation. Only the same explicit adult, dry woodland
trail/path, daylight, and straight ordinary walk already supported by the
canonical old gesture guard. Preserve the original caption and layout.
"""
from dataclasses import dataclass
import math
import re

VERSION='woodland-walk-alias-v1'
ASCII=re.compile(r'[A-Za-z\s.,!?-]+\Z')
EN=re.compile(r'an adult (man|woman) walks (?:along|on) a dry (woodland|forest) (trail|path) in daylight')
ROMAN=re.compile(r'ek (aadmi|mahila|aurat) (subah|din mein) (sookhe|sukhe) (jungle|jangal) ke raaste par (chalta|chalti) hai')
ALIAS_FLAGS=frozenset(('walk_alias_version','walk_alias_clause'))

@dataclass(frozen=True)
class WalkAlias:
    canonical:str
    sex:str

def match_clause(text,forced=None,guard=None):
    if not isinstance(text,str) or len(text)>180 or not ASCII.fullmatch(text) or '?' in text or forced not in (None,'forest'):return None
    if guard is None:
        try:from .rocketbox_contract import generic_gesture as guard
        except ImportError:from rocketbox_contract import generic_gesture as guard
    if guard(text) is not None:return None
    x=' '.join(text.strip().rstrip('.!?').casefold().split())
    m=EN.fullmatch(x)
    if m:
        person,place,path=m.groups();sex='female' if person=='woman' else 'male'
        canonical=f'In a dry {place} in daylight, an adult {person} walks along a {path}.'
    else:
        m=ROMAN.fullmatch(x)
        if not m:return None
        person,when,dry,place,action=m.groups();sex='male' if person=='aadmi' else 'female'
        if (sex=='male')!=(action=='chalta'):return None
        canonical=f'{when.capitalize()} {dry} {place} mein ek {person} raaste par {action} hai.'
    return WalkAlias(canonical,sex) if guard(canonical)=='walk' else None

def duration_for(clause):
    # Exact existing planner walk clock formula applied to original text.
    return min(181,max(72,round(30*max(.36*len(clause.split())+.35,len(clause)/16))))

def caption_parts(clause):
    words=clause.split();n=math.ceil(len(words)/10)
    return [' '.join(words[i*len(words)//n:(i+1)*len(words)//n]) for i in range(n)]

def eligible_tag(q):
    tag=q.get('walk_alias_version');clause=q.get('walk_alias_clause')
    if tag is None:return clause is None
    if tag!=VERSION or q.get('rocketbox_clip')!='walk' or q.get('context_binding') is not None:return False
    # Exact admitted walk shot fields only. Unknown/competing flags remain
    # held even if a later route would otherwise return before the walk.
    allowed={'text','scene','start','frames','wet','parked','rocketbox_clip',
             'rocketbox_requested_sex','rocketbox_group','rocketbox_frames','location',
             'layout','camera','light','action','actor_profile','crowd_count','rocketbox_version',
             'rocketbox_asset',*ALIAS_FLAGS}
    if set(q)-allowed:return False
    match=match_clause(clause)
    return bool(match and q.get('rocketbox_frames')==duration_for(clause)
                and (q.get('actor_profile') or {}).get('female') is (match.sex=='female')
                and q.get('text') in caption_parts(clause))

def verify_group(shots):
    if not shots:return
    marked=[q for q in shots if any(q.get(k) is not None for k in ALIAS_FLAGS)]
    if not marked:return
    if len(marked)!=len(shots) or any(not eligible_tag(q) or q['walk_alias_clause']!=marked[0]['walk_alias_clause'] for q in marked):
        raise ValueError('Conflicting exact woodland walk alias group')
    text=marked[0]['walk_alias_clause'];captions=caption_parts(text);n=len(captions);duration=duration_for(text)
    if [q['text'] for q in marked]!=captions:raise ValueError('Incomplete exact woodland walk alias captions')
    expected=[(i+1)*duration//n-i*duration//n for i in range(n)]
    actual=[q['frames'] for q in marked]
    # Existing explicit smoke reduction may shorten each original shot to
    # the same bounded cap, but never allow long changed/partial clock spans.
    if actual!=expected and not (len(set(actual))==1 and all(type(x) is int and 1<=x<=12 for x in actual)):
        raise ValueError('Incomplete exact woodland walk alias clock')
