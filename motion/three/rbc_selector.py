"""Narrow educational, nonclinical RBC flow through generic capillary."""
import re
ROUTE='scientific-rbc-capillary-flow-v1'
def has(p,t):return bool(re.search(r'\b(?:'+p+r')\b',t,re.I))
RBC=r'red blood cells?|erythrocytes?|rbc|rbcs|khoon ki laal koshika\w*|laal rakt koshika\w*|laal khoon ki koshika\w*'
CAP=r'capillar(?:y|ies)|keshika\w*'
FLOW=r'flow\w*|pass\w*|travel\w*|move\w*|beht\w*|bah\w*|guzar\w*'
ILL=r'scientific illustration|scientific model|educational illustration|educational model|illustrat\w*|visuali[sz]\w*|vaigyanik model|vigyanik illustration'
def claim(t):return all(has(p,t) for p in (RBC,CAP,FLOW))
def requested(t):
 reject=r'patient|diagnos\w*|disease|treatment|medicine|medication|surgery|surgical|cancer|clot|patholog\w*|infection|blocked|blockage|ruptur\w*|bleed\w*|injur\w*|anemia|anaemia|sickle|stroke|heart attack|actual footage|real footage|live microscope|biopsy|actual patient|nahi|nahin|no|not|without|bina'
 return claim(t) and has(ILL,t) and not has(reject,t)
def fields(t,group=0):
 if not requested(t):return None
 return {'rbc_route':ROUTE,'rbc_group':group,'scene':'rbc','forced':'card','wet':False,'parked':False}
def eligible(q):
 for k in ('rain_route','autumn_route','windmill_route','market_cloth_route','civilian_aircraft','city_bus','civilian_ferry','bicycle_route','steam_rail','road_vehicle','waterfall_route','ocean_route','stationary_track','scenic_mist','scenic_forest','distant_stands','distant_relief','fictional_space','historical_town','quiet_city','coastal_interior','dune_illustration','rocketbox_version','rocketbox_clip','schwarzschild_route','far_fir','woodland_dressing','historical_fort','alpine_version'):
  if q.get(k) is not None:return False
 return q.get('rbc_route')==ROUTE and type(q.get('rbc_group')) is int and q['rbc_group']>=0 and q.get('scene')=='rbc' and q.get('location')=='card' and q.get('light')=='day' and q.get('action')=='default' and not q.get('wet') and not q.get('parked') and q.get('actor_profile') is None and q.get('crowd_count')==0 and q.get('camera') in ('push','arc','pull') and type(q.get('layout')) is int and 0<=q['layout']<=0xffffffff and type(q.get('frames')) is int and 1<=q['frames']<=181
