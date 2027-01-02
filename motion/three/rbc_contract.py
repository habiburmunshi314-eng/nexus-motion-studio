"""Independent educational geometry, motion and non-interpenetration gates."""
import math,re,json
from rbc_selector import eligible,ROUTE
def num(v,a,b=None):return type(v) in (int,float) and math.isfinite(v) and v>=a and (b is None or v<=b)
def sha(v):return isinstance(v,str) and re.fullmatch(r'[a-f0-9]{64}',v) is not None
def verify_meta(q,m):
 if not eligible(q) or m.get('world')!=json.dumps([ROUTE,q['layout']],separators=(',',':')) or m.get('seed')!=q['layout'] or m.get('actor') is not None or m.get('cellVertices')!=1394 or m.get('cellTriangles')!=2784 or m.get('cells')!=12 or m.get('wallSamples')!=293 or m.get('wallTriangles')!=58400 or m.get('cutaway') is not True or m.get('units')!='micrometers' or m.get('timeScale')!=.01 or m.get('model')!='illustrative-nonclinical' or m.get('scientificInset') is not True or not num(m.get('baseVolume'),93.35,93.36):raise ValueError('RBC source geometry or educational annotation missing')
 t=m.get('topology',{})
 if t.get('vertices')!=1394 or t.get('triangles')!=2784 or t.get('edges')!=4176 or t.get('euler')!=2 or t.get('badEdges')!=0 or not num(t.get('minTriangleArea'),.0109) or not num(t.get('signedVolume'),93.35,93.36) or not num(t.get('diameter'),7.819,7.821) or not num(t.get('centralThickness'),.809,.810) or not num(t.get('rimMaxThickness'),2.564,2.566):raise ValueError('RBC closed oriented biconcave contour missing')
 return m
def verify_state(q,f,r):
 if type(f) is not int or not 0<=f<=180 or r.get('n')!=f or r.get('tick')!=f*4 or not sha(r.get('pose')) or not sha(r.get('tracerPose')) or not num(r.get('minWall'),.028,5) or not num(r.get('minGap'),.20,20) or not num(r.get('minScale'),.68,1) or not num(r.get('maxVolumeError'),0,1e-12) or not num(r.get('maxFlow'),0,13) or not num(r.get('advected'),0,950):raise ValueError('RBC path/flow geometry physics state failed')
 return r
def verify_boundary(q,f,r):
 verify_state(q,f,r);return r['pose']+':'+r['tracerPose']
def render_row(q,f,r,m):
 verify_meta(q,m);verify_state(q,f,r)
 if r.get('frame')!=f or r.get('seed')!=q['layout'] or r.get('actor') is not None or not num(r.get('meshWall'),.02,5) or not num(r.get('meshGap'),.20,20) or not num(r.get('meshVolumeError'),0,1e-4) or not num(r.get('tracerClearance'),.05,5) or not num(r.get('tracerCellGap'),.01) or not num(r.get('tracers'),1,160) or not num(r.get('triangles'),100000):raise ValueError('Actual rendered RBC membrane/lumen/flow evidence missing')
 return {k:r[k] for k in ('n','tick','minWall','minGap','minScale','maxVolumeError','maxFlow','advected','pose','tracerPose','meshWall','meshGap','meshVolumeError','tracerClearance','tracers')}
def step(a,b):
 if b['n']!=a['n']+1 or b['tick']!=a['tick']+4 or any(b[k]>a[k]+1e-7 for k in ('minWall','minGap','minScale')) or any(b[k]+1e-10<a[k] for k in ('maxVolumeError','maxFlow','advected')) or not 0<b['advected']-a['advected']<12*13/30+.01:raise ValueError('RBC source timeline continuity failed')
 return True
