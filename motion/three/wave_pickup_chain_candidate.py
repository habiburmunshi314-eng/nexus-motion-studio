"""Exact dormant continuous-world wave/stance/carton proof candidate.

This route is not part of default scene_route or generic script planning.
One code-owned literal synthetic fixture maps to an already reviewed native
adapter. Static table clock and dynamic carton obligations remain distinct
from actual physics/raster proof. No live authorization follows from this plan.
"""
from __future__ import annotations
from hashlib import sha256
from pathlib import Path
from types import MappingProxyType
import json
import re

try:
    from .scene_recipe_clock import ActorSource,WorldSource,ClipSource,StaticProp,Beat,compile_scene_recipe
except ImportError:
    from scene_recipe_clock import ActorSource,WorldSource,ClipSource,StaticProp,Beat,compile_scene_recipe

ROOT=Path(__file__).resolve().parent
VERSION='rocketbox-wave-pickup-chain-v1'
ROUTE='rocketbox_wave_pickup_chain'
PAGE='rocketbox_wave_pickup_chain.html'
CLIP='wave_step_pickup'
WORLD_ID='woodland-prop-chain-proof-01'
ACTOR_ID='87e0b964a8ff1452'
ASSET='Male_Adult_01'
LAYOUT=671492
FPS=30
FULL_FRAMES=182
STAGE_ENDS=(85,145,181)
GRASP_FRAME=161
TABLE_ID='table-01'
CARTON_ID='carton-01'
GRIP_ID=ACTOR_ID+':left-hand'
TABLE_ANCHOR=(.2650198128914565,0,.7644494228787088)
CARTON_REST=(.06584912786516153,.7767106722781135,.5721773052808249)
CARTON_QUAT=(0,-.8919915111242068,0,.4520521475254309)
MODEL_SHA='3573078d5b3dbb76eb9f3ea17f702324b0df018bacf182680bde04884ea1c183'
WAVE_SHA='a561be52345e83d78f624c2ddc633feffb0c569a84cb0c4675c9666564dca887'
DONOR_SHA='5fdd3c2a8476c74119b4a5f1e56c74f5b3410338d8103144052a0fa7de41e2c4'
MANNEQUIN_SHA='3d1306e089f6374dc48fa6eb1354e94bd2ef4a8b1a90886ae23821cbfda93d3d'
RECIPE_SHA='2ff0376b29758ebf7d1f683c98fca61d522e5694bc99df4278eee2ce892c19ff'
TABLE_GEOMETRY_SHA='6283a0c87241c952b8a1a3605b055e13a8714adeb425dcc2ae96346448ddf1df'
CARTON_GEOMETRY_SHA='77d924ca6e18985f5238a48ab9c2a48ddf62ac1b0e0cffc5bb24edd089ed0d6c'
ENVIRONMENT_PINS_SHA='b46dafd9b4be0b90bd84bb3478746c7370e174b81b2a9409bb07116c897fec94'
MODEL_PINS_SHA='328457c9bfbe4199fa2bb58f097c493a45046442c2d34c3de865b08bc02e4642'
CAPTIONS=('A man waves beside a carton on a table.','He shifts his stance.','He lifts the carton.')
SCRIPT='\n'.join(CAPTIONS)
# The reviewed native adapter supplies 30 Hz stage output. Bridge is
# procedural (80 local bone position+quaternion channel pairs) and pickup
# uses the exact donor GLB's 67 tracks through existing authored n/2 sampling;
# these are adapter output spans, not raw donor duration invented by a planner.
STAGES=(
    ('wave','wave',2.8333332538604736,57,'standing','standing',()),
    ('bridge','grounded_stance_bridge_v1',2.,160,'standing','pickup_ready',()),
    ('pickup','pickup_carton_adapted_v1',1.2,67,'pickup_ready','holding',('table',)),
)
SOURCE_FILES=(PAGE,'rocketbox_wave_pickup_chain_scene.mjs','rocketbox_wave_pickup_chain_provenance.json',
              'rocketbox_cast.mjs','rocketbox_environment.mjs','rocketbox_background_depth.mjs',
              'woodland_continuity.mjs','continuity_woodland_pins.json','prop_attach.mjs',
              'phone_hold.mjs','phone_text_hold.mjs','door_contact.mjs','rocketbox_pins.json',
              'rocketbox_environment_pins.json','rocketbox_pickup_pins.json','vendor/package.json','vendor/package-lock.json')
