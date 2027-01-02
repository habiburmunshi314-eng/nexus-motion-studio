"""Strict source-only fictional colonial-style fortress courtyard candidate.
No claim of a named fort, exact architecture or historical event.
"""
import re,math
VERSION='modular-fort-courtyard-v1'
POS=re.compile(r'^(?:a |an )?(?:fictional|illustrative) (?:old |colonial )?stone (?:fort|fortress|castle) courtyard(?: with (?:an? )?(?:arched gate|ramparts))? in daylight[.!]?$',re.I)
NEG=re.compile(r'\b(?:no|not|without|nahi|nahin|modern|ruined|destroyed|war|battle|snow|rain|wet|night|people|person|crowd|army|soldiers?|man|woman|child|children|walking|running)\b',re.I)
def fort_requested(text):
 return isinstance(text,str) and POS.fullmatch(text.strip()) is not None and not NEG.search(text)
def _text_eligible(q):
 text=q.get('text','')
 if 'fort_alias' not in q:return bool(POS.search(text.strip()) and not NEG.search(text))
 try:
  from .explicit_route_aliases import fort_alias_eligible
  from .scene_registry import PRIMARY_ROUTE_FLAGS
 except ImportError:
  from explicit_route_aliases import fort_alias_eligible
  from scene_registry import PRIMARY_ROUTE_FLAGS
 if any(q.get(k) is not None for k in PRIMARY_ROUTE_FLAGS-{'fort_version','fort_fictional','fort_alias'}):return False
 return fort_alias_eligible(text,q.get('fort_alias'),fort_requested)
def eligible(q):
 return bool(q.get('scene')=='card' and q.get('location')=='card' and q.get('light')=='day' and q.get('actor_profile') is None and q.get('crowd_count')==0 and not q.get('wet') and not q.get('parked') and q.get('camera') in ('push','arc','pull') and type(q.get('layout')) is int and 0<=q['layout']<=0xffffffff and type(q.get('frames')) is int and 1<=q['frames']<=151 and _text_eligible(q))
def select_fort(shots):
 for q in shots:
  if eligible(q):q['fort_version']=VERSION;q['fort_fictional']=True
 return shots
def verify_fort(q,report):
 if q.get('fort_version')!=VERSION or q.get('fort_fictional') is not True or not eligible(q):raise ValueError('Unsupported fictional fort version or context')
 meta=report.get('meta',{});rows=report.get('rows')
 if (meta.get('version'),meta.get('fixtures'),meta.get('sourceTriangles'),meta.get('triangles'),meta.get('ground'))!=(VERSION,16,28218,34150,0) or type(meta.get('aperture')) is not int or not 12<=meta['aperture']<=15 or not isinstance(rows,list) or len(rows)!=16:raise ValueError('Unexpected exact fort topology/doorway evidence')
 for r in rows:
  if not r['name'].startswith(('wall_','tower_')) or not all(math.isfinite(float(x)) for x in r['min']+r['max']) or abs(r['min'][1]+.012)>.001 or r['max'][1]<5:raise ValueError('Ungrounded fort module')
 if report.get('probes')!=144 or not 0<=report.get('error',99)<=.001:raise ValueError('Fort placement failed rendered-ground probes')
 return tuple((r['name'],r['x'],r['z'],r['scale']) for r in rows)

def verify_frame(q,i,res):
 if res.get('fort_version')!=VERSION or res.get('fort_seed')!=q['layout'] or res.get('actor') is not None or res.get('triangles',0)<30000 or res.get('fort_frame')!=i:raise ValueError('Invalid native fort frame')
 p=i/max(1,q['frames']-1);view={'push':0,'arc':1,'pull':2}[q['camera']];p=1-p if q['camera']=='pull' else p
 eye=[[4,2.7,22],[0,2.1,15],[7,12,2]][view]
 expected=[eye[0]+.6*p,eye[1]+.1*p,eye[2]-.9*p]
 if len(res.get('view',[]))!=3 or max(abs(a-b) for a,b in zip(res['view'],expected))>1e-6:raise ValueError('Invalid bounded fort camera')
 return (i,*expected)
