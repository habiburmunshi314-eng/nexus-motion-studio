"""Strict Japanese rice-fish macro freshwater stream reconstruction; not generic fish."""
import re
ROUTE='medaka-freshwater-stream-v1'
def has(p,t):return bool(re.search(r'\b(?:'+p+r')\b',t,re.I))
SPEC=r'medaka|japanese rice fish|oryzias latipes'
FISH=r'fish|fishes|machh?li\w*|machhali\w*'
SWIM=r'swim\w*|tair\w*'
def claim(t):return has(SPEC,t) and has(SWIM,t)
def requested(t):
 req=(SPEC,FISH,SWIM,r'freshwater|fresh water|meeth[aei] paani',r'stream|creek|dhaara|dhara',r'shallow|chhoti|uthl[aei]',r'clear|saaf',r'daylight|morning|subah|din')
 reject=r'ocean|sea|marine|samund\w*|samudra|coral|reef|salt\s*water|brackish|aquarium|tank|pond|lake|deep|storm|flood|rain|night|raat|sunset|shaam|person|people|man|woman|child|crowd|aadmi|insaan|shark|predator|eat\w*|fishing|hunter|attack\w*|weapon\w*|net|death\w*|dead|no|not|without|bina|nahi|nahin|fast|rapid|turbulent'
 return all(has(p,t) for p in req) and not has(reject,t)
def fields(t,wet=False,group=0):
 if not requested(t):return None
 if wet:raise ValueError('Medaka route is gentle freshwater in daylight, no weather overlap')
 return {'medaka_route':ROUTE,'medaka_group':group,'scene':'medaka','forced':'freshwater','wet':False,'parked':False}
def eligible(q):
 for k in ('volcano_route','rbc_route','rain_route','autumn_route','windmill_route','market_cloth_route','civilian_aircraft','city_bus','civilian_ferry','bicycle_route','carriage_route','steam_rail','road_vehicle','waterfall_route','ocean_route','stationary_track','scenic_mist','scenic_forest','distant_stands','distant_relief','fictional_space','historical_town','quiet_city','coastal_interior','dune_illustration','rocketbox_version','rocketbox_clip','schwarzschild_route','far_fir','woodland_dressing','historical_fort','historical_library','fort_version','fort_fictional','fort_alias','library_version','library_fictional','alpine_version','alpine_fictional','tropical_version','tropical_fictional','bridge_version','bridge_clause','gait','gait_track','textured_lead','tevy_forest'):
  if q.get(k) is not None:return False
 return q.get('medaka_route')==ROUTE and type(q.get('medaka_group')) is int and q['medaka_group']>=0 and q.get('scene')=='medaka' and q.get('location')=='freshwater' and q.get('light')=='day' and q.get('action')=='default' and not q.get('wet') and not q.get('parked') and q.get('actor_profile') is None and q.get('crowd_count')==0 and q.get('camera') in ('push','arc','pull') and type(q.get('layout')) is int and 0<=q['layout']<=0xffffffff and type(q.get('frames')) is int and 1<=q['frames']<=181
