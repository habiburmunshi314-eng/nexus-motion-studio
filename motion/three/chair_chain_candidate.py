"""Dormant exact shared-world M01 chair-chain proof candidate.

This module is deliberately separate from the generic planner, scene_route
and live registry. It accepts ONLY the code-owned literal synthetic fixture.
No arbitrary caption rewriting, broad auto selection, or approval from a
planned ledger/native-state-only success. All rendering uses the explicit
fixed proof adapter and must independently pass actual visibility/physics.
"""
from __future__ import annotations
from dataclasses import dataclass
from hashlib import sha256
import json
import math
from pathlib import Path
import re
from types import MappingProxyType

ROOT=Path(__file__).resolve().parent
VERSION='rocketbox-chair-chain-v1'
ROUTE='rocketbox_chair_chain'
CLIP='approach_turn_wave_sit'
ASSET='Male_Adult_01'
PAGE='rocketbox_chair_chain.html'
WORLD_ID='chair-chain-world-v1'
OBJECT_ID='chair-01'
CHAIR_VERSION='persistent-m01-chair-v1'
FULL_FRAMES=392
FPS=30
# Same exact fixture text is used as captions and hashed as original input.
CAPTIONS=(
 'A chair waits on the dry forest trail.',
 'An adult man walks up and stops in daylight.',
 'He turns right.',
 'He turns right again.',
 'He waves hello.',
 'He sits on the same chair.',
)
SCRIPT='\n'.join(CAPTIONS)
MODEL_SHA='3573078d5b3dbb76eb9f3ea17f702324b0df018bacf182680bde04884ea1c183'
ANIMATION_SHA='a561be52345e83d78f624c2ddc633feffb0c569a84cb0c4675c9666564dca887'
MODEL_PINS_SHA='328457c9bfbe4199fa2bb58f097c493a45046442c2d34c3de865b08bc02e4642'
ENVIRONMENT_PINS_SHA='b46dafd9b4be0b90bd84bb3478746c7370e174b81b2a9409bb07116c897fec94'
# Exact reviewed candidate shared-world pivot. This is NOT the chair pad
# center: the native local chair geometry is offset behind standing actor.
ANCHOR=(.015938483795337115,0.,-.39557389013443933)
CHAIR_YAW=-math.pi
CHAIR_LOCAL_CX=2.36309062595641e-12
CHAIR_LOCAL_CZ=-.4854492187534236
CHAIR_TOP=.4460785816993832
CHAIR_BACK_Z=-.7754492187534235
CHAIR_HIP_Z=-.4604492187534236
CHAIR_WIDTH=.50
CHAIR_DEPTH=.40
# Fixture-specific source world; approval never applies to arbitrary seeds.
LAYOUT=671492
@dataclass(frozen=True)
class Stage:
    name:str; source_clip:str; first:int; last:int; source_first:int; stage_yaw:float; source_duration:float; source_tracks:int

STAGES=(
 Stage('approach','walk_start',0,29,0,0.,.9666666388511658,55),
 Stage('stop','walk_stop',30,89,1,0.,2.,55),
 Stage('turn1','turn_right_90',90,154,1,0.,2.1666667461395264,56),
 Stage('turn2','turn_right_90',155,219,1,-math.pi/2,2.1666667461395264,56),
 Stage('wave','wave',220,304,1,-math.pi,2.8333332538604736,57),
 Stage('sit','sit_down_chair',305,391,1,-math.pi,2.9000000953674316,56),
)
STAGE_ENDS=tuple(x.last for x in STAGES)
SOURCE_FILES=('rocketbox_chair_chain_actor.mjs','rocketbox_chair_chain_world.mjs',
              'rocketbox_chair_chain_page.mjs','rocketbox_chair_chain_grove.mjs',
              'rocketbox_chair_chain_scene.mjs',PAGE,'rocketbox_cast.mjs',
              'rocketbox_environment.mjs','rocketbox_background_depth.mjs','camera_visibility.mjs',
              'prop_attach.mjs','phone_hold.mjs','phone_text_hold.mjs','door_contact.mjs',
              'rocketbox_pins.json','rocketbox_environment_pins.json',
              'rocketbox_chair_chain_actor_provenance.json','vendor/package.json','vendor/package-lock.json')
SOURCE_PIN_FILE='rocketbox_chair_chain_candidate_sources.json'
# A changed candidate source must undergo a separate reviewed proof.
SOURCE_PIN_MANIFEST_SHA='53cad0025e210fb8c1b94413f9946b495676cbe6592d551fc278105af9271ae4'
REGISTRY=MappingProxyType({
 'name':ROUTE,'version':VERSION,'status':'dormant_candidate_no_general_render_authorization',
 'auto_select':False,'page':PAGE,'source_model_sha256':MODEL_SHA,
 'source_animation_sha256':ANIMATION_SHA,'proof_scope':'one exact original fixed synthetic chair chain',
 'native_state_api':'advanceChairChain','native_raster_api':'drawFrame',
 'native_visibility_api':'measureChairChainVisibility','frame_bound':FULL_FRAMES,
 'full_story_verified':False,
})
HEX=re.compile(r'[0-9a-f]{64}\Z')
def _sha(text):
    return sha256(text.encode('utf-8')).hexdigest()
def digest(v):
    return _sha(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False))
def number(x,a,b):
    return type(x) in (int,float) and math.isfinite(x) and a<=x<=b
def integer(x,a,b):
    return type(x) is int and a<=x<=b
def vector(v,n):
    return isinstance(v,list) and len(v)==n and all(number(x,-1e6,1e6) for x in v)
