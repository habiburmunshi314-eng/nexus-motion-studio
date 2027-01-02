"""Strict fictional natural volcanic mountain at dusk, no named event or harm."""
import re
ROUTE='fictional-volcanic-mountain-dusk-v1'
def has(p,t):return bool(re.search(r'\b(?:'+p+r')\b',t,re.I))
VOL=r'volcan\w*|jwalamukhi|jwala mukhi'
ERUPT=r'erupt\w*|eruption\w*|nikal\w*|phat\w*'
def claim(t):return has(VOL,t) and has(ERUPT,t) and has(r'lava|molten lava',t)
def requested(t):
 req=(VOL,ERUPT,r'lava|molten lava',r'ash|smoke|raakh|rakh|dhua\w*',r'mountain|pahad\w*|pahaad\w*',r'dusk|twilight|sunset|shaam',r'fictional|imagined|imaginary|kalpanik')
 reject=r'people|person|man|woman|child|crowd|bheed|aadmi|insaan|victim\w*|casualt\w*|injur\w*|death\w*|kill\w*|evacuat\w*|town|city|village|gaon|sheher|weapons?|missile\w*|bomb\w*|attack\w*|war|battle|real|asli|actual|historic\w*|vesuvius|pompeii|krakatoa|etna|kilauea|mauna loa|st helens|tambora|pinatubo|iceland|hawaii|eruption of|mount fuji|merapi|sakurajima|rain|storm|snow|night|raat|nahi|nahin|no|not|without|bina'
 return all(has(p,t) for p in req) and not has(reject,t)
def fields(t,wet=False,group=0):
 if not requested(t):return None
 if wet:raise ValueError('Fictional volcano route is dry dusk only')
 return {'volcano_route':ROUTE,'volcano_group':group,'scene':'volcano','forced':'mountain','wet':False,'parked':False}
def eligible(q):
 for k in ('rbc_route','rain_route','autumn_route','windmill_route','market_cloth_route','civilian_aircraft','city_bus','civilian_ferry','bicycle_route','steam_rail','road_vehicle','waterfall_route','ocean_route','stationary_track','scenic_mist','scenic_forest','distant_stands','distant_relief','fictional_space','historical_town','quiet_city','coastal_interior','dune_illustration','rocketbox_version','rocketbox_clip','schwarzschild_route','far_fir','woodland_dressing','historical_fort','historical_library','alpine_version','tropical_version'):
  if q.get(k) is not None:return False
 return q.get('volcano_route')==ROUTE and type(q.get('volcano_group')) is int and q['volcano_group']>=0 and q.get('scene')=='volcano' and q.get('location')=='mountain' and q.get('light')=='twilight' and q.get('action')=='default' and not q.get('wet') and not q.get('parked') and q.get('actor_profile') is None and q.get('crowd_count')==0 and q.get('camera') in ('push','arc','pull') and type(q.get('layout')) is int and 0<=q['layout']<=0xffffffff and type(q.get('frames')) is int and 1<=q['frames']<=181
