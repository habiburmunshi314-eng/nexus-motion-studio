"""Fail-closed script semantics for bounded civilian traditional windmill."""
import re
WINDMILL_ROUTE='mountain-historic-windmill-v1'
WINDMILL_WORDS=r'windmills?|wind mill|pawan chakki|pavan chakki|hawa (?:ki )?chakki'
def has(words,text):
    return bool(re.search(r'\b(?:'+words+r')\b',text,re.I))
def windmill_claim(text):
    return has(WINDMILL_WORDS,text)
def windmill_requested(text):
    # Match the complete story clause before caption splitting; scenery and
    # mechanism must be explicitly described, not inferred from unrelated words.
    require=(WINDMILL_WORDS,r'old|historic|historical|traditional|ancient|stone tower|purani|purana|prachin|paramparik',
             r'mountain\w*|hills?|pahad\w*|pahaad\w*|ghati|valley',
             r'meadow|green field|grassy field|maidan|ghaas ka maidan|khet',
             r'daylight|daytime|morning|subah|din',
             r'turn\w*|spin\w*|rotat\w*|ghoom\w*|ghum\w*|chal\w*')
    if not all(has(w,text) for w in require):return False
    reject=r'people|person|man|woman|child|boy|girl|aadmi|insaan|ladki|ladka|mahila|aurat|log|crowd|bheed|farmer|villagers?|modern|electric|turbines?|wind farm|storm|tornado|hurricane|rain|baarish|barish|wet|snow|barf|night|raat|shaam|sunset|fire|burn\w*|break\w*|broken|collapse\w*|stop\w*|stopped|brak\w*|war|battle|real|asli|netherlands|kinderdijk|zannse schans|la mancha|don quixote|watermill|water wheel|nahi|nahin|no|not|without|bina|two|three|many|multiple|do|teen|kai'
    return not has(reject,text)
def windmill_fields(text,wet=False,group=0):
    if not windmill_requested(text):return None
    if wet:raise ValueError('Historic windmill route requires dry daylight')
    return {'windmill_route':WINDMILL_ROUTE,'windmill_group':group,'scene':'windmill','forced':'mountain','parked':False}
def windmill_eligible(q):
    if any(q.get(k) is not None for k in ('market_cloth_route','civilian_aircraft','city_bus','steam_rail','road_vehicle','waterfall_route','ocean_route','stationary_track','scenic_mist','scenic_forest','distant_stands','distant_relief','fictional_space','historical_town','quiet_city','coastal_interior','dune_illustration','rocketbox_version','rocketbox_clip','schwarzschild_route','far_fir')):return False
    return (q.get('windmill_route')==WINDMILL_ROUTE and type(q.get('windmill_group')) is int and q['windmill_group']>=0 and
        q.get('scene')=='windmill' and q.get('location')=='mountain' and q.get('light')=='day' and q.get('action')=='default' and
        not q.get('wet') and not q.get('parked') and q.get('actor_profile') is None and q.get('crowd_count')==0 and
        q.get('camera') in ('push','arc','pull') and type(q.get('layout')) is int and 0<=q['layout']<=0xffffffff and
        type(q.get('frames')) is int and 1<=q['frames']<=151)