SOURCE_PIN_FILE='rocketbox_wave_pickup_chain_candidate_sources.json'
SOURCE_PIN_MANIFEST_SHA='cfba1277a397cf3d9969b59e3078070f722a2c1e5c56ecdb9cd5fcc424ed1f4a'
REGISTRY=MappingProxyType({'name':ROUTE,'version':VERSION,'page':PAGE,'auto_select':False,
    'status':'dormant_exact_fixed_proof_no_live_authorization','native_state_api':'advanceWavePickupChain',
    'native_audit_api':'wavePickupChainAudit','native_raster_api':'drawFrame',
    'frame_bound':FULL_FRAMES,'source_model_sha256':MODEL_SHA,'motion_recipe_sha256':RECIPE_SHA,
    'full_story_verified':False})

def digest(v):
    return sha256(json.dumps(v,sort_keys=True,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode()).hexdigest()

def _sha(v):return sha256(v.encode()).hexdigest()
def _need(ok,message):
    if not ok:raise ValueError(message)

def actor_profile():
    return {'id':ACTOR_ID,'age':27,'female':False,'wardrobe':'modern_neutral'}

def parse_fixed_script(raw):
    _need(isinstance(raw,str) and raw==SCRIPT,'Only the exact code-owned wave/stance/carton script is admitted')
    return tuple(raw.splitlines())

def verify_native_source_files(folder=ROOT):
    folder=Path(folder).resolve()
    def read(name):
        p=folder/name
        _need(p.is_file() and not p.is_symlink() and p.resolve().is_relative_to(folder),'Missing/escaped fixed proof source: '+name)
        return p.read_bytes()
    raw=read(SOURCE_PIN_FILE)
    _need(sha256(raw).hexdigest()==SOURCE_PIN_MANIFEST_SHA,'Changed exact wave-pickup proof source manifest')
    obj=json.loads(raw)
    _need(obj.get('version')==VERSION and set(obj.get('files',{}))==set(SOURCE_FILES),'Incomplete exact project source closure')
    for name,h in obj['files'].items():
        _need(isinstance(h,str) and re.fullmatch(r'[0-9a-f]{64}',h) and sha256(read(name)).hexdigest()==h,'Changed exact proof source: '+name)
    _need(obj['files']['rocketbox_pins.json']==MODEL_PINS_SHA and obj['files']['rocketbox_environment_pins.json']==ENVIRONMENT_PINS_SHA,'Changed reviewed source pin tables')
    rp=json.loads(read('rocketbox_pins.json'))
    _need(rp['models'][ASSET]['sha256']==MODEL_SHA and rp['models'][ASSET]['license']=='MIT' and rp['animations']['male']['sha256']==WAVE_SHA,'Changed actual source actor/wave identity')
    pickup=json.loads(read('rocketbox_pickup_pins.json'))
    actual_pins={r['file']:(r['sha256'],r['bytes']) for r in pickup['members']}
    _need(pickup['source']['license']=='CC0-1.0'
          and actual_pins.get('Action_pick_up_from_a_table.glb')==(DONOR_SHA,86132)
          and actual_pins.get('KinemIQ_Mannequin.glb')==(MANNEQUIN_SHA,804836),
          'Changed CC0 donor provisioning source')
    prov=json.loads(read('rocketbox_wave_pickup_chain_provenance.json'))
    exact={r['file']:r['sha256'] for r in prov['exact_inputs']}
    _need(exact=={'Male_Adult_01.mid.glb':MODEL_SHA,'rocketbox-anims-male.glb':WAVE_SHA,
                  'Action_pick_up_from_a_table.glb':DONOR_SHA,'KinemIQ_Mannequin.glb':MANNEQUIN_SHA},'Changed pinned donor/actor source inputs')
    m=prov['actual_native_metadata']
    _need(m['motionRecipeSha256']==RECIPE_SHA and m['maxFrames']==FULL_FRAMES and m['stageEnds']==list(STAGE_ENDS)
          and m['graspFrame']==GRASP_FRAME and m['actor']==ACTOR_ID and m['world']==WORLD_ID
          and m['objects']['table']['geometrySha256']==TABLE_GEOMETRY_SHA and m['objects']['carton']['geometrySha256']==CARTON_GEOMETRY_SHA,
          'Changed reviewed exact native source recipe or geometry')
    return {'status':'exact_wave_pickup_proof_sources_match_not_runtime_proof','manifest_sha256':SOURCE_PIN_MANIFEST_SHA,'files':dict(obj['files'])}

def native_grasp_spec():
    return {'version':'native-support-to-grip-track-v1','worldId':WORLD_ID,'frames':FULL_FRAMES,
            'actorId':ACTOR_ID,'objectId':CARTON_ID,'geometrySha256':CARTON_GEOMETRY_SHA,
            'supportId':TABLE_ID,'gripId':GRIP_ID,'graspFrame':GRASP_FRAME,
            'rest':{'pos':list(CARTON_REST),'quat':list(CARTON_QUAT)},
            'maxStepM':.055,'maxRotationRad':.115,'minThumb':4,'minFingers':6}

def dynamic_carton_requirements():
    # This is an obligation declaration, not measured dynamic state or a
    # fabricated contact receipt. The proof adapter independently validates
    # actual geometry/rigid local transform, support, hand and collision.
    return {'id':CARTON_ID,'kind':'carton','mobility':'movable','world_id':WORLD_ID,
            'geometry_sha256':CARTON_GEOMETRY_SHA,'introduced_at_frame':0,'lifetime':[0,FULL_FRAMES],
            'introduction_visible_required':True,'rest_anchor_m':list(CARTON_REST),
            'rest_quaternion':list(CARTON_QUAT),'support_id':TABLE_ID,'grip_id':GRIP_ID,
            'supported_until_inclusive_frame':GRASP_FRAME,'acquire_frame':GRASP_FRAME,
            'held_from_inclusive_frame':GRASP_FRAME,'held_until_exclusive_frame':FULL_FRAMES,
            'native_grasp_track_spec':native_grasp_spec(),
            'native_requirements':['actual_same_object_geometry_and_id','actual_initial_table_support',
                                   'actual_no_motion_before_acquire','actual_grasp_event_at_original_tick',
                                   'actual_opposing_finger_contact','actual_rigid_local_grip',
                                   'actual_body_and_fixture_collision_clearance','actual_original_clock_object_state'],
            'native_state_adapter_verified':False}

def typed_recipe_inputs():
    """Code-owned stage and source pins for local caption binding."""
    sources=verify_native_source_files()['files']
    adapter=sources['rocketbox_wave_pickup_chain_scene.mjs']
    world=WorldSource(WORLD_ID,LAYOUT,ROUTE,adapter,ENVIRONMENT_PINS_SHA)
    # The compiler's actor sourceAnimation hash is its actual base wave GLB,
    # never the combined recipe digest. Other stage-specific sources are
    # independently bound in motion_source_contract(), below.
    actor=ActorSource(ACTOR_ID,ASSET,MODEL_SHA,WAVE_SHA,VERSION,adapter)
    table=StaticProp(TABLE_ID,'table',TABLE_GEOMETRY_SHA,TABLE_ANCHOR,0.,STAGES[0][0])
    catalog={};beats=[]
    for (name,clip,duration,tracks,entry,exit,kinds),caption in zip(STAGES,CAPTIONS):
        catalog[clip]=ClipSource(clip,ASSET,MODEL_SHA,WAVE_SHA,VERSION,adapter,
                                 ROUTE,adapter,ENVIRONMENT_PINS_SHA,LAYOUT,FPS,
                                 duration,tracks,entry,exit,kinds)
        beats.append(Beat(name,clip,caption,(TABLE_ID,) if kinds else ()))
    return {'world':world,'fps':FPS,'actor':actor,'catalog':catalog,'beats':tuple(beats),'props':(table,),'target_frames':FULL_FRAMES}

def compile_typed_recipe():
    typed=compile_scene_recipe(**typed_recipe_inputs())
    _need([s['end']-1 for s in typed['stages']]==list(STAGE_ENDS),'Exact adapter source clocks changed')
    return typed

def motion_source_contract():
    # This binds heterogeneous exact source files and authored adapter clocks,
    # without representing the recipe digest as an animation GLB hash.
    adapter=verify_native_source_files()['files']['rocketbox_wave_pickup_chain_scene.mjs']
    return {'motion_recipe_sha256':RECIPE_SHA,'native_adapter_sha256':adapter,
            'base_wave_animation_sha256':WAVE_SHA,'pickup_donor_animation_sha256':DONOR_SHA,
            'retarget_bind_sha256':MANNEQUIN_SHA,'source_model_sha256':MODEL_SHA,
            'stage_sources':[
                {'stage':'wave','kind':'source_glb','source_clip':'wave','source_glb_sha256':WAVE_SHA,
                 'raw_tracks':57,'raw_duration_s':2.8333332538604736,'adapter_frame_range':[0,85],
                 'adapter_source_fps':FPS,'sampling':'frame / 30'},
                {'stage':'bridge','kind':'authored_procedural_grounded_stance','adapter_sha256':adapter,
                 'bone_snapshot_channels':160,'adapter_frame_range':[1,60],'adapter_source_fps':FPS,
                 'sampling':'native authored bridgeState, including separate actual source frame-zero seam'},
                {'stage':'pickup','kind':'pinned_donor_retarget','donor_glb_sha256':DONOR_SHA,
                 'bind_glb_sha256':MANNEQUIN_SHA,'raw_tracks':67,'raw_duration_s':.800000011920929,
                 'adapter_frame_range':[1,36],'adapter_source_fps':FPS,
                 'sampling':'native original donor poseFrame(frame / 2), raw interpolant at (frame / 2) / 30'}
            ],'native_source_adapter_verified':False}

def scene_graph_requirements(typed):
    o=typed['objects'][0]
    return {'version':'fixed-candidate-table-carton-graph-v1',
            'world':{'id':WORLD_ID,'layout_seed':LAYOUT,'coordinates':'meters-y-up-right-handed'},
            'actor':{'id':ACTOR_ID,'source_asset':ASSET,'source_model_sha256':MODEL_SHA,
                     'source_animation_sha256':WAVE_SHA,'motion_recipe_sha256':RECIPE_SHA,
                     'pickup_donor_sha256':DONOR_SHA,'donor_bind_sha256':MANNEQUIN_SHA},
            'motion_source_contract':motion_source_contract(),
            'objects':[{'id':TABLE_ID,'kind':'table','mobility':'static','world_id':WORLD_ID,
                        'geometry_sha256':TABLE_GEOMETRY_SHA,'anchor_m':list(TABLE_ANCHOR),'yaw_rad':0.,
                        'min_grounded_legs':4,'introduced_at_frame':0,'lifetime':o['lifetime'],
                        'introduction_visible_required':True,
                        'native_requirements':['actual_static_geometry','actual_absolute_anchor','actual_four_grounded_legs','actual_fixture_persistence']},
                       dynamic_carton_requirements()],
            'stages':[{'id':s['id'],'start':s['start'],'end':s['end'],'source_clip':s['source_clip'],
                       'source_first_frame':s['source_first_frame'],'source_last_frame':s['source_last_frame'],
                       'original_caption_sha256':s['original_caption_sha256'],'object_ids':[TABLE_ID,CARTON_ID],
                       'native_boundary_required':'native_seam' in s,'native_requirements':s['native_requirements'],
                       'carton_phase':'support_then_grip' if s['id']=='pickup' else 'on_table'}
                      for s in typed['stages']],
            'native_state_adapter_verified':False,'continuous_native_story_authorized':False}

def _expected():
    typed=compile_typed_recipe();graph=scene_graph_requirements(typed);g=digest(graph)
    shots=[]
    for s in typed['stages']:
        shots.append({'text':s['caption'],'scene':'forest','location':'forest','light':'day','wet':False,
             'parked':False,'action':'default','crowd_count':0,'actor_profile':actor_profile(),
             'layout':LAYOUT,'camera':'push','start':s['start'],'frames':s['frames'],
             'rocketbox_version':VERSION,'rocketbox_asset':ASSET,'rocketbox_clip':CLIP,
             'rocketbox_group':0,'rocketbox_frames':FULL_FRAMES,'scene_state_world_id':WORLD_ID,
             'persistent_table_object_id':TABLE_ID,'persistent_carton_object_id':CARTON_ID,
             'table_anchor_m':list(TABLE_ANCHOR),'carton_rest_anchor_m':list(CARTON_REST),
             'carton_rest_quaternion':list(CARTON_QUAT),'wave_pickup_chain_stage':s['id'],
             'scene_graph_requirements_sha256':g,'original_caption_sha256':s['original_caption_sha256']})
    meta={'status':'candidate_plan_held_not_native_verified','plan_id':digest(shots),'frames':FULL_FRAMES,
          'routes':[ROUTE]*len(shots),'proof':False,'needs_cast':False,'needs_vehicle':False,'needs_rocketbox':True,
          'source_script_sha256':_sha(SCRIPT),'typed_recipe':typed,'motion_source_contract':graph['motion_source_contract'],'scene_graph_requirements':graph,
          'candidate_registry':dict(REGISTRY),'full_story_verified':False,'live_route_authorized':False}
    return shots,meta

def build_candidate(raw=SCRIPT):
    parse_fixed_script(raw)
    return _expected()

def eligible_candidate(q):
    if not isinstance(q,dict):return False
    try:return any(q==s and digest(q)==digest(s) for s in _expected()[0])
    except (ValueError,TypeError,OSError):return False

def validate_candidate_plan(shots,meta):
    expected,wanted=build_candidate()
    _need(shots==expected and meta==wanted and digest(shots)==meta.get('plan_id') and digest(meta)==digest(wanted),'Changed original exact wave-pickup candidate script/actor/world/clock/prop')
    _need('\n'.join(q['text'] for q in shots)==SCRIPT,'Original candidate captions were rewritten')
    return True

def candidate_world_key(q):
    _need(eligible_candidate(q),'Unqualified exact continuous wave-pickup stage shot')
    return (VERSION,WORLD_ID,LAYOUT,0,FULL_FRAMES,ASSET,CLIP,ACTOR_ID,TABLE_ID,CARTON_ID,TABLE_ANCHOR,CARTON_REST,CARTON_QUAT)

def resolve_fixed_proof_route(shots,meta,folder=ROOT):
    validate_candidate_plan(shots,meta)
    source=verify_native_source_files(folder)
    return {'route':ROUTE,'page':PAGE,'source_manifest_sha256':source['manifest_sha256'],
            'world_key':candidate_world_key(shots[0]),'fixed_proof_only':True,
            'auto_select':False,'live_route_authorized':False}

def candidate_preflight(raw):
    try:_,meta=build_candidate(raw)
    except (ValueError,OSError) as e:return {'status':'held_not_exact_fixed_candidate','reason':str(e),'full_story_verified':False,'live_route_authorized':False}
    return {'status':'visual_continuity_held','reason':'candidate_requires_actual_native_support_to_grip_and_raster_proof',
            'plan_id':meta['plan_id'],'frames':FULL_FRAMES,'actor':ACTOR_ID,'source_asset':ASSET,
            'scene_graph_requirements':meta['scene_graph_requirements'],'full_story_verified':False,'live_route_authorized':False}
