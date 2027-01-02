"""Reusable reviewed native one-object support-to-grip ownership gate.

A route-specific adapter must pin actual geometry, actor, world, table contact,
source pose, collision and camera. This gate checks the measured absolute
movement and exact support/ownership event, not arbitrary caller approval.
Other transfers, throwing, put-down and dynamic forces are intentionally
unsupported until a reviewed physical adapter exists.
"""
from __future__ import annotations
import hashlib,json,math
from native_scene_track import identifier,sha,vec3,integer,number,digest

VERSION='native-support-to-grip-track-v1'
def quat(v):
    return isinstance(v,list) and len(v)==4 and all(number(x,-1.000001,1.000001) for x in v) and abs(math.sqrt(sum(x*x for x in v))-1)<1e-5
def rotation_delta(a,b):
    d=abs(sum(x*y for x,y in zip(a,b))/(math.sqrt(sum(x*x for x in a))*math.sqrt(sum(y*y for y in b))))
    return 2*math.acos(min(1,d))
def pose_match(a,b,dp=1e-6,da=1e-5):
    return vec3(a['pos']) and vec3(b['pos']) and quat(a['quat']) and quat(b['quat']) and math.dist(a['pos'],b['pos'])<=dp and rotation_delta(a['quat'],b['quat'])<=da

def validate_spec(spec):
    if not isinstance(spec,dict) or set(spec)!={'version','worldId','frames','actorId','objectId','geometrySha256','supportId','gripId','graspFrame','rest','maxStepM','maxRotationRad','minThumb','minFingers'} or spec['version']!=VERSION:
        raise ValueError('Need exact reviewed native grasp spec')
    n=spec['frames']
    if not integer(n,3,9000) or not integer(spec['graspFrame'],1,n-2) or not all(identifier(spec[k]) for k in ('worldId','actorId','objectId','supportId','gripId')) or not sha(spec['geometrySha256']) or spec['supportId']==spec['gripId']:
        raise ValueError('Invalid fixed world/object/source grasp interval')
    if not isinstance(spec['rest'],dict) or set(spec['rest'])!={'pos','quat'} or not vec3(spec['rest']['pos']) or not quat(spec['rest']['quat']):
        raise ValueError('Missing exact object initial rest pose')
    if not number(spec['maxStepM'],1e-5,.10) or not number(spec['maxRotationRad'],1e-5,.30) or not integer(spec['minThumb'],1,32) or not integer(spec['minFingers'],1,64):
        raise ValueError('Unsupported physical grasp bounds')
    return spec

def validate_grasp_track(spec,rows):
    validate_spec(spec)
    if not isinstance(rows,list) or len(rows)!=spec['frames']:raise ValueError('Missing actual original-clock object states')
    latch=None;prior=None;max_step=0.;max_rot=0.;max_local=0.;events=0
    for n,row in enumerate(rows):
        fields={'frame','worldId','actorId','objectId','geometrySha256','pos','quat','owner','supports','event','supportGapM','thumbContacts','opposedFingerContacts','gripLocal','hardHits'}
        if not isinstance(row,dict) or set(row)!=fields or type(row['frame']) is not int or row['frame']!=n or any(row[k]!=spec[k] for k in ('worldId','actorId','objectId','geometrySha256')):
            raise ValueError('Native object identity, geometry, world or lifetime changed')
        if not vec3(row['pos']) or not quat(row['quat']) or not integer(row['thumbContacts'],0,64) or not integer(row['opposedFingerContacts'],0,128) or type(row['hardHits']) is not int or row['hardHits']!=0 or not number(row['supportGapM'],-.002,2):
            raise ValueError('Invalid actual object pose/contact/collision support evidence')
        grip=row['gripLocal']
        if not isinstance(grip,dict) or set(grip)!={'pos','quat'} or not vec3(grip['pos']) or not quat(grip['quat']):
            raise ValueError('Missing measured actual grip-local transform')
        f=spec['graspFrame'];support=spec['supportId'];hand=spec['gripId']
        if n<f:
            if row['owner']!=support or row['supports']!=[support] or row['event'] is not None or not pose_match(row,spec['rest']) or abs(row['supportGapM'])>.002:
                raise ValueError('Object moved, lost support or ownership before the actual grasp')
        elif n==f:
            if row['owner']!=hand or row['supports']!=[support,hand] or row['event']!='grasp' or not pose_match(row,spec['rest']) or abs(row['supportGapM'])>.002 or row['thumbContacts']<spec['minThumb'] or row['opposedFingerContacts']<spec['minFingers']:
                raise ValueError('Grasp handoff missing simultaneous real opposing contact and support')
            events+=1;latch=grip
        else:
            if row['owner']!=hand or row['supports']!=[hand] or row['event'] is not None or row['thumbContacts']<spec['minThumb'] or row['opposedFingerContacts']<spec['minFingers'] or not pose_match(grip,latch,dp=1e-5,da=1e-4):
                raise ValueError('Object lost grip, changed attachment transform or gained impossible support')
            max_local=max(max_local,math.dist(grip['pos'],latch['pos']))
        if prior is not None:
            step=math.dist(row['pos'],prior['pos']);rot=rotation_delta(row['quat'],prior['quat'])
            if step>spec['maxStepM']+1e-9 or rot>spec['maxRotationRad']+1e-9:raise ValueError('Native object teleported or rotated discontinuously')
            max_step=max(max_step,step);max_rot=max(max_rot,rot)
        prior=row
    if events!=1:raise ValueError('Expected exactly one physically supported acquisition event')
    return {'status':'reviewed_native_single_grasp_track_checked','full_story_verified':False,'worldId':spec['worldId'],
            'objectId':spec['objectId'],'frames':spec['frames'],'graspFrame':spec['graspFrame'],
            'maxStepM':max_step,'maxRotationRad':max_rot,'maxGripLocalDriftM':max_local,
            'specSha256':digest(spec),'statesSha256':digest(rows),
            'scope':'actual normalized fixed support to one hand; route-specific source geometry/contact/collision and visual verification still required'}
