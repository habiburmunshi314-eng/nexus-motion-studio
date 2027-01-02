"""Independent bounded historical rotor geometry and energy evidence checks."""
import math,json,re
from windmill_selector import WINDMILL_ROUTE,windmill_eligible
PIN='8a2346b7069b2e5af21b057d5f571befe36c6e814e67c1daab6a9a209c47308f'
R=12.134342921521085;I=88000;DT=1/120
def numeric(x):
    return type(x) in (int,float) and math.isfinite(x)
def bounds(v,a=None,b=None):
    return numeric(v) and (a is None or v>=a) and (b is None or v<=b)
def vector(v,n=3):
    return isinstance(v,list) and len(v)==n and all(numeric(x) for x in v)
def sha(v):
    return isinstance(v,str) and re.fullmatch(r'[a-f0-9]{64}',v) is not None
def near(x,y,eps=1e-7):
    return numeric(x) and numeric(y) and abs(x-y)<=eps
def verify_meta(q,m):
    if not windmill_eligible(q):raise ValueError('Unsupported historic windmill route')
    seed=q['layout']
    if (m.get('world')!=json.dumps([WINDMILL_ROUTE,seed],separators=(',',':')) or m.get('seed')!=seed or m.get('actor') is not None or m.get('modelSha')!=PIN or m.get('modelBytes')!=2537764 or m.get('modelTriangles')!=10310 or m.get('rotorVertices')!=5088 or
        not near(m.get('rotorRadius'),R,.001) or not vector(m.get('rotorPivot')) or not bounds(m.get('rotorAxialGap'),.2) or not bounds(m.get('intentionalHubOverlap'),.04,.056)):
        raise ValueError('Exact model/source rotor contract mismatch')
    if ([row.get('name') for row in m.get('rotorMeshes',[])]!=['sails_iron','sails_timber','sails_white'] or len(m.get('staticMeshes',[]))!=12 or sum(r.get('triangles',0) for r in m['rotorMeshes']+m['staticMeshes'])!=10310):
        raise ValueError('Actual moving and fixed geometry part mismatch')
    box=m.get('modelBox',{})
    if not vector(box.get('min')) or not vector(box.get('max')) or any(a>b for a,b in zip(box['min'],box['max'])):raise ValueError('Bad physical model bounds')
    if (m.get('foundationProbes')!=25 or not bounds(m.get('foundationMaxError'),0,.001) or m.get('terrainProbes')!=175 or not bounds(m.get('minSweptGround'),3) or not bounds(m.get('groundPlaneError'),0,.001) or not bounds(m.get('forestClearance'),.30) or
        not bounds(m.get('forestInstances'),100) or not bounds(m.get('meadowGrass'),6500,7000) or not bounds(m.get('grassProbes'),30) or not bounds(m.get('grassError'),0,.001)):
        raise ValueError('Windmill actual terrain, meadow and forest clearance missing')
    wc=m.get('worldCounts',{})
    if not bounds(wc.get('tevyTrees'),100) or not bounds(wc.get('standTrees'),250) or not bounds(wc.get('tevyAnchorError'),0,.026) or not bounds(wc.get('standRootError'),0,.00015):raise ValueError('Actual scenic forest root evidence missing')
    return m
def verify_state(q,f,res):
    if type(f) is not int or not 0<=f<=150 or res.get('frame')!=f or not sha(res.get('pose')):raise ValueError('Missing actual rotor pose')
    s=res.get('state',{});m=res.get('metrics',{})
    if s.get('tick')!=f*4 or not near(s.get('time'),f/30,1e-8) or m.get('ticks')!=4*f+1 or m.get('actualVertices')!=5088 or not bounds(s.get('wind'),5,9) or not bounds(s.get('omega'),.20,1.35) or not bounds(s.get('rpm'),2,13) or not bounds(s.get('theta'),0,20):
        raise ValueError('Invalid rotor timeline')
    omega=s['omega'];wind=s['wind'];lam=omega*R/wind;cq=.083*max(0,1-lam/3.2);pw=.5*1.225*math.pi*R**2*wind**3;torque=.5*1.225*math.pi*R**3*wind**2*cq;load=480+8800*omega+500*omega**2
    if not all((near(s.get('rpm'),omega*60/(2*math.pi)),near(s.get('lambda'),lam),near(s.get('cp'),torque*omega/pw),near(s.get('torqueWind'),torque,1e-6),near(s.get('torqueLoad'),load),near(s.get('powerWind'),pw,1e-5),near(s.get('powerRotor'),torque*omega,1e-6),near(s.get('kinetic'),.5*I*omega**2,1e-6))) or not bounds(s.get('cp'),0,.15) or not bounds(s.get('energyError'),0,1e-7):
        raise ValueError('Independent aerodynamic/mechanical invariants failed')
    for k,a,b in [('minRPM',2,13),('maxRPM',2,13),('maxCp',0,.15),('maxEnergyError',0,1e-7),('maxAngularStep',0,1.35*DT),('pivotError',0,1e-8),('capError',0,1e-8),('minGroundClearance',3,None),('maxRadiusError',0,1e-8),('maxTransformError',0,1e-7),('motionRadians',0,20)]:
        if not bounds(m.get(k),a,b):raise ValueError('Missing mesh invariant: '+k)
    if m['minRPM']>m['maxRPM'] or not bounds(s.get('workWind'),0) or not bounds(s.get('workLoad'),0):raise ValueError('Invalid cumulative energy/rotation')
    return res
def verify_boundary(q,f,row):
    return verify_state(q,f,row)['pose']
def render_row(q,f,row,meta):
    verify_meta(q,meta);verify_state(q,f,row)
    v=row.get('view',{});screen=v.get('bounds',{})
    if (row.get('seed')!=q['layout'] or row.get('actor') is not None or row.get('modelSha')!=PIN or not near(row.get('rotorRadius'),R,.001) or row.get('rotorPivot')!=meta['rotorPivot'] or
        not bounds(row.get('triangles'),10310) or not bounds(row.get('visibleForest'),0,meta['forestInstances']) or not bounds(v.get('clearance'),4) or not bounds(v.get('sight'),1.5) or not bounds(screen.get('extent'),0,.96) or not vector(screen.get('min'),2) or not vector(screen.get('max'),2)):
        raise ValueError('Visible actual windmill camera/world mismatch')
    return {'frame':f,'pose':row['pose'],'state':row['state'],'metrics':row['metrics']}
def step(a,b):
    if b['frame']!=a['frame']+1:raise ValueError('Rotor frame clock failed')
    x,y=a['state'],b['state']
    if not 0<y['theta']-x['theta']<=1.35/30 or abs(y['omega']-x['omega'])>.02 or abs((y['kinetic']-x['kinetic'])-((y['workWind']-x['workWind'])-(y['workLoad']-x['workLoad'])))>1e-6:
        raise ValueError('Rotor angular/work continuity failed')
    if b['metrics']['ticks']!=a['metrics']['ticks']+4 or b['metrics']['motionRadians']<=a['metrics']['motionRadians']:raise ValueError('Missing intervening rotor ticks')
    return True
