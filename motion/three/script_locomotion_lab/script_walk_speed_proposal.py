"""Explicit alternative root plan for unspecified-speed walk-only captions.
A separate recompiled intent, not a mutation of original script or native authorization.
"""
from copy import deepcopy
import math
from three.script_to_scene_intent import script_to_intent
from three.procedural_scene_intent import compile_intent
from script_locomotion_binding import build_locomotion_binding,digest,need
VERSION='script-walk-source-speed-proposal-v1'
def propose_source_speed(script,requirement,*,root,opt_in=False,story_id=None,prior_reserved=None):
    need(opt_in is True,'Explicit source-speed replan opt-in required')
    # Parser admits bounded walks with optional duration ONLY; explicit speed/distance are rejected.
    original=script_to_intent(script,story_id=story_id)
    binding=build_locomotion_binding(script,requirement,root=root,story_id=story_id,prior_reserved=prior_reserved)
    need(binding['actions'] and all(a['kind']=='walk' for a in binding['actions']),'Only walk-only captions; idle/turn remain native HOLD')
    source_speed=binding['actions'][0]['source_nominal_walk_speed_mps']
    need(all(a['source_nominal_walk_speed_mps']==source_speed for a in binding['actions']),'Changed exact source speed')
    proposed=deepcopy(original['intent']); prior=None; yaw=None
    for shot in proposed['shots']:
        for track in shot['cast']:
            for action in track['actions']:
                if prior is None:prior=deepcopy(action['start']['xz_m']);yaw=action['start']['yaw_rad']
                need(abs(action['start']['yaw_rad']-yaw)<1e-8 and abs(action['end']['yaw_rad']-yaw)<1e-8,'No implicit turn or heading adjustment')
                length=source_speed*action['ticks']/30
                action['start']={'xz_m':prior,'yaw_rad':yaw}
                end=[round(prior[0]+math.sin(yaw)*length,8),round(prior[1]+math.cos(yaw)*length,8)]
                action['end']={'xz_m':end,'yaw_rad':yaw};prior=end
    pc=compile_intent(proposed);oc=original['compiled']
    need(pc['total_ticks']==oc['total_ticks'] and pc['worlds']==oc['worlds'] and pc['actors']==oc['actors'],'Replan changed original scope')
    # Camera untouched, not silently recalibrated; camera clearance/target visibility needs native review.
    for old,new in zip(oc['shots'],pc['shots']):
        for key in ('id','world_id','world_sha256','transition','caption','start_tick','end_tick','world_start_tick','world_end_tick','camera'):
            need(old[key]==new[key],'Replan altered original caption/timing/camera: '+key)
    payload={'version':VERSION,'status':'source_speed_proposed_native_hold','render_authorized':False,'source_authority':'pinned nominal walk cycle speed, actual per-tick displacement not proven','source_nominal_speed_mps':source_speed,'source_binding':binding,'original_intent':original['intent'],'original_compiled':oc,'proposed_intent':proposed,'proposed_compiled':pc,'original_compiled_sha256':digest(oc),'proposed_compiled_sha256':digest(pc),'camera_status':'unchanged_original_camera_clearance_and_visibility_unverified','native_status':'exact source pose, sole contact, animation clock displacement, actual terrain and camera gate unverified'}
    return {**payload,'proposal_sha256':digest(payload)}
def validate_source_speed(script,requirement,proposal,*,root,opt_in=False,story_id=None,prior_reserved=None):
    fresh=propose_source_speed(script,requirement,root=root,opt_in=opt_in,story_id=story_id,prior_reserved=prior_reserved)
    need(fresh==proposal,'Changed opt-in source speed proposal');return True
