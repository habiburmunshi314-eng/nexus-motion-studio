"""Strict unnamed fictional alpine snowy panorama, no human/event."""
import math,re
VERSION='alpine-snow-v1'
POS=re.compile(r'^(?:a |an )?(?:(?:generic|fictional|illustrative) )?(?:snowy (?:alpine )?mountain|alpine snow) panorama in daylight[.!]?$',re.I)
def eligible(q):
 return bool(q.get('scene')=='ice' and q.get('location')=='ice' and q.get('light')=='day' and q.get('actor_profile') is None and q.get('crowd_count')==0 and not q.get('wet') and not q.get('parked') and q.get('camera') in ('push','arc','pull') and type(q.get('layout')) is int and 0<=q['layout']<=0xffffffff and type(q.get('frames')) is int and 1<=q['frames']<=151 and POS.fullmatch(q.get('text','').strip()))
def select_alpine(shots):
 for q in shots:
  if eligible(q):q['alpine_version']=VERSION;q['alpine_fictional']=True
 return shots
def _finite(a,lo,hi):return type(a) in (int,float) and math.isfinite(a) and lo<=a<=hi
def verify_alpine(q,m):
 if not eligible(q) or q.get('alpine_version')!=VERSION or q.get('alpine_fictional') is not True or m.get('actor') is not None or m.get('version')!=VERSION or m.get('seed')!=q['layout'] or m.get('grid')!=[310,264] or m.get('vertices')!=81840 or m.get('triangles')!=162534 or m.get('peaks')!=13:raise ValueError('Missing alpine terrain geometry proof')
 if not _finite(m.get('minHeight'),-25,120) or not _finite(m.get('maxHeight'),400,1490) or m['maxHeight']-m['minHeight']<400 or not _finite(m.get('steepVertices'),1000,40000) or not _finite(m.get('snowVertices'),1000,80000):raise ValueError('Invalid rendered alpine relief')
 return tuple(m[k] for k in ('seed','vertices','triangles','minHeight','maxHeight','steepVertices','snowVertices'))
def verify_frame(q,i,r):
 if r.get('actor') is not None or r.get('alpineFrame')!=i or r.get('alpineVersion')!=VERSION or r.get('alpineSeed')!=q['layout'] or r.get('triangles',0)<162534:raise ValueError('Missing alpine frame')
 c=r.get('alpineCamera',{});eye=c.get('eye',[]);target=c.get('target',[]);h=c.get('cameraGround')
 p=i/max(1,q['frames']-1);v=p*p*(3-2*p);a,b,d,e={'push':[-75,180,-30,130],'arc':[-100,150,100,150],'pull':[32,115,48,190]}[q['camera']]
 x=a+(d-a)*v;z=b+(e-b)*v
 if len(eye)!=3 or len(target)!=3 or not _finite(h,-25,1200) or c.get('clearance')!=95 or any(abs(a-b)>1e-6 for a,b in zip(eye,[x,h+95,z])) or any(abs(a-b)>1e-6 for a,b in zip(target,[x*.13,165,-740])):raise ValueError('Invalid actual terrain-ray camera')
 return {'frame':i,'camera':c,'triangles':r['triangles']}
