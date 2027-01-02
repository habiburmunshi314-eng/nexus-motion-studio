"""Opt-in bounded synonyms for two already-proven actor-free NEXUS routes.

This is deliberately not an open-ended semantic matcher. Every newly eligible
clause must have typed slots, unambiguous generic words, an exact registered
synonym, and pass the SAME audited old predicate on an additive alternative.
Never replace original captions, erase exclusions, infer actors, or add assets.
"""
import re
from .scene_registry import extract, norm, selector_text

# Only additive expansions are allowed. The reviewed vocabulary is deliberately
# closed for newly admitted scenes: unknown words (including unknown locations,
# named people and additional actions) remain on the exact pre-existing path.
# Existing canonical routes do not use this restriction and are unchanged.
COMMON = frozenset("""
a an the at on in of from over through across along with by during
daylight day morning dawn daybreak sunrise sunlit savera savere subah din
mein me ke ka ki par ek hai hain ho
dry clear sky sookha sookhe sookhi sukha sukhe sukhi
""".split())
WATERFALL = COMMON | frozenset("""
mountain mountains valley ghati pahaad pahad pahaadi pahadi pahaari pahari
forest forested woodland woods jungle jungles jangal
water cascade cascading waterfall falls fall jharna jharne jharnaa jharno
flows flow flowing pours pour pouring behta behti behte girta girti girte
down downhill rock rocks rocky cliff cliffs steep
""".split())
OCEAN = COMMON | frozenset("""
sea ocean coastal samundar samunder samudra sagar
fishing craft boat vessel machhli machli pakadne wali naav
calm shant shaant tranquil still waters
move moves moving sail sails sailing travel travels traveling travelling
glide glides gliding chalti chalta chalte chal rahi raha rahe
aage badhta badhti badhte guzarti guzarta guzar tairti tairta
surface gently forward
""".split())
# No Unicode compatibility substitutions: standard ASCII English/Roman
# Hinglish only; punctuation may separate tokens, never remove negation.
ALLOWED_TEXT = re.compile(r"[A-Za-z\s.,!?-]+\Z")
WORDS = re.compile(r"[a-z]+")
FALL_SUBJECT=re.compile(r'\b(?:waterfall|water fall|water cascade|cascading water|jharna|jharne|jharnaa|jharno)\b',re.I)
BOAT_SUBJECT=re.compile(r'\b(?:fishing boat|fishing vessel|fishing craft|machhli pakadne wali (?:naav|boat)|machli pakadne wali (?:naav|boat))\b',re.I)
FORCED = {'waterfall':(None,'mountain','forest'), 'ocean':(None,'ship','sea')}


def select_exact_alias(text, forced, *, waterfall_guard, ocean_guard):
    """Return a route name only on *new* exact synonym evidence.

    Match original plus canonical words, not a rewritten sentence. For an
    unsupported context, None means old behavior (including existing errors).
    Call only after all pre-existing primary route candidates were considered.
    """
    if not isinstance(text,str) or not ALLOWED_TEXT.fullmatch(text):
        return None
    alternatives=selector_text(text)
    if len(alternatives)!=2:
        return None
    intent=extract(text)
    if (intent.negated or intent.conflict or intent.inherited_subject or
        intent.inherited_place or intent.actor_ref or intent.lights!=('day',) or
        set(intent.weather)-{'dry'}):
        return None
    words=set(WORDS.findall(norm(text)))
    possible=[]
    if (forced in FORCED['waterfall'] and intent.subjects==('waterfall',) and
        'mountain' in intent.places and set(intent.places)<={'mountain','forest'} and
        set(intent.actions)<={'flow'} and len(FALL_SUBJECT.findall(text))==1 and words<=WATERFALL):
        if not waterfall_guard(text) and waterfall_guard(alternatives[-1]):
            possible.append('waterfall')
    if (forced in FORCED['ocean'] and intent.subjects==('fishing_boat',) and
        intent.places==('sea',) and intent.actions==('move',) and len(BOAT_SUBJECT.findall(text))==1 and words<=OCEAN and
        not re.search(r'\bdry\s+(?:sea|ocean|waters?)\b',text,re.I) and
        not re.search(r'\bstill\b(?!\s+waters\b)',text,re.I)):
        if not ocean_guard(text) and ocean_guard(alternatives[-1]):
            possible.append('ocean')
    return possible[0] if len(possible)==1 else None
