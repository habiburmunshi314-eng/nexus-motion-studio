"""Exact source/geometry and physically bounded skinned freshwater fish proof."""
import re,math,json
from pathlib import Path
try:from .medaka_selector import ROUTE,eligible
except ImportError:from medaka_selector import ROUTE,eligible
PINS=json.loads((Path(__file__).resolve().parent/'medaka_pins.json').read_text())
def num(v,a,b=None):return type(v) in (int,float) and math.isfinite(v) and v>=a and (b is None or v<=b)
def sha(v):return isinstance(v,str) and re.fullmatch(r'[a-f0-9]{64}',v) is not None
def verify_meta(q,m):
 if not eligible(q) or m.get('world')!=json.dumps([ROUTE,q['layout']],separators=(',',':')) or m.get('seed')!=q['layout'] or m.get('actor') is not None or m.get('assetHash')!=PINS['model']['sha256'] or m.get('vertices')!=11998 or m.get('triangles')!=10242 or m.get('bones')!=39 or m.get('tracks')!=117 or not num(m.get('clipDuration'),7.08,7.084) or m.get('fishCount')!=3 or m.get('tailVertices')!=1257 or m.get('finVertices')!=1498 or m.get('headVertices')!=1703 or m.get('bedTriangles')!=93600 or not num(m.get('stoneCount'),900,1100) or m.get('plants')!=252 or not num(m.get('plantCorridor'),.075,.20) or m.get('flow')!=.018 or m.get('exactPins')!=PINS['pebbles']:raise ValueError('Medaka exact source, rig, freshwater geometry or license pins mismatch')
 return m
def verify_state(q,f,r):
 if type(f) is not int or not 0<=f<=180 or r.get('k')!=f*4 or not num(r.get('t'),0,6.0) or abs(r['t']-f/30)>1e-7 or not sha(r.get('pose')) or not num(r.get('minBed'),.025,.20) or not num(r.get('minWater'),.025,.20) or not num(r.get('minPairs'),.003,.20) or not num(r.get('minStone'),.015,.20) or not num(r.get('minPlant'),.004,.20):raise ValueError('Medaka exact per-frame clearance, clock or pose failed')
 p,b=r.get('p'),r.get('bounds')
 if not isinstance(p,list) or len(p)!=3 or not isinstance(b,list) or len(b)!=3:raise ValueError('Missing actual shoal geometry')
 for i,(v,bb) in enumerate(zip(p,b)):
  if not num(v.get('x'),-.25,.10) or not num(v.get('y'),.08,.17) or not num(v.get('z'),-.08,.07) or not num(v.get('vx'),-.035,-.01) or not num(v.get('swimX'),-.06,-.025) or abs(v['vx']-.018-v['swimX'])>1e-9 or not num(v.get('scale'),.79,1) or not num(v.get('clipOffset'),0,.71):raise ValueError('Fish current/path invalid')
  if not isinstance(bb,list) or len(bb)!=2 or any(not isinstance(x,list) or len(x)!=3 for x in bb) or any(not num(d,-1,1) for x in bb for d in x) or any(bb[1][j]<=bb[0][j] for j in range(3)) or not num(bb[1][0]-bb[0][0],.030,.055) or not num(bb[1][1]-bb[0][1],.004,.022) or not num(bb[1][2]-bb[0][2],.004,.025):raise ValueError('Fish actual skin bounds invalid')
 g=r.get('global')
 if not isinstance(g,dict) or g.get('actualVertexEvaluations')!=(4*f+1)*35994 or any(not num(g.get(k),a,b) for k,a,b in [('minBed',.025,.20),('minWater',.025,.20),('minPairs',.003,.20),('minStone',.015,.20),('minPlant',.004,.20),('maxStep',0,.0004),('maxTailRange',0,.02),('maxFinRange',0,.012),('maxHeadStep',0,.001),('maxTailStep',0,.002),('maxFinStep',0,.002)]) or any(g.get(k)!=4*f for k in ('movingTailTickCount','movingFinTickCount')):raise ValueError('Medaka missing intermediate skinned vertex/tail/fin continuity evidence')
 if f>0 and (not num(r.get('tailStep'),1e-6,.002) or not num(r.get('finStep'),1e-6,.002) or not num(g.get('maxTailRange'),1e-5,.02) or not num(g.get('maxFinRange'),1e-5,.012)):raise ValueError('Medaka static or missing body/fin motion')
 return r
def verify_boundary(q,f,r):return verify_state(q,f,r)['pose']
def verify_camera_position(q,r):
 # Native position comes from camera.getWorldPosition after actual camera matrix update.
 p=r['p'][0];view=q['camera'];dx,dz={'push':(-.009,.175),'arc':(-.045,.18),'pull':(-.026,.25)}[view]
 xyz=r.get('pos');direction=r.get('cameraDirection')
 if not isinstance(xyz,dict) or set(xyz)!=set(('x','y','z')) or any(not num(xyz[k],-.50,.50) for k in xyz) or any(abs(xyz[k]-v)>1e-8 for k,v in zip(('x','y','z'),(p['x']+dx,p['y']+.006,p['z']+dz))):raise ValueError('Missing/wrong actual medaka camera position')
 target=(p['x']+.003,p['y']-.023,p['z']);v=[target[i]-xyz[k] for i,k in enumerate(('x','y','z'))];length=math.sqrt(sum(x*x for x in v))
 if not isinstance(direction,list) or len(direction)!=3 or any(not num(d,-1,1) or abs(d-v[i]/length)>1e-8 for i,d in enumerate(direction)) or not num(r.get('cameraBed'),.04,.25) or not num(r.get('cameraWater'),.025,.25) or not num(r.get('cameraBedErr'),0,1e-5) or not num(r.get('cameraWaterErr'),0,1e-5):raise ValueError('Missing/wrong actual medaka camera clearance or direction')
 return xyz
def render_row(q,f,r,m):
 verify_meta(q,m);verify_state(q,f,r)
 if r.get('frame')!=f or r.get('seed')!=q['layout'] or r.get('actor') is not None or not num(r.get('bedErr'),0,1e-5) or not num(r.get('waterErr'),0,1e-5) or not num(r.get('triangles'),500000):raise ValueError('Medaka actual mesh surface rays or visible geometry evidence failed')
 verify_camera_position(q,r)
 return {k:r[k] for k in ('k','t','p','bounds','pose','minBed','minWater','minPairs','minStone','minPlant','tailStep','finStep','headStep','tailRange','finRange','global','bedErr','waterErr','pos','cameraDirection','cameraBed','cameraWater','cameraBedErr','cameraWaterErr')}
def step(a,b):
 if b['k']!=a['k']+4 or b['global']['actualVertexEvaluations']-a['global']['actualVertexEvaluations']!=4*35994 or any(b['global'][k]>a['global'][k]+1e-10 for k in ('minBed','minWater','minPairs','minStone','minPlant')) or any(b['global'][k]+1e-10<a['global'][k] for k in ('maxStep','maxTailRange','maxFinRange','maxHeadStep','maxTailStep','maxFinStep')) or any(math.dist([x[k] for k in ('x','y','z')],[y[k] for k in ('x','y','z')])>.0015 for x,y in zip(a['p'],b['p'])):raise ValueError('Medaka inter-frame path/actual intermediate tick continuity invalid')
 return True
