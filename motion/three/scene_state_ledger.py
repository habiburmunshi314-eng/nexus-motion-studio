"""Fail-closed persistent-scene plan ledger, NOT native continuity proof.

Original caption and visual staging are separate. Stable static object IDs,
absolute coordinates, explicit introduction, lifetime, actor root/yaw/state
and planned transition beats can be validated without inventing camera,
collision or native pose evidence. No unreviewed native adapter is accepted.
"""
from __future__ import annotations
from copy import deepcopy
from hashlib import sha256
import json
import math
import re
from pathlib import Path

VERSION='scene-state-ledger-v1'
COORDINATES='meters-y-up-right-handed'
MAX_BEATS=128
MAX_OBJECTS=32
MAX_FRAMES=9000
_SLUG=re.compile(r'[a-z][a-z0-9_-]{0,63}\Z')
_HEX=re.compile(r'[0-9a-f]{64}\Z')
# Existing authored capability's known persistent or manipulated objects.
# This is an obligation catalog, not authority to render any of the objects.
INTERACTIONS={
    'sit_idle':(('chair','static'),),
    'seat_idle':(('chair','static'),),
    'pickup_carton':(('table','static'),('carton','movable')),
    'knock_door':(('door','static'),),
    'drink':(('cup','movable'),),
    'phone_talk':(('phone','movable'),),
    'phone_text':(('phone','movable'),),
}
NATIVE_BOUNDARY=('actual_actor_root','actual_actor_yaw','actual_source_pose_or_blend','actual_contact_state','no_teleport')
NATIVE_STATIC=('actual_object_id','actual_geometry_hash','actual_absolute_transform','actual_ground_support','actual_object_persistence')
NATIVE_INTERACTION=('actual_actor_object_contact','actual_collision_clearance','actual_support_geometry')