def near(a,b,tol=1e-7):
    return type(a) in (int,float) and math.isfinite(a) and abs(a-b)<=tol
def near_vec(a,b,tol=1e-7):
    return vector(a,len(b)) and all(near(x,y,tol) for x,y in zip(a,b))
def angle_delta(a,b):
    return abs(math.atan2(math.sin(a-b),math.cos(a-b)))
def stage_at(n):
    if not integer(n,0,FULL_FRAMES-1):raise ValueError('Outside original fixed chair chain clock')
    return next(x for x in STAGES if x.first<=n<=x.last)
def parse_fixed_script(raw):
    # Exact code-owned source bytes, no syntactic paraphrase or broad regex.
    if not isinstance(raw,str) or raw!=SCRIPT:raise ValueError('Chair-chain candidate accepts only the exact fixed synthetic script')
    return tuple(raw.splitlines())

def actor_profile():
    # The source M01 fixes actual geometry, not a fabricated profile height,
    # skin, clothing or hairstyle. Exact profile ID remains stable.
    return {'id':_sha(SCRIPT+'|fixed-native-source|'+ASSET)[:16],
            'age':35,'female':False,'wardrobe':'modern_neutral'}

def verify_model_registry(folder=ROOT):
    for name,expected in (('rocketbox_pins.json',MODEL_PINS_SHA),('rocketbox_environment_pins.json',ENVIRONMENT_PINS_SHA)):
        if sha256((folder/name).read_bytes()).hexdigest()!=expected:
            raise ValueError('Changed exact chair-chain source pin manifest: '+name)
    p=json.loads((folder/'rocketbox_pins.json').read_text())
    if p['models'][ASSET]['sha256']!=MODEL_SHA or p['animations']['male']['sha256']!=ANIMATION_SHA or p['models'][ASSET]['license']!='MIT':
        raise ValueError('Changed exact approved source actor/animation')
    return {'model_sha256':MODEL_SHA,'animation_sha256':ANIMATION_SHA,
            'model_manifest_sha256':MODEL_PINS_SHA,'environment_manifest_sha256':ENVIRONMENT_PINS_SHA}

def verify_native_source_files(folder=ROOT):
    """Exact reviewed renderer transitive source closure and pinned asset manifests. 
    Source availability never asserts a native or raster pass.
    """
    folder=Path(folder).resolve()
    def read(relative):
        path=folder/relative
        if not path.is_file() or not path.resolve().is_relative_to(folder):
            raise ValueError('Missing/escaped exact fixed-candidate source: '+relative)
        return path.read_bytes()
    raw=read(SOURCE_PIN_FILE)
    if sha256(raw).hexdigest()!=SOURCE_PIN_MANIFEST_SHA:
        raise ValueError('Changed fixed candidate native source manifest')
    m=json.loads(raw)
    need(m.get('version')==VERSION and set(m.get('files',{}))==set(SOURCE_FILES),
         'Incomplete fixed candidate exact native source closure')
    for name,digest_value in m['files'].items():
        need(isinstance(digest_value,str) and HEX.fullmatch(digest_value) and sha256(read(name)).hexdigest()==digest_value,
             'Changed reviewed exact fixed candidate source: '+name)
    # The source closure records exact project files; the npm lockfile pins
    # Three.js package integrity. Native setup explicitly verifies real GLB
    # bytes and actual runtime motion/ground geometry, not just manifests.
    verify_model_registry(folder)
    return {'status':'exact_fixed_candidate_source_files_match_not_runtime_proof',
            'manifest_sha256':SOURCE_PIN_MANIFEST_SHA,'files':dict(m['files'])}

def resolve_fixed_proof_route(plan,meta,folder=ROOT):
    """Explicit proof-only resolver, deliberately absent from production routing."""
    validate_candidate_plan(plan,meta)
    sources=verify_native_source_files(folder)
    return {'route':ROUTE,'page':PAGE,'source_manifest_sha256':sources['manifest_sha256'],
            'world_key':candidate_world_key(plan[0]),'fixed_proof_only':True,
            'auto_select':False,'live_route_authorized':False}

def scene_graph_requirements():
    """Reusable ledger obligations, not a native evidence receipt.
    
    Complete absolute pose/anchor rows come from native verification; do not
    invent intermediate actor roots or mark existing generic ledger passed.
    """
    try:from .scene_state_ledger import NATIVE_BOUNDARY,NATIVE_STATIC,NATIVE_INTERACTION
    except ImportError:from scene_state_ledger import NATIVE_BOUNDARY,NATIVE_STATIC,NATIVE_INTERACTION
    recipe={'local_center_x_m':CHAIR_LOCAL_CX,'local_center_z_m':CHAIR_LOCAL_CZ,'width_m':CHAIR_WIDTH,
            'depth_m':CHAIR_DEPTH,'top_m':CHAIR_TOP,'local_back_z_m':CHAIR_BACK_Z,'local_seated_hip_z_m':CHAIR_HIP_Z}
    return {'version':'fixed-candidate-scene-graph-v1','world':{'id':WORLD_ID,'layout_seed':LAYOUT,'coordinates':'meters-y-up-right-handed'},
            'actor':{'id':actor_profile()['id'],'source_asset':ASSET,'source_model_sha256':MODEL_SHA,'source_animation_sha256':ANIMATION_SHA},
            'objects':[{'id':OBJECT_ID,'kind':'chair','mobility':'static','world_id':WORLD_ID,
                        'geometry_recipe_sha256':digest(recipe),'anchor_semantics':'ground_group_pivot_relative_to_standing_actor',
                        'anchor_m':list(ANCHOR),'yaw_rad':CHAIR_YAW,'introduced_at_frame':0,'lifetime':[0,FULL_FRAMES],
                        'introduction_visible_required':True,'native_requirements':list(NATIVE_STATIC+NATIVE_INTERACTION)}],
            'stages':[{'id':s.name,'start':s.first,'end':s.last+1,'source_clip':s.source_clip,
                       'source_first_frame':s.source_first,'original_caption_sha256':_sha(c),
                       'object_ids':[OBJECT_ID],'native_boundary_required':i>0,
                       'native_requirements':list(NATIVE_BOUNDARY) if i else ['actual_introduction_visibility']}
                      for i,(s,c) in enumerate(zip(STAGES,CAPTIONS))],
            'native_state_adapter_verified':False,'continuous_native_story_authorized':False}

