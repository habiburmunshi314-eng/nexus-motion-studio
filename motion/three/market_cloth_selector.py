"""Fail-closed semantic selector for the bounded fictional market cloth route.

Classifies fabric roles from complete clauses, not individual caption cuts.
A generic cloth or flag is not sufficient. Indoor curtains are identified but
never routed to the historical market or claimed as rendered.
"""
import re
MARKET_CLOTH_ROUTE='historical-market-cloth-v1'
AWNING_WORDS=r'awnings?|canop(?:y|ies)|valances?|market tent(?:s)?|shamiyan[ae]|shamian[ae]|shaamiyan[ae]|kapde ki chhat'
BANNER_WORDS=r'banners?|hanging merchant cloth|hanging cloth sign|latakt[ae] kapde ke nishan|latakt[ae] kapde ke patak[ae]'
CURTAIN_WORDS=r'curtains?|drapes?|pard[ae]|purd[ae]'
def has(words,text):
    return bool(re.search(r'\b(?:'+words+r')\b',text,re.I))
def requested_fabric_roles(text):
    return tuple(sorted(k for k,w in (('awning',AWNING_WORDS),('banner',BANNER_WORDS),('curtain',CURTAIN_WORDS)) if has(w,text)))
def market_cloth_claim(text):
    """True only if explicit textile+market terms are both present; used to hold unsupported lab requests, not unrelated scripts."""
    return bool(requested_fabric_roles(text)) and has(r'market(?:place)?|bazaar|bazar|baazaar|haat|mandi',text)
def market_cloth_roles(text):
    """Return sorted roles only for the generic dry unoccupied daytime historical market in the lab."""
    roles=requested_fabric_roles(text)
    if not roles or 'curtain' in roles:return ()
    requires=(r'fictional|imagined|imaginary|kalpanik|kalpnik',r'empty|unoccupied|deserted|khaali|khali|sunsaan',
       r'medieval|historical|old world|madhyakaleen|madhyakalin|purana|purane|purani',
       r'market(?:place)?|bazaar|bazar|baazaar|haat|mandi',r'daylight|daytime|morning|subah|din')
    if not all(has(w,text) for w in requires):return ()
    # No crowd/person/weather/identity/violent or unsupported motions in this route.
    reject=r'asli|real|modern|aadhunik|night|raat|shaam|sunset|rain|wet|baarish|barish|storm|snow|war|battle|soldier|army|military|national|political|religious|flag|crowd|bheed|log|people|aadmi|insaan|ladki|ladka|man|woman|child|girl|boy|vehicle|gaadi|car|vendors?|sellers?|buyers?|customers?|walking|running|walk|run|open(?:s|ing)?|close(?:s|ing)?|tear(?:s|ing)?|burn(?:s|ing)?|nahi|nahin|no|not|without|bina'
    if has(reject,text):return ()
    return roles
def market_fields(text,*,wet=False,group=0):
    roles=market_cloth_roles(text)
    if not roles:return None
    if wet:raise ValueError('Market cloth route requires dry daytime')
    return {'market_cloth_route':MARKET_CLOTH_ROUTE,'market_cloth_roles':list(roles),'market_cloth_group':group,'historical_town':True,'scene':'city','forced':'city','parked':False}
def market_eligible(q):
    roles=q.get('market_cloth_roles')
    if any(q.get(k) for k in ('steam_rail','rail_group','waterfall_route','ocean_route','road_vehicle','stationary_track','scenic_mist','scenic_forest','distant_stands','distant_relief','quiet_city','dune_illustration','coastal_interior','fictional_space')):return False
    return (q.get('market_cloth_route')==MARKET_CLOTH_ROUTE and roles in (['awning'],['banner'],['awning','banner']) and
        type(q.get('market_cloth_group')) is int and q['market_cloth_group']>=0 and q.get('historical_town') is True and
        q.get('scene')=='city' and q.get('location')=='city' and q.get('light')=='day' and
        q.get('action','default')=='default' and q.get('camera') in ('push','arc','pull') and not q.get('wet') and not q.get('parked') and
        q.get('actor_profile') is None and q.get('crowd_count')==0 and type(q.get('layout')) is int and 0<=q['layout']<=0xffffffff and
        type(q.get('frames')) is int and 1<=q['frames']<=120)
