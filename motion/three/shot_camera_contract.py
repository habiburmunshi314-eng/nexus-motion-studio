"""Strict contract for real directed camera manifests. Angles in degrees,
shot-local frame clock. No external code or model execution."""
import math
SPECS={'push':((-9,9,5.45),(7,8,4.5)),'arc':((-18,9,4.9),(22,11,4.9)),'pull':((16,5,4.55),(4,9,5.6))}
OFFSETS={(az,el) for el in (0,10,20,30) for az in (0,12,-12,25,-25,40,-40,60,-60)}
def numeric(v):return isinstance(v,(int,float)) and not isinstance(v,bool) and math.isfinite(v)
def vec(v):return isinstance(v,list) and len(v)==3 and all(numeric(x) for x in v)
def expected_camera(q,i,target,offset):
    a,b=SPECS[q['camera']];t=i/(q['frames']-1);t=t*t*(3-2*t)
    az,el,dist=(r+(s-r)*t for r,s in zip(a,b))
    az=math.radians(az+offset['az']);el=math.radians(min(75,el+offset['el']));h=dist*math.cos(el)
    x,y,z=target
    return {'version':'director-v1','shot':q['camera'],'offset':offset,'samples':13,'checkedFrames':q['frames'],'position':[x+h*math.sin(az),y+dist*math.sin(el),z-h*math.cos(az)],'target':target,'distance':dist}
def verify_camera(q,i,p,root,prior):
    if not isinstance(p,dict) or p.get('version')!='director-v1' or p.get('shot')!=q['camera'] or p.get('samples')!=13 or p.get('checkedFrames')!=q['frames'] or not vec(p.get('position')) or not vec(p.get('target')) or not numeric(p.get('distance')):raise ValueError('Missing directed camera evidence')
    offset=p.get('offset');target=p['target']
    if not isinstance(offset,dict) or set(offset)!= {'az','el'} or not all(numeric(v) for v in offset.values()) or (offset['az'],offset['el']) not in OFFSETS:raise ValueError('Invalid directed camera offset')
    if not vec(root) or abs(target[0]-root[0])>.09 or abs(target[2]-root[2])>.09 or not .75<=target[1]-root[1]<=1.06:raise ValueError('Directed camera target separated from actor')
    if prior and (prior['offset']!=offset or prior['target']!=target):raise ValueError('Directed camera changed inside immutable shot')
    expected=expected_camera(q,i,target,offset)
    if abs(expected['distance']-p['distance'])>1e-7 or any(abs(a-b)>1e-7 for a,b in zip(expected['position'],p['position'])):raise ValueError('Directed camera timeline mismatch')
    return {'offset':dict(offset),'target':list(target)}