def _expected():
    a=actor_profile();graph=scene_graph_requirements();g=digest(graph)
    shots=[]
    for s,c in zip(STAGES,CAPTIONS):
        shots.append({'text':c,'scene':'forest','location':'forest','light':'day','wet':False,
                      'parked':False,'action':'default','crowd_count':0,'actor_profile':dict(a),
                      'layout':LAYOUT,'camera':'push','start':s.first,'frames':s.last-s.first+1,
                      'rocketbox_version':VERSION,'rocketbox_clip':CLIP,'rocketbox_asset':ASSET,
                      'rocketbox_group':0,'rocketbox_frames':FULL_FRAMES,
                      'persistent_chair_version':CHAIR_VERSION,'persistent_chair_object_id':OBJECT_ID,
                      'chair_anchor_m':list(ANCHOR),'chair_yaw_rad':CHAIR_YAW,
                      'scene_state_world_id':WORLD_ID,'chair_chain_stage':s.name,
                      'scene_graph_requirements_sha256':g,'original_caption_sha256':_sha(c)})
    meta={'status':'candidate_plan_held_not_native_verified','plan_id':digest(shots),
          'frames':FULL_FRAMES,'routes':[ROUTE]*len(shots),'proof':False,
          'needs_cast':False,'needs_vehicle':False,'needs_rocketbox':True,
          'source_script_sha256':_sha(SCRIPT),'scene_graph_requirements':graph,
          'candidate_registry':dict(REGISTRY),'full_story_verified':False,
          'live_route_authorized':False}
    return shots,meta

def build_candidate(raw=SCRIPT):
    parse_fixed_script(raw);verify_model_registry()
    return _expected()

def eligible_candidate(q):
    """Only a code-owned original stage shot; not a production route gate."""
    if not isinstance(q,dict):return False
    return any(q==s for s in _expected()[0])

def validate_candidate_plan(plan,meta):
    target,wanted=build_candidate()
    if plan!=target or meta!=wanted or digest(plan)!=meta.get('plan_id'):
        raise ValueError('Changed original fixed chair-chain plan/script/actor/clock')
    if '\n'.join(q['text'] for q in plan)!=SCRIPT:
        raise ValueError('Fixed original captions were rewritten')
    return True

def candidate_world_key(q):
    if not eligible_candidate(q):raise ValueError('Unqualified fixed scene-state candidate shot')
    return (VERSION,WORLD_ID,LAYOUT,0,FULL_FRAMES,ASSET,CLIP,actor_profile()['id'],OBJECT_ID,
            ANCHOR,CHAIR_YAW)

def candidate_preflight(raw):
    try:
        plan,meta=build_candidate(raw)
    except ValueError as e:
        return {'status':'held_not_exact_fixed_candidate','reason':str(e),'full_story_verified':False}
    return {'status':'visual_continuity_held','reason':'candidate_plan_requires_actual_native_scene_state_and_raster_proof',
            'plan_status':meta['status'],'plan_id':meta['plan_id'],'frames':FULL_FRAMES,
            'actor':actor_profile()['id'],'source_asset':ASSET,'scene_graph_requirements':meta['scene_graph_requirements'],
            'full_story_verified':False,'live_route_authorized':False}

# Native evidence contract for this one exact fixture. Numeric constants below
# are the authored source/geometry candidate contract, not generic physics
# shortcuts. A local native tick pass remains distinct from visual approval.
CHAIR_GEOMETRY_SHA='0baa7b04179b550d64f3656cdb673ae1cd9b0cd9aa2cc5ba6558243875fc0bd3'
GROUND_CORRECTION_MAX=.06
STEP_MAX=.075
YAW_STEP_MAX=.06
SLIP_MAX=.032
CONTACT_CORRECTION_MAX=.014
CAMERA_MARKS=((0,31,7.2,1.66),(29,37,6.4,1.65),(89,48,4.9,1.67),(154,74,4.65,1.65),
              (219,106,4.65,1.63),(304,123,4.5,1.59),(391,136,4.3,1.53))
GROVE_PLACES=(
 (-5.8,-3.5,10.8,.44),(-6.2,.2,12.4,1.6),(-5.,3.8,11.6,2.6),(-6.4,8.1,13.1,.75),
 (-5.3,12.5,9.6,1.9),(-9.,-5.,13.5,2.8),(-9.6,-1.7,12.,4.5),(-8.7,4.4,12.8,3.3),
 (-9.4,10.5,13.8,.9),(-12.8,-3.8,13.4,4.2),(-12.8,2.2,12.2,2.8),(-13.7,7.8,14.4,3.4),
 (-13.2,14.,13.7,5.8),(-16.8,-6.2,14.1,.3),(-17.7,0.,13.4,4.),(-16.4,5.1,15.2,3.9),
 (-19.1,10.9,14.5,.6),(-16.9,15.4,14.,2.3),
)
GROVE_FILES=('tevy/european-beech-lod1.glb','tevy/silver-birch-lod1.glb','tevy/scots-pine-lod2.glb')

