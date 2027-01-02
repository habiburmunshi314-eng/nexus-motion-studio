"""Bounded original-caption scene context and weather disambiguation.

Only a contiguous singular, already verified dry daylight woodland actor may
supply context to a small closed English/Roman Hinglish actor-pronoun grammar. The static
canonical guard input is evidence, never narration. No inferred named person,
weather, world, unsupported action, or continuous pose-transition claim.
"""
from dataclasses import dataclass
from hashlib import sha256
import re

VERSION='woodland-context-v1'
WORLD='dry-daylight-woodland'
# Portable objects only. Wet ground, trail, vegetation, terrain etc. still set
# scene wetness. The unmodified caption goes to every existing route matcher.
_PORTABLE=re.compile(r'\b(?P<adjective>wet|dry)\s+(?P<object>fishing net|coat|shirt|shirt sleeves|clothes|hair|bag|book|carton|cup|bottle)\b',re.I)
_WET=re.compile(r'\b(?:rain|rainy|storm|toofan\w*|baarish|barish|bheeg\w*|wet)\b',re.I)
_DRY=re.compile(r'\b(?:dry|sookh\w*|clear sky|rain stopped|(?:baarish|barish|rain) (?:ruk|band|nahi|nahin))\b',re.I)

def scoped_weather(previous,text):
    """Preserve old lexical weather behavior except reviewed portable terms.

    Apply current explicit dry/clear reset before route gating. Rain in the
    same clause or actual wet ground is not masked by a portable wet object.
    """
    if type(previous) is not bool or not isinstance(text,str):raise ValueError('Invalid scene weather context')
    evidence=_PORTABLE.sub(lambda m:m.group('object'),text)
    value=True if _WET.search(evidence) else previous
    return False if _DRY.search(evidence) else value

_PRONOUN=re.compile(r'^(?:(?:then|phir)\s+)?(?:he|she|they|woh|wo|usne)\b',re.I)
_EXACT=re.compile(r'^(?:then\s+)?(?P<pronoun>he|she)\s+(?P<action>.+)$',re.I)
_ROMAN=re.compile(r'^(?:phir\s+)?(?:woh|wo)\s+(?P<action>.+)$',re.I)
_STANDING=frozenset(('walk','wave','talk'))
# Restrict implicit action requests to reviewed exact templates; avoid
# guessing a missing person's identity, new location, or object/action.
_ACTIONS=(
 ('walk',r'walks(?: along (?:the|a) (?:trail|path))?'),
 ('wave',r'waves(?: a hand| hello)?'),
 ('talk',r'makes conversational hand gestures|gestures while speaking|makes hand gestures'),
 ('sit_idle',r'sits down on a chair'),
)
# Gender is encoded in these exact present-tense action endings. Require
# agreement with the prior cast, never infer gender from an ambiguous pronoun.
_ROMAN_ACTIONS=(
 ('walk','male',r'(?:raaste par )?chalta hai'),
 ('walk','female',r'(?:raaste par )?chalti hai'),
 ('wave','male',r'haath hilata hai'),
 ('wave','female',r'haath hilati hai'),
 ('talk','male',r'baat karte hue haath se ishara karta hai'),
 ('talk','female',r'baat karte hue haath se ishara karti hai'),
 ('sit_idle','male',r'kursi par baithta hai'),
)
@dataclass(frozen=True)
class LeadContext:
    group:int
    caption_sha256:str
    sex:str
    clip:str

def _norm(text):
    return ' '.join(text.strip().casefold().split())

def _digest(text):
    return sha256(_norm(text).encode('utf-8')).hexdigest()

def explicit_context(text,group,clip,guard):
    if guard(text)!=clip or not clip:return None
    sex='female' if re.search(r'\b(?:woman|mahila|aurat)\b',text,re.I) else 'male'
    return LeadContext(group,_digest(text),sex,clip)

def is_actor_pronoun(text):
    return bool(_PRONOUN.match(_norm(text)))

