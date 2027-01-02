"""Independent exact mesh and impact evidence for narrow rainy forest trail."""
import math,re,json
from rain_selector import eligible,ROUTE
PINS={'0':'d547bb9c13356e0fa67bbc7e1a344b602d43aabe8afe93f7adfbffd74179449d','2':'9fb13ffb72b026e824dc747a6d49bf6a842450404b06a78fd9df05c4e965128b'}
def num(v,a,b=None):return type(v) in (int,float) and math.isfinite(v) and v>=a and (b is None or v<=b)
def verify_meta(q,m):
 if not eligible(q) or m.get('world')!=json.dumps([ROUTE,q['layout']],separators=(',',':')) or m.get('seed')!=q['layout'] or m.get('actor') is not None or m.get('pins')!=PINS or m.get('near')!=4 or m.get('far')!=25 or m.get('drops')!=480 or m.get('pools')!=6 or m.get('distantTriangles')!=24400 or m.get('groundProbes')!=136 or not num(m.get('maxSurfaceError'),0,1e-5):raise ValueError('Rain route exact asset/ground mismatch')
 return m
def verify_state(q,f,r):
 if type(f) is not int or not 0<=f<=180 or r.get('n')!=f or r.get('tick')!=4*f or any(type(r.get(k)) is not int or r[k]<0 for k in ('impactTotal','waterHits','dryHits')) or r['impactTotal']!=r['waterHits']+r['dryHits'] or not num(r.get('maxContactError'),0,1e-5) or not num(r.get('maxSpeed'),0,8) or not num(r.get('motion'),0,480*8*6.01) or not num(r.get('minGap'),-1e-6,12) or not isinstance(r.get('pose'),str) or not re.fullmatch(r'[a-f0-9]{64}',r['pose']):raise ValueError('Rain impact/flight state mismatch')
 return r
def verify_boundary(q,f,r):return verify_state(q,f,r)['pose']
def render_row(q,f,r,m):
 verify_meta(q,m);verify_state(q,f,r)
 if r.get('frame')!=f or r.get('seed')!=q['layout'] or r.get('actor') is not None or not num(r.get('actualDropMin'),-1e-6,12) or not num(r.get('impactGroundError'),0,1e-5) or not num(r.get('ringVertices'),0,50000) or not num(r.get('ringCount'),0,r['waterHits']) or not num(r.get('splashVertices'),0,5000) or not num(r.get('triangles'),150000):raise ValueError('Rain visible mesh and impact evidence missing')
 return {k:r[k] for k in ('n','tick','impactTotal','waterHits','dryHits','maxContactError','maxSpeed','motion','minGap','pose','actualDropMin','impactGroundError','ringVertices','ringCount','splashVertices')}
def step(a,b):
 if b['n']!=a['n']+1 or b['tick']!=a['tick']+4 or any(b[k]<a[k] for k in ('impactTotal','waterHits','dryHits','maxContactError','maxSpeed','motion')) or b['motion']-a['motion']>480*8/30+.01:raise ValueError('Rain timeline discontinuity')
 return True