def digest(v):
    return sha256(json.dumps(v,sort_keys=True,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode()).hexdigest()

def _sha(text):
    return sha256(text.encode()).hexdigest()

def _slug(x):
    return isinstance(x,str) and _SLUG.fullmatch(x) is not None

def _hex(x):
    return isinstance(x,str) and _HEX.fullmatch(x) is not None

def _actor_id(x):
    return _slug(x) or isinstance(x,str) and re.fullmatch(r'[0-9a-f]{16}',x) is not None

def _int(x,a,b):
    return type(x) is int and a<=x<=b

def _number(x,a,b):
    return type(x) in (int,float) and math.isfinite(x) and a<=x<=b

def _vec3(v):
    return isinstance(v,list) and len(v)==3 and all(_number(x,-1000,1000) for x in v)

def _same_vec(a,b,tol=1e-8):
    return _vec3(a) and _vec3(b) and math.dist(a,b)<=tol

def _yaw_difference(a,b):
    return abs(math.atan2(math.sin(a-b),math.cos(a-b)))

def _pose(v):
    return isinstance(v,dict) and set(v)=={'root_m','yaw_rad','state'} and _vec3(v['root_m']) and _number(v['yaw_rad'],-math.pi,math.pi) and _slug(v['state'])

def _same_pose(a,b):
    return _pose(a) and _pose(b) and _same_vec(a['root_m'],b['root_m']) and _yaw_difference(a['yaw_rad'],b['yaw_rad'])<1e-8 and a['state']==b['state']

def _groups(plan):
    """Group contiguous same authored actor clips, without inferring a world."""
    groups=[];closed=set()
    for q in plan:
        g=q.get('rocketbox_group');clip=q.get('rocketbox_clip')
        if g is None or not clip:
            groups.append({'group':None,'rows':[q]});continue
        if groups and groups[-1]['group']==g:groups[-1]['rows'].append(q)
        else:
            if g in closed:raise ValueError('Noncontiguous authored action group')
            closed.add(g);groups.append({'group':g,'rows':[q]})
    return groups

def continuity_requirements(plan):
    """Derive obligations from actual existing contextual actor plan.

    Same actor/source/model and layout is not evidence of persistent world
    objects or cross-action root/pose continuity. Isolated action groups are
    not automatically qualified as a complete connected story.
    """
    requirements=[]
    previous=None;object_claims={} 
    for group in _groups(plan):
        q=group['rows'][0];rows=group['rows'];clip=q.get('rocketbox_clip')
        binding=q.get('context_binding')
        prior_q=previous['rows'][-1] if previous else None
        # Repeated explicit actor descriptions also need physical continuity
        # in the same existing layout; pronouns aren't the only story joins.
        same_scene=bool(prior_q and clip and q.get('layout')==prior_q.get('layout') and q.get('actor_profile') and q.get('actor_profile')==prior_q.get('actor_profile'))
        if binding is not None or same_scene:
            if previous is None or (binding is not None and binding.get('previous_group')!=previous['group']):
                requirements.append({'kind':'invalid_context_antecedent','group':group['group']})
            else:
                prior=previous['rows'][-1]
                requirements.append({'kind':'native_action_boundary','previous_group':previous['group'],
                    'group':group['group'],'world_layout':q.get('layout'),
                    'actor':(q.get('actor_profile') or {}).get('id'),
                    'source_asset':q.get('rocketbox_asset'),'from_clip':prior.get('rocketbox_clip'),'to_clip':clip,
                    'required_evidence':list(NATIVE_BOUNDARY)})
                if (q.get('layout')!=prior.get('layout') or q.get('actor_profile')!=prior.get('actor_profile') or q.get('rocketbox_asset')!=prior.get('rocketbox_asset')):
                    requirements.append({'kind':'inconsistent_context_world_or_actor','group':group['group']})
                for kind,mobility in INTERACTIONS.get(prior.get('rocketbox_clip'),()):
                    requirements.append({'kind':'prior_interaction_prop_disposition','object_id':kind+'-01',
                        'object_kind':kind,'mobility':mobility,'previous_group':previous['group'],'group':group['group'],
                        'required_evidence':list(NATIVE_STATIC+NATIVE_INTERACTION)})
                if prior.get('rocketbox_clip') in ('sit_idle','seat_idle') and clip in ('walk','wave','talk'):
                    requirements.append({'kind':'required_native_stand_up_or_explicit_seated_action','previous_group':previous['group'],'group':group['group']})
                for kind,mobility in INTERACTIONS.get(clip,()):
                    # Stable proposed object ID, not proof repeated references
                    # are the same physical object. Multiple requests demand
                    # an explicit introduction/reference resolution.
                    if kind in object_claims:
                        requirements.append({'kind':'object_reference_requires_explicit_resolution','object_kind':kind,
                                             'previous_group':object_claims[kind],'group':group['group']})
                    object_claims[kind]=group['group']
                    requirements.append({'kind':'persistent_interaction_object','object_id':kind+'-01',
                        'object_kind':kind,'mobility':mobility,'first_interaction_group':group['group'],
                        'must_be_introduced_before_group':group['group'],
                        'required_evidence':list(NATIVE_STATIC+NATIVE_INTERACTION)})
        previous=group if group['group'] is not None else None
    return requirements

def validate_ledger(ledger):
    """Structural/planned-coordinate checks only, never native approval.

    Current reusable subset supports static persistent ground-anchored props.
    Movable props require a future movement/collision/contact native adapter.
    Every beat contains all objects alive during that beat. No instantaneous
    planned root/yaw/state changes at cross-beat boundaries.
    """
    if not isinstance(ledger,dict) or set(ledger)!={'version','world','actor','objects','beats'} or ledger['version']!=VERSION:
        raise ValueError('Invalid or unsupported scene-state ledger')
    w=ledger['world'];a=ledger['actor'];objects=ledger['objects'];beats=ledger['beats']
    if not isinstance(w,dict) or set(w)!={'id','layout_seed','coordinates','ground_y_m'} or not _slug(w['id']) or not _int(w['layout_seed'],0,0xffffffff) or w['coordinates']!=COORDINATES or not _number(w['ground_y_m'],-1000,1000):
        raise ValueError('Require explicit immutable absolute world coordinate system')
    if not isinstance(a,dict) or set(a)!={'id','source_asset','source_model_sha256','source_animation_sha256'} or not _actor_id(a['id']) or not isinstance(a['source_asset'],str) or not re.fullmatch(r'[A-Za-z][A-Za-z0-9_-]{0,63}',a['source_asset']) or not _hex(a['source_model_sha256']) or not _hex(a['source_animation_sha256']):
        raise ValueError('Require exact immutable actor and source pins')
    if not isinstance(beats,list) or not 1<=len(beats)<=MAX_BEATS or not isinstance(objects,list) or len(objects)>MAX_OBJECTS:
        raise ValueError('Scene-state ledger size outside bounded scope')
    ids={};cursor=0;prior=None
    for b in beats:
        if not isinstance(b,dict) or set(b)!={'id','start','end','world_id','actor_id','action','caption_sha256','root_start','root_end','objects','introduces','interaction','native_requirements'}:
            raise ValueError('Incomplete scene-state beat')
        if not _slug(b['id']) or b['id'] in ids or b['world_id']!=w['id'] or b['actor_id']!=a['id'] or not _slug(b['action']) or not _hex(b['caption_sha256']) or not _int(b['start'],0,MAX_FRAMES) or b['start']!=cursor or not _int(b['end'],cursor+1,MAX_FRAMES):
            raise ValueError('Changed scene, actor, original caption or noncontiguous plan clock')
        if not _pose(b['root_start']) or not _pose(b['root_end']):
            raise ValueError('Actor root/yaw/pose-state anchor required on every beat')
        if abs(b['root_start']['root_m'][1]-w['ground_y_m'])>1e-8 or abs(b['root_end']['root_m'][1]-w['ground_y_m'])>1e-8:
            raise ValueError('Unreviewed actor root elevation; standing root anchor must be ground-referenced')
        if prior is not None and not _same_pose(prior['root_end'],b['root_start']):
            raise ValueError('Planned root/yaw/state seam teleports; explicit transition beat required')
        for k in ('objects','introduces','native_requirements'):
            v=b[k]
            if not isinstance(v,list) or not all(_slug(x) for x in v) or len(set(v))!=len(v):
                raise ValueError('Invalid ordered object or required native evidence IDs')
        if prior is not None and not set(NATIVE_BOUNDARY)<=set(b['native_requirements']):
            raise ValueError('Missing actual native cross-beat boundary obligations')
        if b['interaction'] is not None:
            x=b['interaction']
            if not isinstance(x,dict) or set(x)!={'object_id','kind'} or not _slug(x['object_id']) or not _slug(x['kind']) or not set(NATIVE_INTERACTION)<=set(b['native_requirements']):
                raise ValueError('Missing actual native interaction obligations')
        ids[b['id']]=b;cursor=b['end'];prior=b
    obj_by_id={}
    for o in objects:
        if not isinstance(o,dict) or set(o)!={'id','kind','mobility','geometry_recipe_sha256','world_id','anchor_m','yaw_rad','half_extent_m','introduction_beat','lifetime','native_requirements'}:
            raise ValueError('Incomplete persistent object graph')
        if not _slug(o['id']) or o['id'] in obj_by_id or not _slug(o['kind']) or o['mobility']!='static' or o['world_id']!=w['id'] or not _hex(o['geometry_recipe_sha256']) or not _vec3(o['anchor_m']) or not _number(o['yaw_rad'],-math.pi,math.pi) or not _vec3(o['half_extent_m']) or any(not 0<x<=20 for x in o['half_extent_m']):
            raise ValueError('Unreviewed object anchor, geometry, duplicated identity or dynamic motion')
        if abs(o['anchor_m'][1]-w['ground_y_m'])>1e-8:raise ValueError('Static prop must have planned ground anchor')
        intro=ids.get(o['introduction_beat'])
        if intro is None or o['lifetime']!=[intro['start'],cursor] or o['id'] not in intro['introduces']:
            raise ValueError('Object must be explicitly introduced and persist to story end')
        if not set(NATIVE_STATIC)<=set(o['native_requirements']) or 'actual_introduction_visibility' not in intro['native_requirements']:
            raise ValueError('Missing persistent prop or establishing visibility obligations')
        obj_by_id[o['id']]=o
    for b in beats:
        expected={x['id'] for x in objects if x['lifetime'][0]<=b['start']<x['lifetime'][1]}
        introduced={x['id'] for x in objects if x['introduction_beat']==b['id']}
        if set(b['objects'])!=expected or set(b['introduces'])!=introduced:
            raise ValueError('Persistent prop missing, appeared silently or changed lifetime')
        if b['interaction'] is not None:
            oid=b['interaction']['object_id'];o=obj_by_id.get(oid)
            if o is None or oid not in expected or o['lifetime'][0]>=b['start']:
                raise ValueError('Interaction prop must be introduced in an earlier beat and still exist')
            if b['interaction']['kind']=='sit' and (o['kind']!='chair' or b['root_start']['state']!='standing' or b['root_end']['state']!='seated'):
                raise ValueError('Seat requires explicit standing-to-seated request and known chair')
    return {'status':'planned_scene_graph_schema_valid_not_native_proof','ledger_sha256':digest(ledger),
            'frames':cursor,'objects':len(objects),'beats':len(beats),'full_story_verified':False}

def continuity_gate(plan,ledger=None):
    """Safe opt-in full-story gate. No current native cross-action adapter.

    Schema validity does NOT release a story. A future reviewed adapter must
    independently verify actual source world/object/actor/pose/contact/camera
    rows at every required state and original boundary. Never accept a caller's
    'passed' boolean or unreviewed evidence as authorization.
    """
    req=continuity_requirements(plan)
    if not req:return {'status':'not_applicable_no_contextual_action_boundary','full_story_verified':False,'requirements':[]}
    out={'status':'visual_continuity_held','full_story_verified':False,'requirements':req}
    if ledger is None:
        out['reason']='missing_persistent_scene_graph_and_actual_native_boundary_evidence'
    else:
        out['ledger']=validate_ledger(ledger)
        declared={(o['kind'],o['mobility']) for o in ledger['objects']}
        missing=sorted({(r['object_kind'],r['mobility']) for r in req if r['kind'] in ('persistent_interaction_object','prior_interaction_prop_disposition')}-declared)
        if missing:
            out['missing_object_kinds']=[{'kind':k,'mobility':m} for k,m in missing]
            out['reason']='planned_graph_missing_required_object_or_unsupported_mobility'
        else:out['reason']='valid_planned_scene_graph_but_no_reviewed_native_persistence_or_transition_adapter'
    return out

def draft_chair_ledger():
    """Explicit side-of-trail fixture plan only. No actual new positioning verified.

    Existing M01 authored chair dimensions come from prior verified local
    sit calibration. Anchor nearby but outside straight walk centerline.
    Introduce on screen first, stop/wave, approach, turn away from chair,
    sit. New motion/anchor/contact proof required; don't render by guess.
    """
    # Read only exact existing independently pinned source records.
    pins=json.loads(Path(__file__).with_name('rocketbox_pins.json').read_text())
    model=pins['models']['Male_Adult_01']['sha256'];anim=pins['animations']['male']['sha256']
    world='woodland-trail-01';actor='lead-01';chair='chair-01'
    # Planned dry woodland coordinate frame: source clip faces +Z, so rotate
    # seat to -X (front) with lateral approach outside the original centerline.
    # Native actual seat calibration: local chair center z=-.485449... behind
    # standing actor. With yaw=-pi/2, actor stands 0.485449 m to left of chair.
    seat_top=.4460785816993832;chair_z=-.4854492187534236
    chair_anchor=[1.50,0,2.50];chair_yaw=-math.pi/2
    stand=[chair_anchor[0]+chair_z,0,chair_anchor[2]]
    # Prior actual M01 walk endpoint in *old separate local world* was
    # ~[.009744, -.000478, 2.477718]. Round to planned ground-level anchor;
    # new graph must verify the actual stopping trajectory and precise pose.
    start=[0,0,-2.40];end=[.01,0,2.48]
    approach=[stand[0],0,stand[2]]
    def pose(xyz,yaw,state):return {'root_m':list(xyz),'yaw_rad':yaw,'state':state}
    walking=pose(start,0,'standing');end_walk=pose(end,0,'walking')
    neutral=pose(end,0,'standing');at_chair=pose(approach,math.pi/2,'standing')
    sit_start=pose(approach,-math.pi/2,'standing')
    # Native sit root moves backward in local Z; rotate that displacement to
    # world +X. This is a planned endpoint, not a native observed placement.
    sit_end=pose([approach[0]+.4604492187534235,0,approach[2]],-math.pi/2,'seated')
    beats=[];cursor=0
    def add(id,frames,text,action,a0,a1,intro=False,interaction=None,extra=()):
        nonlocal cursor
        requirements=(('actual_introduction_visibility',) if intro else NATIVE_BOUNDARY)+tuple(extra)+(NATIVE_INTERACTION if interaction else ())
        beat={'id':id,'start':cursor,'end':cursor+frames,'world_id':world,'actor_id':actor,
              'action':action,'caption_sha256':_sha(text),'root_start':deepcopy(a0),'root_end':deepcopy(a1),
              'objects':[chair],'introduces':[chair] if intro else [],
              'interaction':interaction,'native_requirements':list(dict.fromkeys(requirements))}
        cursor+=frames;beats.append(beat)
    add('establish',30,'A wooden chair stands beside the dry woodland trail in daylight.','establish',walking,walking,True,extra=NATIVE_STATIC)
    add('walk',151,'An adult man walks along the trail.','walk',walking,end_walk,extra=('actual_swept_actor_object_clearance','actual_root_track'))
    add('stop',30,'He stops beside the chair.','stop',end_walk,neutral,extra=('actual_deceleration_and_stand_blend','actual_foot_contact'))
    add('wave',86,'He waves hello.','wave',neutral,neutral)
    add('approach',60,'He approaches the chair from the side.','approach',neutral,at_chair,extra=('actual_swept_actor_object_clearance','actual_root_track','actual_yaw_track'))
    add('turn',30,'He turns to face away from the chair.','turn',at_chair,sit_start,extra=('actual_swept_actor_object_clearance','actual_yaw_track','actual_foot_contact'))
    add('sit',118,'Then he sits down on the chair.','sit',sit_start,sit_end,interaction={'object_id':chair,'kind':'sit'})
    # Recipe hash pins the *planned* geometry parameters, not a native mesh,
    # exact asset, or verified absolute transform. Native mesh/world hash and
    # actual measured clearance/contact must be produced by future adapter.
    recipe={'kind':'calibrated-chair','seat_top_m':seat_top,'w_m':.50,'depth_m':.40,
            'local_center_z_m':chair_z,'local_back_z_m':-.7754492187534235}
    ledger={'version':VERSION,'world':{'id':world,'layout_seed':1650830488,'coordinates':COORDINATES,'ground_y_m':0},
            'actor':{'id':actor,'source_asset':'Male_Adult_01','source_model_sha256':model,'source_animation_sha256':anim},
            'objects':[{'id':chair,'kind':'chair','mobility':'static','world_id':world,
                'anchor_m':chair_anchor,'yaw_rad':chair_yaw,'half_extent_m':[.25,.50,.40],
                'geometry_recipe_sha256':digest(recipe),'introduction_beat':'establish',
                'lifetime':[0,cursor],'native_requirements':list(NATIVE_STATIC)}],
            'beats':beats}
    validate_ledger(ledger)
    return ledger

def prior_native_diagnostic(world_rows):
    """Analyze already independently source-audited old per-action native rows.

    These are world-local coordinates, not proven common-world absolute
    anchors. No new pose/camera/geometry proof is inferred from a missing key.
    """
    def root(row):
        p=row.get('position')
        if _vec3(p):return p
        pose=row.get('pose')
        if isinstance(pose,list) and len(pose)==567:return [x/10000 for x in pose[-7:-4]]
        raise ValueError('Missing actual prior native root coordinates')
    out={'status':'held_unverified_cross_action_continuity','full_story_verified':False,
         'coordinate_scope':'prior separately authored world-local roots; no verified common absolute anchor','boundaries':[]}
    for before,after in zip(world_rows,world_rows[1:]):
        a=root(before['rows'][-1]);b=root(after['rows'][0])
        out['boundaries'].append({'from_route':before['route'],'to_route':after['route'],
            'prior_local_root_m':a,'next_local_root_m':b,'local_horizontal_gap_m':math.hypot(a[0]-b[0],a[2]-b[2]),
            'cross_world_native_pose_verified':False})
    out['chair_native_metadata_seen_in']=[w['route'] for w in world_rows if w.get('meta',{}).get('chair') is not None]
    out['chair_persistent_absolute_anchor_verified']=False
    return out
