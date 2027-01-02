"""Opt-in actor-free dry daylight woodland scanning route; no generic replacement."""
import math,re
VERSION='woodland-scans-v1'
DAYLIGHT='woodland-daylight-sh-v1'
DAY_COEFF=[[1.40494345, 1.57377669, 2.09539249], [0.5066664, 0.84584851, 1.58750646], [0.16641861, 0.19050135, 0.24947605], [0.13295321, 0.15517828, 0.21907019], [0.14745525, 0.17292225, 0.24766077], [0.17121569, 0.20507891, 0.28319886], [-0.01771699, -0.05423324, -0.14226427], [0.08774425, 0.09202962, 0.10416565], [-0.06956432, -0.13137042, -0.28121365]]
DAY_SHA='e27abb53a2e14b1d791b43c182a7e86261e16cf4a284becb8904cf335c34a624'
PATTERNS={
 'log':r'fallen (?:logs?|trunks?|trees?)|deadwood|dead (?:tree )?trunks?|gire hue ped|gira hua tana',
 'rock':r'mossy (?:rocks?|stones?|boulders?)|kaai wale patthar',
 'stump':r'(?:tree )?stumps?|ped ka thunth',
}
POS={k:re.compile(r'\b(?:'+v+r')\b',re.I) for k,v in PATTERNS.items()}
NEG=re.compile(r'\b(?:tropical|amazon|rainforest|rain|wet|swamp|marsh|snow|desert|barren|treeless|night|man|men|woman|women|boy|girl|child|children|people|person|human|traveller|traveler|hiker|hunter|explorer|admi|aadmi|ladka|ladki|insaan|walking|running|crowd|bheed|no|without|not|nahi|nahin)\b',re.I)
TRIS=[11000,10996,5000,10589,16548,8994,83128,41046]
def woodland_eligible(q):
 return bool(q.get('location')=='forest' and q.get('scene')=='forest' and q.get('light')=='day' and q.get('camera') in ('push','arc','pull') and q.get('actor_profile') is None and q.get('crowd_count')==0 and not any(q.get(k) for k in ('wet','parked','tevy_forest','moss_forest','distant_relief','scenic_mist','far_fir','scenic_forest')))
def focus(text):
 found=[(m.start(),k) for k,r in POS.items() if (m:=r.search(text))]
 return min(found)[1] if found else None
def select_woodland_dressing(shots,key):
 groups={}
 blocked_layouts={q.get('layout') for q in shots if not woodland_eligible(q) or NEG.search(q.get('text',''))}
 for q in shots:groups.setdefault(key(q),[]).append(q)
 for group in groups.values():
  if not all(woodland_eligible(q) and q.get('layout') not in blocked_layouts for q in group):continue
  text=' '.join(q.get('text','') for q in group)
  first=focus(text)
  if first and not NEG.search(text):
   for q in group:q.update(woodland_dressing=VERSION,woodland_daylight=DAYLIGHT,woodland_focus=focus(q.get('text','')) or first)
 return shots
def validate_woodland_dressing(q,backend):
 if q.get('woodland_daylight') is not None and (q.get('woodland_daylight')!=DAYLIGHT or q.get('woodland_dressing')!=VERSION or not woodland_eligible(q)):raise ValueError('Unsupported woodland daylight route')
 if q.get('woodland_dressing') is not None or q.get('woodland_focus') is not None:
  if not woodland_eligible(q) or q.get('woodland_dressing')!=VERSION or q.get('woodland_focus') not in POS or backend not in ('mixed','procedural'):raise ValueError('Unsupported woodland scan route')
def _num(v,lo,hi):
 return type(v) in (float,int) and math.isfinite(v) and lo<=v<=hi
def verify_woodland_dressing(q,meta):
 validate_woodland_dressing(q,'mixed')
 if meta.get('woodland_daylight')!=q.get('woodland_daylight'):raise ValueError('Missing or unrequested woodland daylight')
 if q.get('woodland_daylight'):
  cfg=(meta.get('dressing') or {}).get('dressingDaylightConfig') or {}
  expected={'version':DAYLIGHT,'hemi':1.38,'sun':2.65,'groundHex':'8a806c','probe':1,'fog':.007,'baseHemi':2.1,'baseSun':3.3,'baseFog':.004,'coeff':DAY_COEFF,'sourceSha':DAY_SHA,'shadowMap':[1024,1024]}
  if cfg!=expected:raise ValueError('Missing exact bounded woodland daylight configuration')
 elif (meta.get('dressing') or {}).get('dressingDaylightConfig') is not None:raise ValueError('Unrequested woodland daylight configuration')
 if not q.get('woodland_dressing'):
  if any(meta.get(k) is not None for k in ('woodland_dressing','woodland_focus','dressing')):raise ValueError('Unrequested woodland dressing')
  return None
 d=meta.get('dressing') or {};rows=d.get('dressingRows');protos=d.get('dressingPrototypes')
 if meta.get('woodland_dressing')!=VERSION or meta.get('woodland_focus')!=q['woodland_focus'] or d.get('dressingVersion')!=VERSION or (d.get('dressingCount'),d.get('dressingLogs'),d.get('dressingStumps'),d.get('dressingRocks'))!=(21,2,3,16):raise ValueError('Missing native woodland scan proof')
 if not isinstance(rows,list) or len(rows)!=21 or not isinstance(protos,list) or [p.get('tris') for p in protos]!=TRIS:raise ValueError('Exact scan geometry missing')
 if sorted(r.get('kind') for r in rows)!=['log']*2+['rock']*16+['stump']*3:raise ValueError('Wrong scan mix')
 for r in rows:
  if not all(_num(r.get(k),lo,hi) for k,lo,hi in [('x',-19,19),('z',-49,9),('scale',.2,1.2),('lo',-.22,.14),('hi',-.22,.14),('clearance',.42,40),('treeClearance',.55,100),('contact',4,40),('meshBelow',-3,-.025),('meshAbove',.12,3),('rayProbes',4,40)]):raise ValueError('Grounded scan placement evidence invalid')
 if not _num(d.get('dressingTriangles'),400000,525000) or d.get('dressingTriangles')!=sum({p['name']:p['tris'] for p in protos}.get(r['name'],0) for r in rows):raise ValueError('Scan budget/variant mismatch')
 for k,lo,hi in [('dressingGroundContacts',84,600),('dressingRayProbes',84,210),('dressingRayError',0,.0001),('dressingTrailClearance',.42,40),('dressingTreeClearance',.55,100),('dressingTreeAnchors',6,3000),('dressingMinGap',-.22,0),('dressingMaxGap',0,.14),('dressingBlockedGroundSamples',1,5000),('dressingGrassTested',10000,40000),('dressingGrassOverlap',0,0),('dressingCameraError',0,.10),('dressingCameraProbes',54,63)]:
  if not _num(d.get(k),lo,hi):raise ValueError('Invalid woodland '+k)
 sig=d.get('dressingLayoutHash')
 if not isinstance(sig,str) or not re.fullmatch(r'[0-9a-f]{8}',sig):raise ValueError('Missing stable actual scan layout hash')
 return (sig,d['dressingTriangles'],tuple((r['name'],r['x'],r['y'],r['z'],r['scale']) for r in rows))