def need(test,why):
    if not test:raise ValueError(why)

def native_track_spec():
    """Generic normalized scene track spec supplied after route-specific audit."""
    try:from .native_scene_track import VERSION as NATIVE_VERSION
    except ImportError:from native_scene_track import VERSION as NATIVE_VERSION
    return {'version':NATIVE_VERSION,'frames':FULL_FRAMES,'worldId':WORLD_ID,
            'actor':{'id':actor_profile()['id'],'sourceModelSha256':MODEL_SHA,'sourceAnimationSha256':ANIMATION_SHA},
            'objects':[{'id':OBJECT_ID,'kind':'chair','geometrySha256':CHAIR_GEOMETRY_SHA,'anchor':list(ANCHOR),
                        'yaw':CHAIR_YAW,'minGroundedLegs':4,'lifetime':[0,FULL_FRAMES]}],
            'maxRootStepM':STEP_MAX,'maxYawStepRad':YAW_STEP_MAX}

def _chair_boxes():
    boxes=[]
    def box(name,w,h,d,x,y,z):
        # Exact yaw=-pi flips horizontal local axes; world AABB extents
        # unchanged for these source procedural axis-aligned boxes.
        center=[ANCHOR[0]-x,ANCHOR[1]+y,ANCHOR[2]-z]
        half=[w/2,h/2,d/2]
        boxes.append({'name':name,'min':[v-a for v,a in zip(center,half)],
                      'max':[v+a for v,a in zip(center,half)]})
    box('chair_pad',.50,.055,.40,CHAIR_LOCAL_CX,CHAIR_TOP-.0275,CHAIR_LOCAL_CZ)
    for sx in (-1,1):
        for sz in (-1,1):
            box('chair_leg',.045,CHAIR_TOP-.055,.045,CHAIR_LOCAL_CX+sx*(.50/2-.035),
                (CHAIR_TOP-.055)/2,CHAIR_LOCAL_CZ+sz*(.40/2-.035))
    for sx in (-1,1):
        box('chair_back_post',.042,.43,.045,CHAIR_LOCAL_CX+sx*(.50/2-.035),CHAIR_TOP+.20,CHAIR_BACK_Z)
    box('chair_back_rail',.50,.15,.045,CHAIR_LOCAL_CX,CHAIR_TOP+.31,CHAIR_BACK_Z)
    return boxes

def validate_chair_meta(m):
    need(isinstance(m,dict),'Missing actual persistent chair metadata')
    for k,v in {'cx':CHAIR_LOCAL_CX,'cz':CHAIR_LOCAL_CZ,'w':.50,'d':.40,'top':CHAIR_TOP,'backZ':CHAIR_BACK_Z,'hipZ':CHAIR_HIP_Z}.items():
        need(near(m.get(k),v,1e-8),'Changed exact native chair calibration '+k)
    need(m.get('version')==CHAIR_VERSION and m.get('objectId')==OBJECT_ID and m.get('geometrySha256')==CHAIR_GEOMETRY_SHA,
         'Changed persistent native chair identity/source geometry')
    need(near_vec(m.get('anchor'),ANCHOR,1e-7) and near(m.get('yaw'),CHAIR_YAW,1e-8) and m.get('meshCount')==8 and m.get('legs')==4 and number(m.get('maxGroundError'),0,1e-6),
         'Native chair anchor/orientation/grounded legs changed')
    center=[ANCHOR[0]-CHAIR_LOCAL_CX,CHAIR_TOP-.0275,ANCHOR[2]-CHAIR_LOCAL_CZ]
    need(near_vec(m.get('center'),center,1e-7),'Native pad center differs from declared persistent ground pivot')
    boxes=m.get('bounds')
    need(isinstance(boxes,list) and len(boxes)==8,'Exact native chair bounds missing')
    for actual,expected in zip(boxes,_chair_boxes()):
        need(isinstance(actual,dict) and actual.get('name')==expected['name'] and near_vec(actual.get('min'),expected['min'],1e-6) and near_vec(actual.get('max'),expected['max'],1e-6),
             'Exact native grounded chair component bounds changed')
    return m

def validate_grove(g):
    need(isinstance(g,dict) and g.get('groveVersion')=='chair-chain-far-grove-v1' and g.get('trees')==18 and g.get('triangles')==184344 and g.get('protectedVolumeIntersections')==0 and g.get('license')=='CC0-1.0' and number(g.get('minimumVolumeCenterDistance'),2,200),
         'Missing exact grounded far grove and protected scene volume evidence')
    pins={r['file']:r for r in json.loads((ROOT/'rocketbox_environment_pins.json').read_text())}
    expected=[]
    for j,file in enumerate(GROVE_FILES):
        for i,(x,z,h,yaw) in enumerate(GROVE_PLACES):
            if i%3==j:
                p=pins[file];expected.append((file,p['sha256'],x,z,yaw,h/p['dimensions']['y']))
    rows=g.get('placements')
    need(isinstance(rows,list) and len(rows)==18,'Missing native grove position records')
    for row,(file,sha,x,z,yaw,scale) in zip(rows,expected):
        need(isinstance(row,dict) and row.get('file')==file and row.get('sha256')==sha and near(row.get('x'),x) and near(row.get('z'),z) and near(row.get('yaw'),yaw) and near(row.get('scale'),scale) and number(row.get('y'),-5,20) and near_vec(row.get('groundPoint'),[x,row['y'],z]),
             'Far grove native placement/source/ground ray changed')
    return g

