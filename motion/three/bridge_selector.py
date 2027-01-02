"""Exact literal short wooden footbridge crossing; same pinned adult walk."""
import re,math
VERSION='woodland-footbridge-v1'
DURATION=155
CLIPS=('Female_Adult_01','Male_Adult_01')
PATTERNS=(r'(?:an? adult |an? )?(?:man|woman) crosses (?:a |the )(?:short )?wooden footbridge in dry woodland daylight',
 r'(?:an? adult |an? )?(?:man|woman) walks across (?:a |the )wooden footbridge in dry woodland daylight',
 r'(?:subah|din mein) sookhe jungle mein (?:ek )?(?:aadmi lakdi ka pul paar karta hai|aurat lakdi ka pul paar karti hai|mahila lakdi ka pul paar karti hai)')
def requested(text):
 if not isinstance(text,str):return False
 norm=' '.join(text.strip().rstrip('.!?').casefold().split())
 return any(re.fullmatch(p,norm) for p in PATTERNS)
def eligible_tag(q):
 tag=q.get('bridge_version')
 if tag is None:return q.get('bridge_clause') is None
 try:
  from .scene_registry import PRIMARY_ROUTE_FLAGS
 except ImportError:
  from scene_registry import PRIMARY_ROUTE_FLAGS
 others=PRIMARY_ROUTE_FLAGS-{'rocketbox_version','rocketbox_group','rocketbox_clip','rocketbox_asset','bridge_version','bridge_clause'}
 if any(q.get(k) is not None for k in others):return False
 if q.get('context_binding') is not None:return False
 if tag!=VERSION or q.get('rocketbox_asset') not in CLIPS or q.get('rocketbox_frames')!=DURATION or q.get('rocketbox_clip')!='walk' or not requested(q.get('bridge_clause')):return False
 # Original clause must agree with exact sex and contain each literal caption
 a=q.get('actor_profile') or {};text=' '.join(q['bridge_clause'].casefold().split())
 female=bool(re.search(r'\b(?:woman|aurat|mahila)\b',text))
 words=q['bridge_clause'].split();n=math.ceil(len(words)/10)
 captions=[' '.join(words[i*len(words)//n:(i+1)*len(words)//n]) for i in range(n)]
 return a.get('female') is female and q.get('text') in captions
def verify_group(shots):
 if not shots:return
 items=[q for q in shots if q.get('bridge_version') is not None]
 if not items:return
 if len(items)!=len(shots) or any(not eligible_tag(q) or q['bridge_clause']!=items[0]['bridge_clause'] for q in items):raise ValueError('Conflicting bridge crossing group')
 words=items[0]['bridge_clause'].split();n=math.ceil(len(words)/10)
 captions=[' '.join(words[i*len(words)//n:(i+1)*len(words)//n]) for i in range(n)]
 if [q['text']for q in items]!=captions:raise ValueError('Incomplete exact crossing captions')
 durations=[(i+1)*DURATION//n-i*DURATION//n for i in range(n)]
 actual=[q['frames']for q in items]
 if actual!=durations and (any(x>12 for x in actual) or len(set(actual))!=1):raise ValueError('Incomplete exact crossing clock')

