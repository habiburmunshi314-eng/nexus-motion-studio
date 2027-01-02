"""Explicit exact-candidate parity adapter for the reusable recipe compiler.

No change to the original fixed plan or generic routing. This module maps
reviewed code-owned source metadata to typed recipe descriptors and checks
all authored clock/caption/persistence parity without authorizing rendering.
"""
from __future__ import annotations
try:
    from . import chair_chain_candidate as c
    from .scene_recipe_clock import ActorSource,WorldSource,ClipSource,StaticProp,Beat,compile_scene_recipe
except ImportError:
    import chair_chain_candidate as c
    from scene_recipe_clock import ActorSource,WorldSource,ClipSource,StaticProp,Beat,compile_scene_recipe


STATES=(('standing','walking'),('walking','standing'),('standing','standing'),
        ('standing','standing'),('standing','standing'),('standing','seated'))


def fixed_recipe_inputs():
    shots,meta=c.build_candidate()
    c.validate_candidate_plan(shots,meta)
    sources=c.verify_native_source_files()['files']
    world=WorldSource(c.WORLD_ID,c.LAYOUT,c.ROUTE,sources['rocketbox_chair_chain_scene.mjs'],c.ENVIRONMENT_PINS_SHA)
    actor=ActorSource(c.actor_profile()['id'],c.ASSET,c.MODEL_SHA,c.ANIMATION_SHA,
                      c.VERSION,sources['rocketbox_chair_chain_actor.mjs'])
    graph=meta['scene_graph_requirements'];chair=graph['objects'][0]
    prop=StaticProp(chair['id'],chair['kind'],chair['geometry_recipe_sha256'],tuple(chair['anchor_m']),chair['yaw_rad'],c.STAGES[0].name)
    catalog={};beats=[]
    for s,caption,(entry,exit) in zip(c.STAGES,c.CAPTIONS,STATES):
        props=(prop.kind,) if s.name=='sit' else ()
        clip=ClipSource(s.source_clip,actor.asset_id,actor.model_sha256,actor.animation_sha256,
                        actor.source_adapter_id,actor.source_adapter_sha256,
                        world.source_adapter_id,world.source_adapter_sha256,
                        world.source_environment_manifest_sha256,world.layout_seed,c.FPS,
                        s.source_duration,s.source_tracks,entry,exit,props)
        if clip.clip_id in catalog and catalog[clip.clip_id]!=clip:
            raise ValueError('Conflicting reviewed source clip descriptor')
        catalog[clip.clip_id]=clip
        beats.append(Beat(s.name,s.source_clip,caption,(prop.object_id,) if props else ()))
    return {'world':world,'fps':c.FPS,'actor':actor,'catalog':catalog,'beats':tuple(beats),'props':(prop,),
            'target_frames':c.FULL_FRAMES}


def build_fixed_recipe_clock():
    x=compile_scene_recipe(**fixed_recipe_inputs())
    plan,meta=c.build_candidate()
    g=meta['scene_graph_requirements']
    for r,s,p,sg in zip(x['stages'],c.STAGES,plan,g['stages']):
        if not (r['id']==s.name and r['start']==p['start']==sg['start'] and r['frames']==p['frames']
                and r['end']==sg['end']==s.last+1 and r['caption']==p['text'] and r['source_clip']==sg['source_clip']==s.source_clip
                and r['source_first_frame']==sg['source_first_frame']==s.source_first
                and r['source_tracks']==s.source_tracks and r['original_caption_sha256']==p['original_caption_sha256']
                and r['object_ids']==sg['object_ids'] and (r.get('native_seam') is not None)==sg['native_boundary_required']):
            raise ValueError('Generic typed recipe does not preserve exact original fixed source clock/caption/persistence')
    obj=x['objects'][0];original=g['objects'][0]
    if not (len(x['stages'])==len(plan)==len(c.STAGES) and x['frames']==meta['frames']==c.FULL_FRAMES
            and len(x['objects'])==1 and obj['id']==original['id'] and obj['lifetime']==original['lifetime']
            and obj['anchor_m']==original['anchor_m'] and obj['yaw_rad']==original['yaw_rad']
            and x['actor']['id']==plan[0]['actor_profile']['id'] and x['world']['id']==plan[0]['scene_state_world_id']
            and x['world']['layout_seed']==plan[0]['layout']):
        raise ValueError('Generic typed recipe identity/clock parity failed')
    return {'status':'fixed_candidate_recipe_clock_parity_planned_only','candidate_plan_id':meta['plan_id'],
            'recipe':x,'full_story_verified':False,'live_route_authorized':False}