def validate_native_meta(q,m):
    need(eligible_candidate(q),'Native setup not tied to exact original fixed candidate')
    need(isinstance(m,dict) and m.get('world')==WORLD_ID and m.get('actor')==q['actor_profile']['id'] and m.get('modelSha256')==MODEL_SHA and m.get('animSha256')==ANIMATION_SHA,
         'Wrong native continuous world/actor/source pins')
    need(m.get('maxFrames')==FULL_FRAMES and m.get('stages')==list(STAGE_ENDS) and m.get('environment')=='woodland-clearing-v1' and m.get('license')=='CC0' and m.get('trees')==48 and m.get('treeTriangles')==317298 and m.get('grassClusters')==8500 and m.get('terrainMeshes')==3,
         'Changed native shared woodland source or original stage clock')
    validate_chair_meta(m.get('chair'));validate_grove(m.get('grove'))
    a=m.get('actorStats')
    need(isinstance(a,dict) and a.get('triangles')==7440 and a.get('bones')==80 and a.get('skinned')==3 and a.get('sourceVersion')==VERSION and a.get('sourceClip')==CLIP and a.get('maxFrames')==FULL_FRAMES and a.get('ticks')==FULL_FRAMES and a.get('stageEnds')==list(STAGE_ENDS),
         'Exact native M01 mesh/rig/source stage contract mismatch')
    need(near_vec(a.get('anchor'),ANCHOR,2e-6) and near_vec(a.get('chairCenter'),[ANCHOR[0],CHAIR_TOP,ANCHOR[2]-CHAIR_LOCAL_CZ],2e-6) and near(a.get('chairYaw'),CHAIR_YAW,1e-8),
         'Native actor stop/turn anchor does not match persistent chair')
    soles=a.get('soleSamples')
    need(isinstance(soles,dict) and set(soles)=={'left','right'} and all(integer(x,12,3000) for x in soles.values()),
         'Missing actual native M01 shoe mesh sample count')
    need(isinstance(a.get('seams'),list) and len(a['seams'])==len(STAGES)-1 and isinstance(a.get('stages'),dict) and set(a['stages'])=={s.name for s in STAGES},
         'Missing all actual native stage seam or cumulative contact evidence')
    return m

def _q_angle(a,b):
    na=math.hypot(*a);nb=math.hypot(*b)
    need(na>0 and nb>0,'Invalid quantized actual source rotation')
    dot=sum(x*y for x,y in zip(a,b))/(na*nb)
    return 2*math.acos(min(1,abs(dot)))

def _check_pose(values,quantization,count):
    need(isinstance(values,list) and len(values)==count*7 and all(integer(x,-1000*quantization,1000*quantization) for x in values),
         'Missing exact quantized source world bone/actor transform')
    for j in range(0,len(values),7):
        need(abs(math.hypot(*values[j+3:j+7])/quantization-1)<2.5/quantization+1e-8,
             'Malformed quantized native bone orientation')
    return values

def validate_seam(seam,stage,previous):
    need(isinstance(seam,dict) and seam.get('from')==stage_at(stage.first-1).name and seam.get('to')==stage.name and seam.get('at')==stage.first and seam.get('quantization')==1000000,
         'Wrong original native source transition seam')
    a=_check_pose(seam.get('beforePose'),1000000,80);b=_check_pose(seam.get('sourceStartPose'),1000000,80)
    need(all(abs(x-y/100)<=.51 for x,y in zip(previous['pose'][:560],a)),
         'Native source-frame-zero seam before pose not actual prior original tick')
    dp=max(math.dist(a[i:i+3],b[i:i+3])/1000000 for i in range(0,560,7))
    da=max(_q_angle(a[i+3:i+7],b[i+3:i+7]) for i in range(0,560,7))
    # The pinned M01 world-bone ordering has actual pelvis at index zero.
    gap=math.dist(a[:3],b[:3])/1000000
    need(number(seam.get('maxPoint'),0,.004) and number(seam.get('maxAngle'),0,.012) and number(seam.get('rootGap'),0,.003) and dp<=.004003 and da<=.012004 and gap<=.003003 and near(seam['maxPoint'],dp,3e-6) and near(seam['maxAngle'],da,4e-6) and near(seam['rootGap'],gap,3e-6),
         'Native actor source seam position, orientation or root discontinuity')
    return seam

def _median(v):
    if not v:return 0.
    s=sorted(v);m=len(s)//2
    return s[m] if len(s)%2 else (s[m-1]+s[m])/2

def _p95(v):
    if not v:return 0.
    s=sorted(v);return s[math.floor((len(s)-1)*.95)]

