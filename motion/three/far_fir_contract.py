"""Opt-in textured distant fir replacement: existing Tevy/broadleaf unchanged."""
import re,math
FIR_VERSION='yomotsu-lod2-v1'
POSITIVE=re.compile(r'\b(?:fir|firs|fir forest|conifer|conifers|coniferous)\b',re.I)
NEGATIVE=re.compile(r'\b(?:(?:no|not|without)\s+(?:\w+\s+){0,2}(?:fir|firs|conifers?|coniferous)|(?:fir|firs|conifers?)\s+(?:nahi|nahin|absent)|barren|treeless|tropical|rainforest|amazon|desert|snowy|snow)\b',re.I)
def far_fir_eligible(q):
 return bool(not q.get('scenic_mist') and q.get('scenic_forest')=='tevy-stands-v1' and q.get('landscape_camera')=='arc-distance-v1' and q.get('distant_stands')=='temperate-stand-v1' and q.get('distant_relief')=='thermal-slope-v1' and q.get('scene') in ('mountain','forest','road') and q.get('location')=='mountain' and q.get('light')=='day' and q.get('camera') in ('push','arc','pull') and not q.get('wet') and q.get('actor_profile') is None and q.get('crowd_count')==0)
def select_far_fir(shots,key):
 groups={}
 for q in shots:
  if far_fir_eligible(q):groups.setdefault(key(q),[]).append(q)
 for group in groups.values():
  text=' '.join(q.get('text','') for q in group)
  if POSITIVE.search(text) and not NEGATIVE.search(text):
   for q in group:q['far_fir']=FIR_VERSION
 return shots
def validate_far_fir(q,backend):
 if q.get('far_fir') is not None and (q['far_fir']!=FIR_VERSION or backend not in ('mixed','procedural') or not far_fir_eligible(q)):raise ValueError('Unsupported distant textured fir route')
def verify_far_fir(q,meta):
 if q.get('far_fir') is None:
  if meta.get('far_fir') is not None or meta.get('fir') is not None:raise ValueError('Unrequested far fir')
  return None
 validate_far_fir(q,'mixed');f=meta.get('fir',{});stand=meta.get('stands',{})
 if meta.get('far_fir')!=FIR_VERSION or f.get('firMode')!=FIR_VERSION:raise ValueError('Missing far fir version')
 n=f.get('firTrees');t=f.get('firTriangles');old=f.get('firOldTriangles');p=f.get('firPrototypes');species=stand.get('standSpecies')
 if not isinstance(n,int) or isinstance(n,bool) or n<10 or not isinstance(species,list) or len(species)!=2 or n!=species[0] or t!=n*168 or old!=n*446 or t>=old or not isinstance(p,list) or len(p)!=2:raise ValueError('Far fir triangle/placement evidence invalid')
 for i,row in enumerate(p):
  if row.get('seed')!=((q['layout']+[3841,4859][i])&0xffffffff) or row.get('lod')!=2 or row.get('tris')!=168 or row.get('vertices')!=207 or row.get('leafAlpha')!=.5 or not isinstance(row.get('leafMipLevels'),int) or row['leafMipLevels']<9:raise ValueError('Missing exact real LOD2 evidence')
  for k,lo,hi in [('top',13,16),('rootMin',-1,-.1),('scaledRadius',1.1,6.6),('maxRadius',2,12)]:
   v=row.get(k)
   if not isinstance(v,(int,float)) or isinstance(v,bool) or not math.isfinite(v) or not lo<v<hi:raise ValueError('Invalid native fir dimensions')
 return (n,t,old,tuple((r['seed'],r['tris'],r['vertices'],r['leafMipLevels']) for r in p))
