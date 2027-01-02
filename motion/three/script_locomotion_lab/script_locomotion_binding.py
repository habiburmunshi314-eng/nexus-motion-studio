"""Lab-only script/cast/native locomotion obligation binding; no route approval."""
from __future__ import annotations
from copy import deepcopy
from pathlib import Path
from hashlib import sha256
import json, math
from three.script_to_scene_intent import script_to_intent
from three.script_cast_binding import propose_identity_batch, validate_identity_proposal, WALK_MODELS
VERSION='script-locomotion-hold-v1'
def digest(value):
    return sha256(json.dumps(value,sort_keys=True,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode()).hexdigest()
def need(ok,msg):
    if not ok: raise ValueError(msg)
def build_locomotion_binding(script, requirement, *, root, story_id=None, prior_reserved=None):
    """Use original script, explicit source-native acceptance and committed source evidence."""
    root=Path(root)
    result=script_to_intent(script,story_id=story_id)
    intent=result['intent'];compiled=result['compiled']
    need(len(intent['worlds'])==1 and len(intent['actors'])==1,'One persistent modern world and one actor only')
    w=intent['worlds'][0];a=intent['actors'][0];aid=a['id'];sid=intent['story_id']
    need(w['biome']=='temperate_forest' and w['era']=='modern' and w['water']=='none' and w['sky']=='day','Existing exact walk evidence is dry modern daylight woodland only')
    need(compiled['fps']==30 and 1<=compiled['total_ticks']<=180,'Original source clock bound 180 ticks (181 boundaries)')
    items=[{'script':script,'result':result}];req={sid:{aid:requirement}}
    reservation=propose_identity_batch(items,req,root=root,prior_reserved=prior_reserved)
    validate_identity_proposal(items,req,reservation,root=root,prior_reserved=prior_reserved)
    reserved=reservation['stories'][sid]['bindings'][aid]
    source=reserved['source_identity']
    need(source['source_asset'] in WALK_MODELS,'No exact walking clip evidence for selected identity')
    pins=json.loads((root/'rocketbox_pins.json').read_text());clip=pins['walkBySex'][source['source_sex']]
    native_speed=clip['speed']
    actions=[];previous=None
    for s in compiled['shots']:
        need(s['world_id']==w['id'] and len(s['cast'])==1,'World/actor identity changed')
        t=s['cast'][0];need(t['actor_id']==aid and t['design_sha256']==reserved['requested_design_sha256'],'Actor design changed')
        for x in t['actions']:
            kind=x['kind'];need(kind in ('walk','idle'),'No generic native turn binding; fixed female fixture is not reusable turn')
            start=s['world_start_tick']+x['start_tick'];end=s['world_start_tick']+x['end_tick']
            need(previous is None or start==previous['end_tick'] and x['start']==previous['end'],'Native clock/root continuity changed')
            delta=[b-c for b,c in zip(x['end']['xz_m'],x['start']['xz_m'])]
            speed=math.hypot(*delta)*30/x['ticks']
            need(abs(x['start']['yaw_rad']-x['end']['yaw_rad'])<1e-7,'No unproven heading transition')
            if kind=='walk':need(speed>0,'Walk has no root displacement')
            else:need(speed==0,'Idle cannot move authored root')
            reasons=['actual_source_pose_and_sole_gate_not_run','native_root_world_and_camera_not_bound']
            if kind=='walk':
                if abs(speed-native_speed)>.015:reasons.append('authored_speed_differs_from_verified_native_clip')
                reasons.append('fixed_native_walk_initial_origin_and_flat_ground_not_script_world')
            else:reasons.append('no_verified_generic_standing_idle_or_walk_stop_transition')
            previous={'shot_id':s['id'],'kind':kind,'start_tick':start,'end_tick':end,'duration_ticks':x['ticks'],'start':x['start'],'end':x['end'],'authored_speed_mps':speed,'source_nominal_walk_speed_mps':native_speed,'reasons':reasons}
            actions.append(previous)
    need(actions and actions[0]['start_tick']==0 and actions[-1]['end_tick']==compiled['total_ticks'],'Incomplete original clock')
    payload={'version':VERSION,'status':'typed_binding_native_hold','render_authorized':False,'world_id':w['id'],'actor_id':aid,'source_identity':deepcopy(source),'source_reservation_sha256':reservation['reservation_sha256'],'compiled_plan_sha256':digest(compiled),'compiled':compiled,'actions':actions,
             'native_adapter_scope':{'grounded_cast_ara_identity_substitution_allowed':False,'rocketbox_fixed_route_reuse_allowed':False,'rescaling_clip_or_character_allowed':False,'native_source_pose_verified':False,'native_actual_sole_verified':False}}
    return {**payload,'binding_sha256':digest(payload)}
def validate_locomotion_binding(script,requirement,binding,*,root,story_id=None,prior_reserved=None):
    fresh=build_locomotion_binding(script,requirement,root=root,story_id=story_id,prior_reserved=prior_reserved)
    need(fresh==binding,'Changed typed script locomotion binding')
    return True
