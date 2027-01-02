"""Compile an explicit typed continuous-world source recipe, not raw prose.

A reviewed source adapter supplies exact animation duration metadata and a
semantic state transition table. A script parser may suggest typed beats,
but only the admitted source recipe is compiled: no guessed clips, retiming,
freeze padding, object teleport or native approval. Actual source frame
samples and physical seams remain independent renderer obligations.
"""
from __future__ import annotations
from dataclasses import dataclass
from hashlib import sha256
from math import isfinite,pi
import json
import re
from typing import Mapping,Sequence

VERSION='scene-motion-recipe-clock-v1'
MAX_TICKS=9000
ID=re.compile(r'[A-Za-z0-9][A-Za-z0-9_.:-]{0,95}\Z')
HEX=re.compile(r'[0-9a-f]{64}\Z')
try:
    from .scene_state_ledger import NATIVE_STATIC,NATIVE_BOUNDARY,NATIVE_INTERACTION
except ImportError:
    from scene_state_ledger import NATIVE_STATIC,NATIVE_BOUNDARY,NATIVE_INTERACTION


def _need(ok,message):
    if not ok:raise ValueError(message)

def _id(x):return isinstance(x,str) and ID.fullmatch(x) is not None
def _sha(x):return isinstance(x,str) and HEX.fullmatch(x) is not None
def _number(x,a,b):return type(x) in (int,float) and isfinite(x) and a<=x<=b
def _vec3(v):return isinstance(v,tuple) and len(v)==3 and all(_number(x,-1000,1000) for x in v)
def _digest(x):return sha256(json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()).hexdigest()


@dataclass(frozen=True)
class WorldSource:
    world_id:str
    layout_seed:int
    source_adapter_id:str
    source_adapter_sha256:str
    source_environment_manifest_sha256:str


@dataclass(frozen=True)
class ActorSource:
    actor_id:str
    asset_id:str
    model_sha256:str
    animation_sha256:str
    source_adapter_id:str
    source_adapter_sha256:str


@dataclass(frozen=True)
class ClipSource:
    # Exact source asset metadata; role/state tags are authored by the route
    # adapter, not inferred from the clip name or asserted as runtime proof.
    clip_id:str
    asset_id:str
    model_sha256:str
    animation_sha256:str
    actor_adapter_id:str
    actor_adapter_sha256:str
    world_adapter_id:str
    world_adapter_sha256:str
    world_environment_manifest_sha256:str
    layout_seed:int
    source_fps:int
    duration_seconds:float
    track_count:int
    entry_state:str
    exit_state:str
    required_static_prop_kinds:tuple[str,...]=()


@dataclass(frozen=True)
class StaticProp:
    object_id:str
    kind:str
    geometry_recipe_sha256:str
    anchor_m:tuple[float,float,float]
    yaw_rad:float
    introduced_in_beat:str


@dataclass(frozen=True)
class Beat:
    beat_id:str
    clip_id:str
    caption:str
    interacting_object_ids:tuple[str,...]=()


