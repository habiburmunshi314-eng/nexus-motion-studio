"""Route-independent audit of a *reviewed* native static-world state track.

The route contract must independently validate actual native geometry, collision,
support, source pose and authorized plan before supplying this exact spec. This
module checks the measured world-level receipt, not an arbitrary caller's story
or fabricated geometry. No general story/physics approval follows from this
check alone; movable objects and cross-world changes require new adapters.
"""
from __future__ import annotations
import hashlib
import json
import math
import re

VERSION='native-static-world-track-v1'
HEX=re.compile(r'[0-9a-f]{64}\Z')
ID=re.compile(r'[A-Za-z0-9][A-Za-z0-9_.:-]{0,95}\Z')
MAX_FRAMES=9000

def number(x,a,b):
    return type(x) in (float,int) and math.isfinite(x) and a<=x<=b

def integer(x,a,b):
    return type(x) is int and a<=x<=b

def identifier(x):
    return isinstance(x,str) and ID.fullmatch(x) is not None

def sha(x):
    return isinstance(x,str) and HEX.fullmatch(x) is not None

def vec3(x):
    return isinstance(x,list) and len(x)==3 and all(number(v,-1000,1000) for v in x)

def yaw(x):
    return number(x,-math.pi-1e-9,math.pi+1e-9)

def angle(a,b):
    return abs(math.atan2(math.sin(a-b),math.cos(a-b)))

def digest(x):
    return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()).hexdigest()

def validate_spec(spec):
    if not isinstance(spec,dict) or set(spec)!={'version','frames','worldId','actor','objects','maxRootStepM','maxYawStepRad'} or spec['version']!=VERSION:
        raise ValueError('Need exact reviewed native static-world spec')
    a=spec['actor'];n=spec['frames']
    if not integer(n,1,MAX_FRAMES) or not identifier(spec['worldId']) or not number(spec['maxRootStepM'],1e-5,.10) or not number(spec['maxYawStepRad'],1e-5,.20):
        raise ValueError('Unreviewed original native world clock/motion limits')
    if not isinstance(a,dict) or set(a)!={'id','sourceModelSha256','sourceAnimationSha256'} or not identifier(a['id']) or not sha(a['sourceModelSha256']) or not sha(a['sourceAnimationSha256']):
        raise ValueError('Need exact fixed actor and source model/animation')
    objects=spec['objects']
    if not isinstance(objects,list) or not 1<=len(objects)<=32:raise ValueError('Need bounded persistent static objects')
    seen=set()
    for o in objects:
        if not isinstance(o,dict) or set(o)!={'id','kind','geometrySha256','anchor','yaw','minGroundedLegs','lifetime'}:
            raise ValueError('Incomplete fixed native object spec')
        if not identifier(o['id']) or o['id'] in seen or not identifier(o['kind']) or not sha(o['geometrySha256']) or not vec3(o['anchor']) or not yaw(o['yaw']) or not integer(o['minGroundedLegs'],1,32):
            raise ValueError('Unverified object identity, geometry, anchor or ground support')
        lifetime=o['lifetime']
        if not isinstance(lifetime,list) or len(lifetime)!=2 or not integer(lifetime[0],0,n-1) or lifetime[1]!=n:
            raise ValueError('Static object must persist after explicit introduction to end')
        seen.add(o['id'])
    return spec

def check_state(spec,state,n,prior=None):
    """Validate actual state row n after the parent verifies native specifics.

    actor.root denotes measured absolute world pelvis/root-bone coordinates,
    actor.yaw denotes measured wrapped world pelvis heading, never the
    source clip's transform origin that can legitimately rebase at seams.
    Object geometry hash must fingerprint stable geometry (deformable surfaces
    use a separate route-specific deformation/contact proof).
    """
    if not isinstance(state,dict) or set(state)!={'worldId','frame','actor','objects'} or state['worldId']!=spec['worldId'] or type(state['frame']) is not int or state['frame']!=n:
        raise ValueError('Missing or changed native world/original frame')
    a=state['actor']
    if not isinstance(a,dict) or not {'id','sourceModelSha256','sourceAnimationSha256','root','yaw'}<=set(a) or any(a.get(k)!=v for k,v in spec['actor'].items()) or not vec3(a['root']) or not yaw(a['yaw']):
        raise ValueError('Recast or malformed actual absolute actor state')
    if prior is not None:
        if prior['frame']!=n-1 or prior['worldId']!=state['worldId']:raise ValueError('Skipped original native state tick')
        before=prior['actor']
        if math.dist(a['root'],before['root'])>spec['maxRootStepM']+1e-9:
            raise ValueError('Native absolute actor root jumped between original ticks')
        if angle(a['yaw'],before['yaw'])>spec['maxYawStepRad']+1e-9:
            raise ValueError('Native absolute actor facing jumped between original ticks')
    alive={o['id']:o for o in spec['objects'] if o['lifetime'][0]<=n<o['lifetime'][1]}
    actual=state['objects']
    if not isinstance(actual,list) or any(not isinstance(o,dict) or not identifier(o.get('id')) for o in actual) or len(actual)!=len(alive) or {o['id'] for o in actual}!=set(alive):
        raise ValueError('Native object missing, duplicated, spawned or disappeared outside planned lifetime')
    for o in actual:
        p=alive[o['id']]
        fields={'id','kind','geometrySha256','anchor','yaw','groundedLegs'}
        # Stable geometry fingerprint tracks the base/reference geometry;
        # measured compliant pad deformation is verified by the chair-specific
        # route separately and must not be mistaken for object teleportation.
        if p['kind']=='chair' and 'padCompression' in o:
            if not number(o['padCompression'],0,.030):raise ValueError('Unbounded native chair pad compression')
            fields.add('padCompression')
        if set(o)!=fields or o.get('kind')!=p['kind'] or o.get('geometrySha256')!=p['geometrySha256'] or not vec3(o.get('anchor')) or math.dist(o['anchor'],p['anchor'])>1e-7 or not yaw(o.get('yaw')) or angle(o['yaw'],p['yaw'])>1e-7 or not integer(o.get('groundedLegs'),p['minGroundedLegs'],32):
            raise ValueError('Native static prop changed actual geometry/anchor/yaw or lost ground support')
    return state

