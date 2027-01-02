"""Optional bounded NEXUS scenic mist selection/evidence (candidate only).

Call select_scenic_mist AFTER existing scenic mountain group tags are set,
before resolving routes. Do not enable for actors, rain, tropical/desert
scenes, or implicit/default atmosphere. Keep one immutable version per world.
"""
import re
MIST_VERSION='valley-density-v1'
MIST_PARAMS={'density':.0028,'scaleHeight':55,'aerial':.00175,'floorY':0}
POSITIVE=re.compile(r'\b(?:mist|misty|fog|foggy|valley haze|low haze|dhund|dhundh|dhoondh|kohra|kuhra)\b',re.I)
NEGATIVE=re.compile(r'\b(?:(?:no|not|without|free of|removed)\s+(?:\w+\s+){0,2}(?:mist|misty|fog|foggy|haze|dhundh?|dhoondh|kohra|kuhra)|(?:mist|misty|fog|foggy|haze|dhundh?|dhoondh|kohra|kuhra)[ -]?(?:free|nahi|nahin|none|cleared|gone|hat gay[ai]|nahi thi)|clear (?:sky|air|weather)|clear view)\b',re.I)
HARD_EXCLUDED=re.compile(r'\b(?:rain|rainy|storm|baarish|barish|toofan|tropical|amazon|snow|snowy|blizzard|barf|barren|desert|arid|banjar|registan)\b',re.I)
def mist_requested(text):
 return bool(isinstance(text,str) and POSITIVE.search(text) and not NEGATIVE.search(text) and not HARD_EXCLUDED.search(text))
def scenic_eligible(q):
 return bool(q.get('scenic_forest')=='tevy-stands-v1' and q.get('landscape_camera')=='arc-distance-v1' and q.get('distant_stands')=='temperate-stand-v1' and q.get('distant_relief')=='thermal-slope-v1' and q.get('scene') in ('mountain','forest','road') and q.get('location')=='mountain' and q.get('light')=='day' and q.get('camera') in ('push','arc','pull') and not q.get('wet') and q.get('actor_profile') is None and q.get('crowd_count')==0)
def select_scenic_mist(shots,world_key):
 """Set tag on a scene group only when explicit mist is requested; no change otherwise."""
 groups={}
 for q in shots:
  if scenic_eligible(q):groups.setdefault(world_key(q),[]).append(q)
 for group in groups.values():
  if mist_requested(' '.join(q.get('text','') for q in group)):
   for q in group:q['scenic_mist']=MIST_VERSION
 return shots
def validate_scenic_mist(q,backend):
 if q.get('scenic_mist') is None:return
 if q.get('scenic_mist')!=MIST_VERSION or backend not in ('mixed','procedural') or not scenic_eligible(q):raise ValueError('Unverified daylight valley mist route')
def verify_scenic_mist(q,meta):
 """Native renderer/shard evidence; exact opt-in params + actual material count."""
 requested=q.get('scenic_mist')
 actual=meta.get('scenic_mist')
 details=meta.get('mist')
 if requested is None:
  if actual is not None or details is not None:raise ValueError('Unrequested scenic mist')
  return
 validate_scenic_mist(q,'mixed')
 if actual!=MIST_VERSION or not isinstance(details,dict) or details.get('params')!=MIST_PARAMS or not isinstance(details.get('materials'),int) or isinstance(details.get('materials'),bool) or not 1<=details['materials']<=300:
  raise ValueError('Scenic mist metadata mismatch')