def compile_scene_recipe(*,world:WorldSource,fps:int,actor:ActorSource,
                         catalog:Mapping[str,ClipSource],beats:Sequence[Beat],
                         props:Sequence[StaticProp],target_frames:int|None=None):
    """Plan source frame offsets and native proof obligations, fail closed.

    Source clips include both authored endpoints. The first beat includes
    sample zero; every subsequent beat starts at source sample one, and
    sample zero is separately required for a measured physical seam audit.
    There is no arbitrary retime or padded duration. An adapter with no
    matching reviewed source states cannot use this continuous recipe.
    """
    _need(type(world) is WorldSource and _id(world.world_id) and type(world.layout_seed) is int and 0<=world.layout_seed<=0xffffffff
          and _id(world.source_adapter_id) and _sha(world.source_adapter_sha256) and _sha(world.source_environment_manifest_sha256),
          'Require a single exact source-pinned world and layout seed')
    _need(type(fps) is int and 15<=fps<=60,'Invalid original source clock')
    _need(type(actor) is ActorSource and _id(actor.actor_id) and _id(actor.asset_id)
          and _sha(actor.model_sha256) and _sha(actor.animation_sha256) and _id(actor.source_adapter_id)
          and _sha(actor.source_adapter_sha256),'Require exact actor source pins')
    _need(isinstance(beats,(list,tuple)) and 1<=len(beats)<=128 and all(type(x) is Beat for x in beats),
          'Invalid bounded typed source beats')
    _need(isinstance(props,(list,tuple)) and len(props)<=32 and all(type(x) is StaticProp for x in props),
          'Only bounded explicitly introduced static props supported')
    ids=[b.beat_id for b in beats];_need(all(_id(x) for x in ids) and len(ids)==len(set(ids)),'Duplicate/invalid beat IDs')
    _need(isinstance(catalog,Mapping) and len(catalog)<=256,'Invalid reviewed source catalog')
    beat_ix={x:i for i,x in enumerate(ids)};propmap={}
    for p in props:
        _need(_id(p.object_id) and p.object_id not in propmap and _id(p.kind) and _sha(p.geometry_recipe_sha256)
              and _vec3(p.anchor_m) and _number(p.yaw_rad,-pi,pi) and p.introduced_in_beat in beat_ix,
              'Require exact unique static prop ID, geometry recipe, anchor, and introduction')
        propmap[p.object_id]=p
    cursor=0;previous=None;frames=[];intro_clock={}
    for i,beat in enumerate(beats):
        _need(_id(beat.clip_id) and isinstance(beat.caption,str) and 1<=len(beat.caption)<=2000 and bool(beat.caption.strip()),'Invalid original caption or reviewed clip ID')
        source=catalog.get(beat.clip_id)
        _need(type(source) is ClipSource and source.clip_id==beat.clip_id and source.asset_id==actor.asset_id
              and source.model_sha256==actor.model_sha256 and source.animation_sha256==actor.animation_sha256
              and source.actor_adapter_id==actor.source_adapter_id and source.actor_adapter_sha256==actor.source_adapter_sha256
              and source.world_adapter_id==world.source_adapter_id and source.world_adapter_sha256==world.source_adapter_sha256
              and source.world_environment_manifest_sha256==world.source_environment_manifest_sha256
              and type(source.layout_seed) is int and source.layout_seed==world.layout_seed
              and type(source.source_fps) is int and source.source_fps==fps,
              'No matching reviewed source clip for immutable actor and pinned world: '+beat.clip_id)
        _need(_number(source.duration_seconds,1/fps,300) and type(source.track_count) is int and 1<=source.track_count<=1000
              and _id(source.entry_state) and _id(source.exit_state),'Invalid exact source duration/track/state contract')
        _need(isinstance(source.required_static_prop_kinds,tuple) and all(_id(x) for x in source.required_static_prop_kinds),
              'Unsupported prop requirement metadata')
        last_float=source.duration_seconds*fps;last=round(last_float)
        _need(abs(last-last_float)<=.001 and 1<=last<=MAX_TICKS,'Source duration does not align to original frame clock; no retiming')
        first=0 if i==0 else 1
        if previous is not None:
            _need(previous.exit_state==source.entry_state,'Explicit source state transition not admitted: '+ids[i-1]+' -> '+beat.beat_id)
        introduced=tuple(sorted(p.object_id for p in props if beat_ix[p.introduced_in_beat]==i))
        for o in introduced:intro_clock[o]=cursor
        present=tuple(sorted(p.object_id for p in props if beat_ix[p.introduced_in_beat]<=i))
        uses=beat.interacting_object_ids
        _need(isinstance(uses,tuple) and all(_id(o) and o in present for o in uses) and len(uses)==len(set(uses)),
              'Missing/ambiguous prop reference or interaction before introduction')
        _need(sorted(propmap[o].kind for o in uses)==sorted(source.required_static_prop_kinds),
              'Interaction does not satisfy exact reviewed source prop roles')
        count=last-first+1
        row={'id':beat.beat_id,'source_clip':source.clip_id,'source_tracks':source.track_count,'source_fps':source.source_fps,
             'source_model_sha256':source.model_sha256,'source_animation_sha256':source.animation_sha256,
             'source_first_frame':first,'source_last_frame':last,'start':cursor,'frames':count,'end':cursor+count,
             'entry_state':source.entry_state,'exit_state':source.exit_state,'caption':beat.caption,
             'original_caption_sha256':sha256(beat.caption.encode()).hexdigest(),
             'object_ids':list(present),'introduced_ids':list(introduced),'interacting_object_ids':list(uses),
             'native_requirements':['actual_continuous_world_state',*(NATIVE_BOUNDARY if i else ('actual_initial_source_pose_and_root',))]}
        if i:row['native_seam']={'previous_beat':ids[i-1],'previous_original_last_frame':cursor-1,
                                'next_source_frame_zero_required':True,'duplicate_source_frame_excluded':True,
                                'actual_world_pose_before_and_source_start_required':True,
                                'actual_boundary_verified':False}
        if present:row['native_requirements']+=list(NATIVE_STATIC)
        if introduced:row['native_requirements']+=['actual_introduction_visibility']
        if uses:row['native_requirements']+=list(NATIVE_INTERACTION)
        frames.append(row);cursor+=count;previous=source
        _need(cursor<=MAX_TICKS,'Recipe exceeds bounded original source clock')
    if target_frames is not None:
        _need(type(target_frames) is int and cursor==target_frames,'Requested duration incompatible with exact source clips; no freeze or retime')
    out={'version':VERSION,'status':'typed_recipe_planned_not_native_checked','fps':fps,'frames':cursor,
         'world':{'id':world.world_id,'layout_seed':world.layout_seed,'coordinates':'meters-y-up-right-handed',
                  'source_adapter_id':world.source_adapter_id,'source_adapter_sha256':world.source_adapter_sha256,
                  'source_environment_manifest_sha256':world.source_environment_manifest_sha256},
         'actor':{'id':actor.actor_id,'source_asset':actor.asset_id,'source_model_sha256':actor.model_sha256,'source_animation_sha256':actor.animation_sha256,
                  'source_adapter_id':actor.source_adapter_id,'source_adapter_sha256':actor.source_adapter_sha256},
         'objects':[{'id':p.object_id,'kind':p.kind,'mobility':'static','geometry_recipe_sha256':p.geometry_recipe_sha256,
                     'anchor_m':list(p.anchor_m),'yaw_rad':p.yaw_rad,'lifetime':[intro_clock[p.object_id],cursor],
                     'introduction_visible_required':True} for p in props],
         'stages':frames,'full_story_verified':False,'live_route_authorized':False}
    return {**out,'recipe_sha256':_digest(out)}