def validate_track(spec,rows):
    validate_spec(spec)
    if not isinstance(rows,list) or len(rows)!=spec['frames']:raise ValueError('Missing native original-clock state rows')
    max_step=0.;max_yaw=0.;prior=None
    for n,state in enumerate(rows):
        check_state(spec,state,n,prior)
        if prior:
            max_step=max(max_step,math.dist(state['actor']['root'],prior['actor']['root']))
            max_yaw=max(max_yaw,angle(state['actor']['yaw'],prior['actor']['yaw']))
        prior=state
    return {'status':'reviewed_native_static_world_track_checked',
            'full_story_verified':False,'worldId':spec['worldId'],'frames':spec['frames'],
            'actor':dict(spec['actor']),'objects':[{k:o[k] for k in ('id','geometrySha256','anchor','yaw','lifetime')} for o in spec['objects']],
            'maxRootStepM':max_step,'maxYawStepRad':max_yaw,'specSha256':digest(spec),'statesSha256':digest(rows),
            'scope':'actual normalized static-world identity/persistence/root-heading only; route-specific source, collision, contact, deformation, narrative and visual proofs still required'}

def validate_introductions(spec,measurements,*,min_visible_pixels=40,min_visible_ratio=.60,mask_area=96*170):
    """Require actual scheduled depth-mask visibility at each planned intro.

    This is a representative visual gate, separate from per-tick state
    persistence. It deliberately cannot pass a truncated smoke that omits
    the introduction frame. Actual masks must be measured by native renderer.
    """
    validate_spec(spec)
    if not integer(mask_area,100,4_000_000) or not integer(min_visible_pixels,1,mask_area) or not number(min_visible_ratio,.10,1):
        raise ValueError('Invalid bounded introduction visibility threshold')
    if not isinstance(measurements,list) or not measurements:raise ValueError('Missing actual introduction depth masks')
    needed={(o['lifetime'][0],o['id']) for o in spec['objects']}
    seen=set();passed=[]
    for row in measurements:
        if not isinstance(row,dict) or set(row)!={'frame','worldId','objectId','visiblePixels','totalPixels','ratio'}:
            raise ValueError('Invalid native object visibility receipt')
        f,o=row['frame'],row['objectId']
        if row['worldId']!=spec['worldId'] or not integer(f,0,spec['frames']-1) or (f,o) in seen:
            raise ValueError('Wrong/duplicate actual object visibility frame/world')
        if not any(x['id']==o and x['lifetime'][0]<=f<x['lifetime'][1] for x in spec['objects']):
            raise ValueError('Object mask measured outside planned lifetime')
        seen.add((f,o))
        p,t,r=row['visiblePixels'],row['totalPixels'],row['ratio']
        if not integer(t,1,mask_area) or not integer(p,0,min(mask_area,t+3)) or not number(r,0,1) or abs(r-min(1,p/t))>1e-8:
            raise ValueError('Malformed measured actual object depth mask')
        if (f,o) in needed:
            if p<min_visible_pixels or r<min_visible_ratio:raise ValueError('Object not visibly introduced at planned original frame')
            passed.append({'frame':f,'objectId':o,'visiblePixels':p,'ratio':r})
    if not needed<=seen:raise ValueError('Original introduction frame missing from actual sampled depth masks')
    return {'status':'sampled_native_object_introductions_checked','objects':passed,'full_story_verified':False}