def bind(text,previous,guard):
    """Resolve exactly one supported action; any ambiguity is held.
    
    Caller invokes only for an actor-pronoun clause; no automatic synthetic
    caption substitution. Past actor profile and native model are validated
    later by the complete plan guard.
    """
    if not is_actor_pronoun(text):return None
    if previous is None:raise ValueError('Actor continuation requires one immediately preceding verified woodland actor')
    text_normal=_norm(text).rstrip('.!?')
    m=_EXACT.fullmatch(text_normal)
    roman=_ROMAN.fullmatch(text_normal)
    if m:
        sex='male' if m.group('pronoun')=='he' else 'female'
        action=m.group('action')
        clip=next((clip for clip,regex in _ACTIONS if re.fullmatch(regex,action)),None)
        canonical='In a dry forest in daylight, an adult '+('man' if sex=='male' else 'woman')+' '+action+'.'
    elif roman:
        action=roman.group('action')
        matches=[(clip,sex) for clip,sex,regex in _ROMAN_ACTIONS if re.fullmatch(regex,action)]
        if len(matches)!=1:raise ValueError('Ambiguous or unsupported Roman Hinglish actor continuation')
        clip,sex=matches[0]
        canonical='Din mein sookhe jungle mein ek '+('aadmi' if sex=='male' else 'mahila')+' '+action+'.'
    else:
        raise ValueError('Ambiguous or unsupported actor continuation')
    if sex!=previous.sex:raise ValueError('Actor continuation conflicts with explicit prior sex')
    if not clip or previous.clip not in _STANDING or (clip=='sit_idle' and sex!='male'):
        raise ValueError('Unverified inherited actor action or required transition')
    # Static grammar evidence only; the original input caption is untouched.
    if guard(canonical)!=clip:raise ValueError('Inherited action is not admitted by the existing exact gesture guard')
    return {'version':VERSION,'world':WORLD,'previous_group':previous.group,
            'previous_caption_sha256':previous.caption_sha256,'sex':sex,'clip':clip}

def next_context(text,group,binding,guard,clip):
    if binding is None:return explicit_context(text,group,clip,guard)
    return LeadContext(group,_digest(text),binding['sex'],binding['clip'])

def validate_context_bindings(plan):
    """Rebuild all marked groups from original caption splits and prior group.

    Default plans with no inherited actor route are untouched. Context markers
    may not be supplied to unrelated routes, omit a required prior group, or
    choose arbitrary actor/action evidence. Exact source matching is checked
    independently by existing per-route guard and validate_story_identity.
    """
    try:from .rocketbox_contract import generic_gesture
    except ImportError:from rocketbox_contract import generic_gesture
    previous=None;prior=None;i=0
    while i<len(plan):
        q=plan[i];group=q.get('rocketbox_group');clip=q.get('rocketbox_clip')
        if group is None or not clip:
            if q.get('context_binding') is not None:raise ValueError('Context binding on unsupported route')
            previous=prior=None;i+=1;continue
        j=i+1
        while j<len(plan) and plan[j].get('rocketbox_group')==group:j+=1
        rows=plan[i:j];caption=' '.join(str(x.get('text','')) for x in rows)
        marker=q.get('context_binding')
        if any(x.get('context_binding')!=marker for x in rows):raise ValueError('Divergent context binding within original caption group')
        if marker is not None or is_actor_pronoun(caption):
            expected=bind(caption,previous,generic_gesture)
            if not expected or marker!=expected or clip!=expected['clip'] or prior is None:
                raise ValueError('Missing or changed inherited actor evidence')
            if (q.get('actor_profile')!=prior.get('actor_profile') or q.get('rocketbox_asset')!=prior.get('rocketbox_asset') or q.get('layout')!=prior.get('layout') or q.get('location')!='forest' or q.get('light')!='day' or q.get('wet') is not False or q.get('rocketbox_requested_sex')!=expected['sex'] or q['start']!=prior['start']+prior['frames']):
                raise ValueError('Inherited actor/source/world/clock changed')
            if any(x.get('actor_profile')!=q.get('actor_profile') or x.get('rocketbox_asset')!=q.get('rocketbox_asset') or x.get('rocketbox_clip')!=clip or x.get('layout')!=q.get('layout') for x in rows):
                raise ValueError('Inherited caption group identity changed')
        previous=next_context(caption,group,marker,generic_gesture,clip)
        prior=rows[-1] if previous else None;i=j
    return True