def validate_actor_tick(row,n,actor_stats,prior=None):
    """Independent raw source row verification; scene/prop checked separately."""
    st=stage_at(n);si=STAGES.index(st)
    need(isinstance(row,dict) and type(row.get('frame')) is int and row['frame']==n and row.get('stage')==st.name and row.get('sourceClip')==st.source_clip and type(row.get('sourceFrame')) is int and row['sourceFrame']==st.source_first+n-st.first and near(row.get('stageYaw'),st.stage_yaw,1e-8),
         'Wrong native original frame/source stage/clock')
    hip=row.get('hip');pos=row.get('position');h=row.get('pelvisHeading');yaw=row.get('headingYaw');corr=row.get('correction')
    need(vector(hip,3) and vector(pos,3) and vector(h,3) and number(yaw,-math.pi,math.pi) and abs(h[1])<=1e-9 and abs(math.hypot(*h)-1)<1e-9 and angle_delta(math.atan2(h[0],h[2]),yaw)<1e-9 and number(corr,-GROUND_CORRECTION_MAX,GROUND_CORRECTION_MAX) and near(pos[1],corr),
         'Actual native root/heading/ground correction malformed')
    pose=_check_pose(row.get('pose'),10000,81)
    need(near_vec([x/10000 for x in pose[:3]],hip,1e-4) and near_vec([x/10000 for x in pose[-7:-4]],pos,1e-4) and _q_angle(pose[-4:],[0,math.sin(st.stage_yaw/2),0,math.cos(st.stage_yaw/2)])<.0003,
         'Actual native root/source transform disagrees with quantized world pose')
    step=row.get('step');step_corr=row.get('stepCorrection')
    need(number(step,0,STEP_MAX) and vector(step_corr,2) and math.hypot(*step_corr)<=CONTACT_CORRECTION_MAX+1e-9 and (si<4 or near_vec(step_corr,[0,0])),
         'Actual source step or contact correction exceeded bound')
    if prior is None:
        need(n==0 and near(step,0) and near_vec([hip[0],hip[2]],[0,-2.4],1e-5),'Native chair chain did not begin at original approach anchor')
    else:
        need(prior['frame']==n-1 and near(step,math.dist(hip,prior['hip']),1e-7) and angle_delta(yaw,prior['headingYaw'])<=YAW_STEP_MAX+1e-9,
             'Native absolute pelvis root/heading jumped between original ticks')
    contact=row.get('contact')
    need(isinstance(contact,dict) and set(contact)=={'left','right'},'Missing actual source shoe contact')
    gaps=[];support=0;contact_total=0
    for side,v in contact.items():
        p,g,delta=v.get('minPoint'),v.get('groundPoint'),v.get('minGap');count=v.get('contactVertices');samples=v.get('samples')
        need(vector(p,3) and vector(g,3) and number(delta,-.002,.18) and abs(g[1])<=1e-5 and near(p[0],g[0]) and near(p[2],g[2]) and near(p[1]-g[1],delta) and samples==actor_stats['soleSamples'][side] and integer(count,0,samples) and v.get('phase')==('contact' if count else 'swing'),
             'Actual native chair-chain mesh sole support ray failed')
        gaps.append(delta);contact_total+=count;support+=bool(count)
    need(support in (1,2) and row.get('supportCount')==support and contact_total>=5 and abs(min(gaps))<=.002,
         'Native chair-chain lost actual supported shoe')
    slip=row.get('slipDistances')
    need(isinstance(slip,list) and len(slip)<=sum(actor_stats['soleSamples'].values()) and all(number(x,0,SLIP_MAX) for x in slip) and row.get('slipSamples')==len(slip) and near(row.get('slipMax'),max(slip,default=0),1e-9) and near(row.get('slipMedian'),_median(slip),1e-9),
         'Actual common-contact slip samples or per-tick median/max changed')
    ik=row.get('ik')
    expected=0.
    if st.source_clip=='walk_start' and 20<=row['sourceFrame']<29:
        f=row['sourceFrame'];t=(f-20)/4 if f<=24 else (29-f)/5
        expected=.055*t*t*(3-2*t)
    need(isinstance(ik,dict) and near(ik.get('lift'),expected,1e-8) and number(ik.get('targetError'),0,.0001) and number(ik.get('lengthError'),0,1e-6) and number(ik.get('orientationError'),0,1e-6),
         'Unverified native bounded ankle IK or exact anatomy correction')
    if n==st.first and si:
        validate_seam(row.get('seam'),st,prior)
    else:
        need(row.get('seam') is None,'Unexpected source seam outside stage start')
    return {'contact_vertices':contact_total,'slip':slip,'step':step,'step_correction':math.hypot(*step_corr),'ground_correction':abs(corr)}

def validate_chair_tick(row,n,m,*,baseline=False):
    c=row.get('chairClearance')
    need(isinstance(c,dict) and c.get('tested')==4803 and c.get('hits')==0 and c.get('hardTriangleHits')==0 and c.get('padTriangleHits')==0 and number(c.get('closest'),0,20) and integer(c.get('padViolations'),0,4803) and number(c.get('penetration'),0,.006) and integer(c.get('seatContact'),0,4803) and number(c.get('padCompression'),0,.020),
         'Actual persistent chair hard collision or soft support geometry failed')
    if not baseline:
        need(type(c.get('deepPadTriangleHits')) is int and c['deepPadTriangleHits']==0,
             'Missing/rejected seated soft-pad deep triangle surface evidence')
        surface_min=c.get('clippedSurfaceMinimum');surface_n=c.get('clippedSurfaceTriangles')
        soft_n=c.get('softPadContactTriangles');support_n=c.get('supportNearTriangles');vertex_gap=c.get('vertexSeatGap')
        need(all(k in c for k in ('clippedSurfaceMinimum','clippedSurfaceTriangles','softPadContactTriangles','supportNearTriangles','vertexSeatGap'))
             and integer(surface_n,0,7440) and integer(soft_n,0,7440) and integer(support_n,soft_n,7440)
             and ((surface_n==0 and surface_min is None) or (surface_n>0 and number(surface_min,CHAIR_TOP-.056,CHAIR_TOP+.006)))
             and (vertex_gap is None or number(vertex_gap,-.006,20)),
             'Invalid clipped deformed triangle and vertex support geometry')
        if n<305:need(surface_n==soft_n==support_n==0,'Unexpected clipped soft contact before sitting')
        pad_top=CHAIR_TOP-c['padCompression']
        lows=[x for x in (surface_min,None if vertex_gap is None else vertex_gap+pad_top) if x is not None]
        physical_min=min(lows) if lows else None
        expected_compression=max(0,CHAIR_TOP-physical_min-.002) if n>=305 and physical_min is not None else 0
        expected_gap=None if physical_min is None else physical_min-pad_top
        need(near(c['padCompression'],expected_compression,1e-8)
             and ((expected_gap is None and c.get('seatGap') is None) or (expected_gap is not None and near(c.get('seatGap'),expected_gap,1e-8))),
             'Native bounded cushion compression/gap differs from actual clipped surface/vertex minimum')
        if n>=342:
            need(surface_n>0 and support_n>0,'No actual clipped seated triangle within the calibrated 6mm support band')
    if n<305:
        need(c['padViolations']==0 and c['penetration']==0 and c['padCompression']==0,
             'Chair pad changed or was penetrated before actual sitting')
    gap=c.get('seatGap')
    if gap is not None:need(number(gap,-.006,20),'Native seat gap outside actual geometry bounds')
    if n>=342:
        need(number(gap,-.006,.006) and c['seatContact']>=3,'Actual chair missed expected seated support')
    state=row.get('sceneState',{});objects=state.get('objects')
    need(isinstance(objects,list) and len(objects)==1 and objects[0].get('id')==OBJECT_ID and near(objects[0].get('padCompression'),c['padCompression'],1e-9),
         'Persistent chair object ID/soft pad state differs from native contact row')
    return c

