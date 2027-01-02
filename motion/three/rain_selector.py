"""Fail-closed generic gentle rain and reflective puddles on empty woodland path."""
import re
ROUTE='gentle-overcast-woodland-rain-v1'
# Actual native 1080p review found black reflection surfaces despite physics pass.
# Keep this fail-closed until a repaired reflected-water image is verified.
VISUAL_APPROVED=False
def has(p,t):return bool(re.search(r'\b(?:'+p+r')\b',t,re.I))
RAIN=r'rain|raining|rainfall|baarish|barish|boond\w*'
FOREST=r'forest|woodland|grove|woods|jungle|jangal'
PATH=r'path|trail|raast\w*|rast\w*|pagdandi'
POOLS=r'puddles?|water puddles?|pani ke gaddhe|paani ke gaddhe'
def claim(t):return all(has(p,t) for p in (RAIN,FOREST,PATH,POOLS))
def requested(t):
 if not VISUAL_APPROVED:return False
 req=(RAIN,FOREST,PATH,POOLS,r'gentle|light rain|drizzle|halki|halka|dheemi',r'empty|quiet|deserted|khaali|khali|sunsaan',r'overcast|cloudy|clouds?|baadal|badal',r'daylight|daytime|morning|subah|din')
 reject=r'people|person|man|woman|child|crowd|bheed|aadmi|insaan|storm|thunder|lightning|flood|monsoon|hurricane|tornado|toofan|bijli|heavy|snow|winter|barf|night|raat|shaam|fire|burn\w*|war|real|asli|nahi|nahin|not|no|without|bina'
 return all(has(p,t) for p in req) and not has(reject,t)
def fields(t,group=0):
 if not requested(t):return None
 return {'rain_route':ROUTE,'rain_group':group,'scene':'rain_path','forced':'forest','wet':True,'parked':False}
def eligible(q):
 if not VISUAL_APPROVED:return False
 for k in ('autumn_route','windmill_route','market_cloth_route','civilian_aircraft','city_bus','civilian_ferry','bicycle_route','steam_rail','road_vehicle','waterfall_route','ocean_route','stationary_track','scenic_mist','scenic_forest','distant_stands','distant_relief','fictional_space','historical_town','quiet_city','coastal_interior','dune_illustration','rocketbox_version','rocketbox_clip','schwarzschild_route','far_fir','woodland_dressing','historical_fort'):
  if q.get(k) is not None:return False
 return q.get('rain_route')==ROUTE and type(q.get('rain_group')) is int and q['rain_group']>=0 and q.get('scene')=='rain_path' and q.get('location')=='forest' and q.get('light')=='day' and q.get('action')=='default' and q.get('wet') is True and not q.get('parked') and q.get('actor_profile') is None and q.get('crowd_count')==0 and q.get('camera') in ('push','arc','pull') and type(q.get('layout')) is int and 0<=q['layout']<=0xffffffff and type(q.get('frames')) is int and 1<=q['frames']<=181
