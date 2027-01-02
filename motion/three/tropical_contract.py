"""Only explicitly generic fictional tropical valley panorama, no people/event.
Botanical model forms are illustrative, not a scientific paleobotanical claim.
"""
import math,re
VERSION='tropical-valley-v5.3'
POS=re.compile(r'^(?:a |an )?(?:(?:(?:fictional|illustrative) )(?:prehistoric )?|(?:generic|lush) )?tropical (?:jungle|rainforest) valley panorama in daylight[.!]?$',re.I)
def eligible(q):
 return bool(q.get('scene')=='mountain' and q.get('location')=='mountain' and q.get('light')=='day' and q.get('actor_profile') is None and q.get('crowd_count')==0 and not q.get('wet') and not q.get('parked') and q.get('camera') in ('push','arc','pull') and type(q.get('layout')) is int and 0<=q['layout']<=0xffffffff and type(q.get('frames')) is int and 1<=q['frames']<=151 and POS.fullmatch(q.get('text','').strip()))
def select_tropical(shots):
 for q in shots:
  if eligible(q):
   q['tropical_version']=VERSION;q['tropical_fictional']=True
   # This opt-in route is separate from generic mountain/temperate dressing.
   for k in ('distant_relief','distant_stands','scenic_forest','landscape_camera','scenic_mist','far_fir'):q.pop(k,None)
 return shots
def _finite(v,lo,hi):return type(v) in (int,float) and math.isfinite(v) and lo<=v<=hi
def verify_tropical(q,m):
 if not eligible(q) or q.get('tropical_version')!=VERSION or q.get('tropical_fictional') is not True or m.get('actor') is not None or m.get('version')!=VERSION or m.get('seed')!=q['layout'] or m.get('groundVertices')!=101382 or m.get('groundTriangles')!=201480 or m.get('canopyVertices')!=113796 or m.get('distinctRidges')!=16 or m.get('sourceCount')!=8 or m.get('foliageBake') is not True or m.get('foliageBakeSize')!=384 or m.get('silhouetteBakes')!=3:raise ValueError('Missing tropical panorama source geometry')
 if not _finite(m.get('min'),-20,100) or not _finite(m.get('max'),600,1900) or m['max']-m['min']<600 or not _finite(m.get('canopyTriangles'),185000,220000) or not _finite(m.get('groundProbes'),40,50) or not _finite(m.get('anchorMaxError'),0,.001) or not _finite(m.get('licensedGroundProbes'),45,65) or not _finite(m.get('licensedMaxAnchorError'),0,.001) or not _finite(m.get('distantGroundProbes'),25,28) or not _finite(m.get('distantMaxGroundError'),0,.001):raise ValueError('Invalid confirmed tropical terrain roots')
 d=m.get('riverDepthRange',[])
 if not isinstance(d,list) or len(d)!=2 or not _finite(d[0],-.5,3) or not _finite(d[1],1,8) or d[0]>d[1] or m.get('riverMeshSamples')!=1665 or m.get('riverTriangles')!=2216:raise ValueError('Invalid actual generic river bed')
 if m.get('figTrees')!=98 or m.get('understory')!=52 or not _finite(m.get('vineSupports'),3,10) or m.get('realCount')!=150+m['vineSupports'] or not _finite(m.get('licensedTriangles'),800000,1100000) or not _finite(m.get('distantTreeRoots'),1000,12000) or m.get('distantFoliageCards')!=m['distantTreeRoots'] or m.get('distantFoliageTriangles')!=2*m['distantTreeRoots']:raise ValueError('Missing exact near botanical or distant foliage LOD proof')
 return tuple(m[k] if k!='riverDepthRange' else tuple(m[k]) for k in ('seed','groundVertices','groundTriangles','canopyTriangles','min','max','riverDepthRange','figTrees','understory','vineSupports','licensedTriangles','distantTreeRoots','distantFoliageTriangles'))
def verify_frame(q,i,r):
 if r.get('actor') is not None or r.get('tropicalFrame')!=i or r.get('tropicalVersion')!=VERSION or r.get('tropicalSeed')!=q['layout'] or not _finite(r.get('triangles'),410000,1600000):raise ValueError('Missing tropical frame')
 c=r.get('tropicalCamera',{});eye=c.get('eye',[]);target=c.get('target',[]);h=c.get('ground');p=i/max(1,q['frames']-1);v=p*p*(3-2*p);a,b,d,e={'push':[-10,115,8,86],'arc':[-29,103,30,103],'pull':[16,83,-7,125]}[q['camera']]
 x=a+(d-a)*v;z=b+(e-b)*v
 if len(eye)!=3 or len(target)!=3 or not _finite(h,-20,150) or not _finite(c.get('clearance'),63.999,64.001) or any(abs(a-b)>.001 for a,b in zip(eye,[x,h+64,z])) or any(abs(a-b)>1e-6 for a,b in zip(target,[x*.2+15,73,-560])):raise ValueError('Invalid actual tropical terrain-camera clearance')
 return {'frame':i,'camera':c,'triangles':r['triangles']}