def _camera_expected(n,root):
    a,b=next((a,b) for a,b in zip(CAMERA_MARKS,CAMERA_MARKS[1:]) if n<=b[0])
    u=(n-a[0])/(b[0]-a[0]);t=u*u*(3-2*u)
    az=math.radians(a[1]+(b[1]-a[1])*t);dist=a[2]+(b[2]-a[2])*t;h=a[3]+(b[3]-a[3])*t
    target=[(root[0]+ANCHOR[0])/2,.89 if n>341 else .90,(root[2]+ANCHOR[2]+.4854492187534236)/2]
    pos=[target[0]+math.sin(az)*dist,h,target[2]+math.cos(az)*dist]
    return pos,target

def _dot(a,b):
    return sum(x*y for x,y in zip(a,b))
def _sub(a,b):
    return [x-y for x,y in zip(a,b)]
def _cross(a,b):
    return [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]
def _unit(a):
    n=math.hypot(*a);need(n>1e-9,'Degenerate exact native camera basis')
    return [v/n for v in a]
def _project(points,eye,target):
    forward=_unit(_sub(target,eye));right=_unit(_cross(forward,[0,1,0]));up=_cross(right,forward)
    k=math.tan(math.radians(43)/2);mx=my=0.
    for point in points:
        v=_sub(point,eye);depth=_dot(v,forward);need(.04<depth<260,'Actual native actor/prop leaves camera depth')
        mx=max(mx,abs(_dot(v,right)/(depth*k*(9/16))))
        my=max(my,abs(_dot(v,up)/(depth*k)))
    return mx,my

def validate_camera(row,n,chair):
    c=row.get('cameraProof');root=row['sceneState']['actor']['root'];pos,target=_camera_expected(n,root)
    need(isinstance(c,dict) and near_vec(c.get('position'),pos,1e-6) and near_vec(c.get('target'),target,1e-6) and c.get('visibleBones')==80 and number(c.get('maxBoneX'),0,.88) and number(c.get('maxBoneY'),0,.90) and number(c.get('maxChairX'),0,.90) and number(c.get('maxChairY'),0,.90),
         'Actual master-camera path/actor/chair framing changed')
    pts=[[v/1e4 for v in row['pose'][i:i+3]] for i in range(0,560,7)]
    x,y=_project(pts,pos,target)
    need(near(c['maxBoneX'],x,.0004) and near(c['maxBoneY'],y,.0004),
         'Actual sample camera bone framing differs from measured world pose')
    # The chair group remains immutable; only pad top compresses downward.
    boxes=chair['bounds'];points=[]
    for b in boxes:
        lo=b['min'];hi=list(b['max'])
        if b['name']=='chair_pad':hi[1]-=row['chairClearance']['padCompression']
        for x in (lo[0],hi[0]):
            for y in (lo[1],hi[1]):
                for z in (lo[2],hi[2]):points.append([x,y,z])
    x,y=_project(points,pos,target)
    need(near(c['maxChairX'],x,.001) and near(c['maxChairY'],y,.001),
         'Actual native chair framing differs from persistent measured bounds')
    return c

def validate_native_ticks(shots,native_meta,rows):
    """Complete corrected native state requires actual triangle contact checks."""
    return _validate_native_ticks(shots,native_meta,rows,baseline=False)

def validate_native_baseline_ticks(shots,native_meta,rows):
    """Prior state only, not corrected physical proof; deep surface not validated."""
    return _validate_native_ticks(shots,native_meta,rows,baseline=True)

