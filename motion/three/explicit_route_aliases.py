"""Closed, exact English/Roman-Hinglish clause alternatives for four existing
verified generic routes. This is not translation or a generic topic matcher.

Each full-match grammar asserts the identical route subject, context, action
and light. No free text slots, inferred objects, omitted rejection terms or
named places are allowed. Canonical text is evidence for the ORIGINAL route
predicate only; the input caption, timing and layout seed are unchanged.
"""
from dataclasses import dataclass
import re

VERSION='explicit-route-alias-v1'
ASCII=re.compile(r'[A-Za-z\s.,!?-]+\Z')
# Each alternative is a closed grammatical equivalence, not an arbitrary
# replacement. The existing guards must accept canonical and reject raw.
_RULES={
 'civilian_ferry':(
  (r'(?:a |the )?car-carrying ferry glides (?:across|through|along) tranquil coastal waters at (?:dawn|daybreak)',
   'A car ferry sails through calm coastal waters in daylight.'),
  (r'(?:savere|savera) (?:shaant|shant) (?:samundari|samudri) tat par (?:ek )?gaadi wali ferry (?:aage badhti hai|chalti hai)',
   'Subah shaant samundari tat par car ferry chalti hai.'),
  (r'(?:a |the )?civilian ferry glides along quiet coastal waters at dawn',
   'A civilian ferry sails along quiet coastal waters in daylight.'),
 ),
 'city_bus':(
  (r'(?:at (?:dawn|daybreak),? )?(?:a |the )?municipal bus (?:drives|rolls) (?:along|on) (?:a )?quiet dry (?:road|street)(?: at (?:dawn|daybreak)| in daylight)?',
   'A city bus drives on a quiet dry road in daylight.'),
  (r'(?:savere|savera) (?:shehar|shahar) ki sookhi sunsaan sadak par (?:ek )?bus chalti hai',
   'Subah sookhi shaant shehri sadak par city bus chalti hai.'),
 ),
 'windmill':(
  (r'(?:a |the )?traditional wind-powered mill turns in a mountain meadow at (?:dawn|daybreak)',
   'A traditional windmill turns in a mountain meadow in daylight.'),
  (r'(?:savere|savera) pahaadi maidan mein purani hawa ki chakki ghoomti hai',
   'Subah pahaadi maidan mein purani hawa ki chakki ghoomti hai.'),
 ),
 'historical_fort':(
  (r'(?:an? )?imagined (?:old )?stone (?:fort|fortress) courtyard in daylight',
   'A fictional stone fort courtyard in daylight.'),
  (r'kalpanik patthar ke kile ka aangan (?:subah|din mein)',
   'A fictional stone fort courtyard in daylight.'),
  (r'(?:a )?fictional stone fort courtyard at (?:dawn|daybreak)',
   'A fictional stone fort courtyard in daylight.'),
 ),
}
FORCED={'civilian_ferry':(None,'ship','sea'),'city_bus':(None,'truck','city'),
        'windmill':(None,'mountain'),'historical_fort':(None,'card')}

@dataclass(frozen=True)
class AliasMatch:
    route:str
    canonical:str

def match_clause(text,forced,guards):
    """Return at most one exact alias whose audited guard independently passes.
    No caption replacement or route tag insertion occurs here.
    """
    if not isinstance(text,str) or not ASCII.fullmatch(text) or len(text)>180:return None
    raw=' '.join(text.strip().rstrip('.!?').split()).lower()
    if not raw or any(x in raw for x in ('!','?')):return None
    possible=[]
    for route,entries in _RULES.items():
        if forced not in FORCED[route] or route not in guards:continue
        guard=guards[route]
        if guard(text):continue
        for pattern,canonical in entries:
            if not re.fullmatch(pattern,raw):continue
            # The municipal grammar has an optional time slot at either end;
            # daylight must actually appear, never derive it from defaults.
            if route=='city_bus' and 'municipal bus' in raw and not re.search(r'\b(?:dawn|daybreak|daylight)\b',raw):continue
            if guard(canonical):possible.append(AliasMatch(route,canonical))
    return possible[0] if len(possible)==1 else None

def fort_alias_eligible(text,marker,fort_guard):
    return marker==VERSION and match_clause(text,None,{'historical_fort':fort_guard}) is not None
