"""Independent source geometry, drag and contact evidence for bounded autumn path."""
import math,re,json
from autumn_selector import eligible,ROUTE
PINS={'0':'d547bb9c13356e0fa67bbc7e1a344b602d43aabe8afe93f7adfbffd74179449d','2':'9fb13ffb72b026e824dc747a6d49bf6a842450404b06a78fd9df05c4e965128b'}
def num(v,a,b=None):return type(v) in (int,float) and math.isfinite(v) and v>=a and (b is None or v<=b)
def wood(w):
    if not isinstance(w,dict) or w.get('woodMeshes')!=58 or w.get('woodTriangles')!=106644 or not num(w.get('gridBuckets'),12000,50000) or not num(w.get('queries'),180) or not num(w.get('checks'),1000) or not num(w.get('spawnTests'),180,14400) or not num(w.get('rejects'),0) or not num(w.get('minGap'),-1e-8):raise ValueError('Missing actual wood collision data')
def verify_meta(q,m):
    if not eligible(q) or m.get('world')!=json.dumps([ROUTE,q['layout']],separators=(',',':')) or m.get('seed')!=q['layout'] or m.get('actor') is not None or m.get('pins')!=PINS or m.get('near')!=4 or m.get('far')!=25 or m.get('leaves')!=180 or m.get('distantTriangles')!=24400:raise ValueError('Autumn route scene/pin mismatch')
    sources=m.get('source',[])
    if len(sources)!=4 or any(not num(s.get('y'),6,12) or not num(s.get('r'),2,6) or not num(s.get('x'),-8,8) or not num(s.get('z'),-20,4) for s in sources):raise ValueError('Missing actual seasonal crown bounds')
    wood(m.get('wood'));return m
def verify_state(q,f,row):
    if type(f) is not int or not 0<=f<=180 or row.get('n')!=f or row.get('tick')!=f*4 or type(row.get('landed')) is not int or not 0<=row['landed']<=180 or not num(row.get('motion'),0,3600) or not num(row.get('minClearance'),-1e-8,20) or not num(row.get('maxSpeed'),0,4) or not isinstance(row.get('pose'),str) or not re.fullmatch(r'[a-f0-9]{64}',row['pose']):raise ValueError('Invalid actual autumn leaf pose/clock')
    wood(row.get('wood'));return row
def verify_boundary(q,f,res):return verify_state(q,f,res)['pose']
def render_row(q,f,r,m):
    verify_meta(q,m);verify_state(q,f,r)
    if r.get('frame')!=f or r.get('seed')!=q['layout'] or r.get('actor') is not None or not num(r.get('actualMin'),.00799,20) or not num(r.get('maxRestGap'),0,1e-7) or not num(r.get('actualWoodGap'),-1e-8) or not num(r.get('triangles'),250000):raise ValueError('Autumn visible source geometry or ground contact missing')
    return {k:r[k] for k in ('n','tick','landed','motion','minClearance','maxSpeed','pose','wood','actualMin','maxRestGap','actualWoodGap')}
def step(a,b):
    if b['n']!=a['n']+1 or b['tick']!=a['tick']+4 or b['landed']<a['landed'] or b['motion']<a['motion'] or b['motion']-a['motion']>180*4/30+1 or b['wood']['rejects']<a['wood']['rejects'] or b['maxSpeed']+1e-9<a['maxSpeed']:raise ValueError('Autumn leaf temporal continuity failure')
    return True