def _validate_native_ticks(shots,native_meta,rows,*,baseline):
    """Validate complete actual native original clock. Not visual release."""
    target,planning_meta=build_candidate()
    validate_candidate_plan(shots,planning_meta)
    m=validate_native_meta(shots[0],native_meta);a=m['actorStats']
    need(isinstance(rows,list) and len(rows)==FULL_FRAMES,'Need all 392 actual native state ticks')
    stages={s.name:[] for s in STAGES};slips=[];states=[];seams=[]
    for n,r in enumerate(rows):
        s=validate_actor_tick(r,n,a,rows[n-1] if n else None)
        stages[r['stage']].append(s);slips.extend(s['slip'])
        if r.get('seam') is not None:seams.append(r['seam'])
        validate_chair_tick(r,n,m,baseline=baseline)
        state=r.get('sceneState')
        need(isinstance(state,dict) and isinstance(state.get('actor'),dict) and state['actor'].get('root')==r['hip'] and near(state['actor'].get('yaw'),r['headingYaw']) and near_vec(state['actor'].get('modelBase'),r['position']),
             'Actual normalized scene-state root/heading does not match native source row')
        states.append(state);validate_camera(r,n,m['chair'])
    # Global route-specific measured values independently recomputed from
    # all source rows. No summary or passed boolean alone can qualify.
    need(seams==a['seams'] and a.get('slipSamples')==len(slips) and near(a.get('maxSlip'),max(slips,default=0),1e-9) and near(a.get('slipP95'),_p95(slips),1e-9) and a.get('minContacts')==min(v['contact_vertices'] for s in stages.values() for v in s) and near(a.get('maxStep'),max(v['step'] for s in stages.values() for v in s),1e-9),
         'Native all-tick gesture/pose/contact summary differs from actual rows')
    for stage in STAGES:
        v=stages[stage.name];ss=[x for r in v for x in r['slip']];stat=a['stages'][stage.name]
        expected={'ticks':len(v),'minContactVertices':min(x['contact_vertices'] for x in v),
                  'maxSlip':max(ss,default=0),'maxStep':max(x['step'] for x in v),
                  'maxHorizontalCorrection':max(x['step_correction'] for x in v),
                  'maxGroundCorrection':max(x['ground_correction'] for x in v),
                  'slipSamples':len(ss),'slipP95':_p95(ss)}
        need(stat.keys()==expected.keys() and all(near(stat.get(k),x,1e-9) for k,x in expected.items()),
             'Native actual stage contact summary mismatch: '+stage.name)
    need(angle_delta(rows[154]['headingYaw'],-math.pi/2)<.01 and angle_delta(rows[219]['headingYaw'],-math.pi)<.01 and near_vec(a['anchor'],[rows[219]['hip'][0],0,rows[219]['hip'][2]],1e-7),
         'Authored approach/two turns do not reach exact absolute pre-chair anchor')
    end=rows[-1]['hip']
    need(number(end[1],.57,.65) and abs(end[0]-ANCHOR[0])<.03 and abs(end[2]-(ANCHOR[2]-CHAIR_HIP_Z))<.03 and rows[-1]['chairClearance']['seatContact']>=3,
         'Actual final seated actor not at the same persistent chair')
    try:from .native_scene_track import validate_track
    except ImportError:from native_scene_track import validate_track
    track=validate_track(native_track_spec(),states)
    return {'status':('fixed_candidate_baseline_state_only_deep_triangle_unverified' if baseline else 'fixed_candidate_actual_native_state_checked_not_visual_release'),'frames':FULL_FRAMES,
            'deep_pad_triangle_verified':not baseline,
            'plan_id':planning_meta['plan_id'],'source_actor':native_track_spec()['actor'],
            'persistent_chair_geometry_sha256':CHAIR_GEOMETRY_SHA,'native_scene_track':track,
            'source_seams':len(seams),'slip_samples':len(slips),'slip_p95_m':_p95(slips),
            'full_story_verified':False,'live_route_authorized':False}

def validate_native_sample(q,i,offset,res,native_meta,tick):
    validate_native_meta(q,native_meta)
    need(integer(i,0,q['frames']-1) and offset==q['start']-q['rocketbox_group'] and offset+i==tick.get('frame'),
         'Native sample differs from original fixed shot clock')
    raw={k:v for k,v in tick.items() if k!='cameraProof'}
    need(isinstance(res,dict) and res.get('actor')==q['actor_profile']['id'] and res.get('modelSha256')==MODEL_SHA and res.get('animSha256')==ANIMATION_SHA and res.get('chain')==raw and res.get('sceneState')==tick['sceneState'] and res.get('pose')==tick['pose'] and res.get('cameraProof')==tick['cameraProof'] and res.get('pos')==dict(zip(('x','y','z'),tick['sceneState']['actor']['root'])) and integer(res.get('triangles'),100000,10000000),
         'Actual native raster actor/scene/pose/camera differs from its verified original tick')
    return {k:v for k,v in res.items() if k!='jpeg'}

def validate_visibility(q,n,native_meta,value):
    """Actual low-resolution actor + chair depth masks, not assumed visibility."""
    validate_native_meta(q,native_meta)
    need(isinstance(value,dict) and value.get('world')==WORLD_ID and value.get('actor')==q['actor_profile']['id'] and type(value.get('frame')) is int and value['frame']==n,
         'Native visibility measurement tied to another world/actor/clock')
    def valid_mask(m,min_pixels,min_ratio):
        need(isinstance(m,dict),'Missing measured native depth mask')
        a,v,r=m.get('actorPixels'),m.get('visiblePixels'),m.get('ratio')
        need(integer(a,min_pixels,96*170) and integer(v,0,min(96*170,a+3)) and number(r,min_ratio,1) and near(r,min(1,v/a),1e-8),
             'Measured native depth visibility failed: '+str(m))
        return m
    actor=valid_mask(value.get('actorVisibility'),200,.90)
    # Explicit initial introduction must have materially visible chair;
    # seated actor may occlude part of the chair naturally. Keep all actual
    # counts, never claim fully visible prop from only its scene graph ID.
    chair=valid_mask(value.get('chairVisibility'),35,.80 if n<30 else 0.)
    if n<30:need(chair['visiblePixels']>=60,'Persistent chair not materially visible during introduction')
    return {'world':WORLD_ID,'frame':n,'actor':q['actor_profile']['id'],'actorVisibility':actor,'chairVisibility':chair}
