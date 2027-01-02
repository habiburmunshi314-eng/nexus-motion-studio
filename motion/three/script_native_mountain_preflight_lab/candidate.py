"""Explicit mountain-only candidate; does not change existing temperate binding."""
from pathlib import Path
from copy import deepcopy
from hashlib import sha256
import json
from three.script_to_scene_intent import script_to_intent
from three.script_cast_binding import propose_identity_batch,validate_identity_proposal
from three.procedural_scene_intent import compile_intent
SCRIPT='In a wide modern mountain valley called alpine, Luca walks forward for 2 seconds. Luca walks forward for 2 seconds.'
REQ={'appearance_policy':'source_native_identity_only','sex':'male','wardrobe':'modern_neutral','source_asset':'Male_Adult_12'}
PRIOR=[{'source_asset':'Male_Adult_01','model_sha256':'3573078d5b3dbb76eb9f3ea17f702324b0df018bacf182680bde04884ea1c183'},{'source_asset':'Female_Adult_01','model_sha256':'7babb8654de360c819570a4e0ebf81484e23e81b00811f5ecd22917986fa83e7'}]
def digest(x):return sha256(json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
def need(x,m):
 if not x:raise ValueError(m)
def build(script=SCRIPT,req=REQ,prior=PRIOR,*,root,opt_in=False):
 need(opt_in is True,'Explicit candidate opt-in')
 need(script==SCRIPT,'This candidate supports only the exact synthetic mountain caption pair; no arbitrary language claim')
 result=script_to_intent(script);intent=result['intent'];original=result['compiled']
 need(len(intent['worlds'])==1 and len(intent['actors'])==1,'One persistent world and source actor')
 w=intent['worlds'][0];a=intent['actors'][0];sid=intent['story_id'];aid=a['id']
 need(w['biome']=='mountains' and w['era']=='modern' and w['sky']=='day' and w['water']=='none' and not w['objects'],'Only dry modern mountain geometry')
 items=[{'script':script,'result':result}];requests={sid:{aid:req}}
 reservation=propose_identity_batch(items,requests,root=root,prior_reserved=prior);validate_identity_proposal(items,requests,reservation,root=root,prior_reserved=prior)
 source=reservation['stories'][sid]['bindings'][aid]['source_identity']
 need(source['source_asset']=='Male_Adult_12' and source['source_sex']=='male' and source['animation_rig']=='Male_Adult_01' and 'walk' in source['verified_source_clips'],'Exact compatible male walk source only')
 pins=json.loads((Path(root)/'rocketbox_pins.json').read_text());speed=pins['walkBySex']['male']['speed']
 proposed=deepcopy(intent);last=None;actions=[]
 for shot in proposed['shots']:
  need(len(shot['cast'])==1 and shot['world_id']==w['id'],'World/cast continuity')
  for track in shot['cast']:
   need(track['actor_id']==aid and len(track['actions'])==1,'Actor/timing scope')
   for a in track['actions']:
    need(a['kind']=='walk' and a['start']['yaw_rad']==a['end']['yaw_rad']==0,'Forward walk only')
    actions.append({'kind':'walk','source_nominal_walk_speed_mps':speed})
    if last is None:last=deepcopy(a['start']['xz_m'])
    a['start']={'xz_m':last,'yaw_rad':0}
    last=[last[0],round(last[1]+speed*a['ticks']/30,8)]
    a['end']={'xz_m':last,'yaw_rad':0}
 compiled=compile_intent(proposed)
 need(compiled['actors']==original['actors'] and compiled['worlds']==original['worlds'] and compiled['total_ticks']==original['total_ticks'],'Original identity/world/clock changed')
 b={'compiled':original,'actor_id':aid,'world_id':w['id'],'source_identity':source,'source_reservation_sha256':reservation['reservation_sha256'],'actions':actions}
 p={'version':'script-walk-source-speed-proposal-v1','status':'source_speed_proposed_native_hold','render_authorized':False,'source_binding':b,'source_nominal_speed_mps':speed,'original_intent':intent,'original_compiled':original,'proposed_intent':proposed,'proposed_compiled':compiled,'source_authority':'new mountain geometry candidate; no prior native approval','source_reservation':reservation}
 return {**p,'proposal_sha256':digest(p)}
if __name__=='__main__':
 import sys
 print(json.dumps(build(root=Path(sys.argv[1]),opt_in=True)))
