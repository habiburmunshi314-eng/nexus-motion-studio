"""Independent checks for original historical market cloth route render rows.

The browser itself executes all 120Hz ticks and static-world collision guards.
Python independently gates meta, per-frame finite metrics and shard pose hash.
"""
import json,math,re
from market_cloth_selector import MARKET_CLOTH_ROUTE,market_eligible
def finite(v):
    return type(v) in (int,float) and math.isfinite(v)
def number(v,a=None,b=None):
    return finite(v) and (a is None or v>=a) and (b is None or v<=b)
def sha(v):
    return isinstance(v,str) and re.fullmatch(r'[0-9a-f]{64}',v) is not None
def point(v):
    return isinstance(v,list) and len(v)==3 and all(finite(x) for x in v)
def valid_box(v):
    return isinstance(v,dict) and point(v.get('min')) and point(v.get('max')) and all(a<=b for a,b in zip(v['min'],v['max']))
def expected_roles(roles):
    return [roles[i%len(roles)] for i in range(4)]
def verify_meta(q,meta):
    if not market_eligible(q):raise ValueError('Unsupported route plan for cloth market')
    roles=q['market_cloth_roles'];seed=q['layout']
    if meta.get('world')!=json.dumps([MARKET_CLOTH_ROUTE,seed,roles],separators=(',',':')) or meta.get('actor') is not None or meta.get('townSeed')!=seed or meta.get('townHouses')!=8 or meta.get('townProps')!=4 or meta.get('clothRoles')!=roles:
        raise ValueError('Market cloth context mismatch')
    stalls=meta.get('marketStalls')
    if not isinstance(stalls,list) or len(stalls)!=4 or [s.get('index') for s in stalls]!=list(range(4)) or [s.get('role') for s in stalls]!=expected_roles(roles):raise ValueError('Wrong market cloth roles')
    base=meta.get('checks',{})
    if base.get('footprints')!=32 or not number(base.get('maxDoorError'),0,.025) or not number(base.get('minHouseGap'),.7) or not number(base.get('barrelError'),0,.04):
        raise ValueError('Unverified inherited town geometry')
    for s in stalls:
        role=s['role'];nx,ny=(16,6) if role=='awning' else (12,11)
        if (s.get('clothVertices')!=(nx+1)*(ny+1) or s.get('clothTriangles')!=2*nx*ny or s.get('canopyFixed')!=(role=='awning') or s.get('kind') not in ('pottery','produce','folded textiles') or not point(s.get('position')) or not valid_box(s.get('staticBounds')) or not number(s.get('staticGap'),.035) or not number(s.get('minLaneStatic'),1.35)):
            raise ValueError('Market stall geometry contract failed')
        if len(s.get('feet',[]))!=4 or any(not point(f.get('point')) or not number(f.get('error'),0,.012) for f in s['feet']):raise ValueError('Unplanted market stall')
        if len(s.get('loops',[]))!=nx//2+1 or any(not number(l.get('tetherGap'),0,.006) or not number(l.get('beamGap'),0,.007) for l in s['loops']):raise ValueError('Unattached rendered cloth')
    return meta
def verify_metrics(q,frame,m):
    roles=expected_roles(q['market_cloth_roles'])
    if type(frame) is not int or not 0<=frame<120 or m.get('tick')!=frame*4 or len(m.get('stalls',[]))!=4:raise ValueError('Wrong market physics timeline')
    for i,s in enumerate(m['stalls']):
        if (s.get('index')!=i or s.get('role')!=roles[i] or s.get('ticks')!=frame*4+1 or s.get('collisionCount')!=0 or
            not number(s.get('pinError'),0,1e-9) or not number(s.get('geometryError'),0,2e-6) or not number(s.get('minLane'),1.13) or
            not number(s.get('minGround'),1.70) or not number(s.get('minOtherGap'),.034) or not number(s.get('minCanopyFree'),.009) or
            not number(s.get('maxStretch'),0,.055) or not number(s.get('maxZRange'),0,1.25) or not number(s.get('minStaticGap'),0) or
            type(s.get('triangleTests')) is not int or s['triangleTests']<0):
            raise ValueError('Market fabric metric failed')
    return m
def verify_pose(q,frame,res):
    if res.get('frame')!=frame or not sha(res.get('pose')):raise ValueError('Missing actual cloth pose hash')
    verify_metrics(q,frame,res.get('metrics',{}))
    return res['pose']
def render_row(q,frame,res,meta):
    verify_meta(q,meta);pose=verify_pose(q,frame,res)
    if res.get('actor') is not None or res.get('townSeed')!=q['layout'] or res.get('townHouses')!=8 or res.get('townProps')!=4 or res.get('marketStalls')!=4 or res.get('clothRoles')!=q['market_cloth_roles'] or abs(res.get('time',-1)-frame/30)>1e-7 or not number(res.get('triangles'),3000):
        raise ValueError('Market render/clock mismatch')
    return {'frame':frame,'pose':pose,'metrics':res['metrics']}
def verify_boundary(q,frame,boundary):
    return verify_pose(q,frame,boundary)
def step(previous,current):
    if current['frame']!=previous['frame']+1:raise ValueError('Non-contiguous market world frames')
    # Cumulative all-tick metrics never regress within a deterministic source run.
    for a,b in zip(previous['metrics']['stalls'],current['metrics']['stalls']):
        if b['ticks']!=a['ticks']+4 or b['triangleTests']<a['triangleTests'] or b['collisionCount'] or b['maxZRange']+1e-10<a['maxZRange'] or b['maxStretch']+1e-10<a['maxStretch'] or b['minLane']-1e-10>a['minLane'] or b['minOtherGap']-1e-10>a['minOtherGap']:
            raise ValueError('Market cumulative physics evidence regressed')
    return True
