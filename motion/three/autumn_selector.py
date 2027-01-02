"""Narrow candidate opt-in for fictional dry daylight maple woodland leaves."""
import re
ROUTE='dry-autumn-maple-leaf-fall-v1'
def words(p,t):return bool(re.search(r'\b(?:'+p+r')\b',t,re.I))
def requested(text):
    req=(r'autumn|fall season|patjhad',r'maple|sugar maple',r'woodland|forest|grove|jungle|jangal',r'path|trail|raast\w*|rast\w*|pagdandi',r'leaves|leaf|patte|pattiyan',r'falling|fall|drift\w*|float\w*|gir\w*',r'daylight|morning|daytime|subah|din')
    reject=r'people|person|man|woman|child|crowd|bheed|aadmi|insaan|real|asli|storm|thunder|rain|baarish|wet|snow|winter|barf|night|raat|shaam|fire|burn\w*|war|hurricane|tornado|flowers?|petals?|nahi|nahin|not|no|without|bina'
    return all(words(p,text) for p in req) and not words(reject,text)
def claim(text):return words(r'autumn|fall season|patjhad',text) and words(r'maple|sugar maple',text) and words(r'leaves|leaf|patte|pattiyan',text)
def fields(text,wet=False,group=0):
    if not requested(text):return None
    if wet:raise ValueError('Autumn leaf route verifies dry daytime only')
    return {'autumn_route':ROUTE,'autumn_group':group,'scene':'autumn_leaf','forced':'forest','parked':False}
def eligible(q):
    for k in ('windmill_route','market_cloth_route','civilian_aircraft','city_bus','civilian_ferry','steam_rail','road_vehicle','waterfall_route','ocean_route','stationary_track','scenic_mist','scenic_forest','distant_stands','distant_relief','fictional_space','historical_town','quiet_city','coastal_interior','dune_illustration','rocketbox_version','rocketbox_clip','schwarzschild_route','far_fir','woodland_dressing','historical_fort'):
        if q.get(k) is not None:return False
    return q.get('autumn_route')==ROUTE and type(q.get('autumn_group')) is int and q['autumn_group']>=0 and q.get('scene')=='autumn_leaf' and q.get('location')=='forest' and q.get('light')=='day' and q.get('action')=='default' and not q.get('wet') and not q.get('parked') and q.get('actor_profile') is None and q.get('crowd_count')==0 and q.get('camera') in ('push','arc','pull') and type(q.get('layout')) is int and 0<=q['layout']<=0xffffffff and type(q.get('frames')) is int and 1<=q['frames']<=181
