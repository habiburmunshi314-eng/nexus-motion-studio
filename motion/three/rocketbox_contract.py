"""Closed native plan/metadata/frame contract for generic civilian adult
stationary gestures in a dry daylight woodland clearing. No identity match,
historical/real person likeness, walking, lip-sync or arbitrary props."""
from __future__ import annotations
import hashlib,json,math,re
from pathlib import Path
try:
    from .prop_contract import eligible_prop,apply_prop,verify_prop_meta,verify_prop_row
except ImportError:
    from prop_contract import eligible_prop,apply_prop,verify_prop_meta,verify_prop_row
PINS=json.loads(Path(__file__).with_name('rocketbox_pins.json').read_text())
VERSION='rocketbox-stationary-v1'
try:
    from .rocketbox_backdrop_contract import valid_tag as valid_backdrop,verify_meta as verify_backdrop_meta
except ImportError:
    from rocketbox_backdrop_contract import valid_tag as valid_backdrop,verify_meta as verify_backdrop_meta
try:
    from .rocketbox_walk_contract import WALK_VERSION,eligible_walk,walking_world_key
except ImportError:
    from rocketbox_walk_contract import WALK_VERSION,eligible_walk,walking_world_key
try:
    from .rocketbox_seat_contract import SEAT_VERSION,eligible_seat,seat_world_key
except ImportError:
    from rocketbox_seat_contract import SEAT_VERSION,eligible_seat,seat_world_key
try:
    from .rocketbox_sit_contract import SIT_VERSION,eligible_sit,sit_world_key
except ImportError:
    from rocketbox_sit_contract import SIT_VERSION,eligible_sit,sit_world_key
try:
    from .rocketbox_pickup_contract import PICKUP_VERSION,eligible_pickup,pickup_world_key
except ImportError:
    from rocketbox_pickup_contract import PICKUP_VERSION,eligible_pickup,pickup_world_key
def integer(x):return type(x) is int
def number(x):return type(x) in (int,float) and math.isfinite(x)
def bounded(x,lo,hi):return number(x) and lo<=x<=hi
def actor_choices(*,story_key,actor_id,clip,sex=None,used_assets=()):
    """Stable per-story permutation, select once and freeze in plan.
    Pass prior role asset IDs for unique allocation across a batch. Exhaustion
    fails instead of silently changing identity. Separate video runs without
    a shared exclusion ledger may choose the same asset."""
    if not isinstance(story_key,str) or not story_key or not isinstance(actor_id,str) or not re.fullmatch(r'[a-f0-9]{16}',actor_id) or clip not in ('talk','wave','drink','knock_door','walk','phone_talk','seat_idle','sit_idle','phone_text','pickup_carton') or sex not in (None,'male','female'):
        raise ValueError('Unsupported generic adult selection')
    used=set(used_assets)
    candidates=[k for k,v in PINS['models'].items() if (sex is None or v['sex']==sex) and clip in PINS['approvedPairs'][k] and k not in used]
    if not candidates:raise ValueError('Verified Rocketbox roster exhausted for this role')
    return sorted(candidates,key=lambda k:hashlib.sha256(f'{story_key}\0{actor_id}\0{k}'.encode()).digest())
def choose_actor(**kwargs):return actor_choices(**kwargs)[0]
def eligible(q):
    a=q.get('actor_profile');r=PINS['models'].get(q.get('rocketbox_asset'));clip=q.get('rocketbox_clip');n=q.get('rocketbox_frames');start=q.get('start');group=q.get('rocketbox_group');count=q.get('frames')
    return bool(valid_backdrop(q) and eligible_prop(q) and q.get('rocketbox_version')==VERSION and q.get('scene')=='forest' and q.get('location')=='forest' and q.get('light')=='day' and q.get('wet') is False and q.get('parked') is True and integer(q.get('crowd_count')) and q['crowd_count']==0
        and not any(q.get(k) for k in ('stationary_version','stationary_track','gait','gait_track','textured_lead','tevy_forest'))
        and q.get('action') in (None,'default') and isinstance(a,dict) and isinstance(a.get('id'),str) and re.fullmatch(r'[a-f0-9]{16}',a['id'])
        and integer(a.get('age')) and 18<=a['age']<=65 and a.get('wardrobe')=='modern_neutral'
        and r and type(a.get('female')) is bool and ('female' if a['female'] else 'male')==r['sex']
        and clip in ('talk','wave','drink','knock_door','phone_talk','phone_text') and clip in PINS['approvedPairs'].get(q.get('rocketbox_asset'),[])
        and integer(q.get('layout')) and 0<=q['layout']<=0xffffffff
        and integer(n) and 3<=n<=PINS['clipsBySex'][r['sex']][clip]['frames']
        and integer(group) and group>=0 and integer(start) and start>=group
        and integer(count) and 1<=count<=n and start+count<=group+n
        and q.get('camera') in ('push','arc','pull'))
def plan_gesture(q,*,story_key,clip,used_assets=(),asset=None):
    """Use ONLY after semantic selector explicitly identified generic civilian
    actor's stationary wave/conversational gesture in a forest clearing.
    A requested named person, exact outfit, child, movement, wet weather,
    multi-person interaction, object pickup, or unknown semantic is unsupported.
    Existing actor_profile is kept immutable, new source asset is persisted."""
    a=q.get('actor_profile')
    if not isinstance(a,dict) or type(a.get('female')) is not bool:raise ValueError('Generic adult sex profile required')
    if asset is None:asset=choose_actor(story_key=story_key,actor_id=a['id'],clip=clip,sex='female' if a['female'] else 'male',used_assets=used_assets)
    out={**q,'rocketbox_version':PICKUP_VERSION if clip=='pickup_carton' else SIT_VERSION if clip=='sit_idle' else SEAT_VERSION if clip=='seat_idle' else WALK_VERSION if clip=='walk' else VERSION,'rocketbox_asset':asset,'rocketbox_clip':clip,'rocketbox_group':q.get('rocketbox_group',q.get('start')),'rocketbox_frames':q.get('rocketbox_frames',q.get('frames'))}
    if clip=='pickup_carton':
        if not eligible_pickup(out):raise ValueError('Unsupported exact M01 slim carton pickup')
        return out
    if clip=='sit_idle':
        if not eligible_sit(out):raise ValueError('Unsupported authored male sit transition')
        return out
    if clip=='seat_idle':
        if not eligible_seat(out):raise ValueError('Unsupported exact already seated adult')
        return out
    if clip=='walk':
        if not eligible_walk(out):raise ValueError('Unsupported exact dry woodland walk')
        return out
    out=apply_prop(out)
    if not eligible(out):raise ValueError('Unsupported stationary adult gesture plan')
    return out
def world_key(q):
    if q.get('rocketbox_version')==PICKUP_VERSION:return pickup_world_key(q)
    if q.get('rocketbox_version')==SIT_VERSION:return sit_world_key(q)
    if q.get('rocketbox_version')==SEAT_VERSION:return seat_world_key(q)
    if q.get('rocketbox_version')==WALK_VERSION:return walking_world_key(q)
    if not eligible(q):raise ValueError('Invalid Rocketbox route')
    return (VERSION,q['layout'],q['rocketbox_group'],q['rocketbox_frames'],q['rocketbox_asset'],q['rocketbox_clip'],q.get('rocketbox_prop'),q.get('rocketbox_source_start',0),json.dumps(q['actor_profile'],sort_keys=True,separators=(',',':')),*([q['rocketbox_background_depth']] if q.get('rocketbox_background_depth') else []))
def pose_digest(pose):
    if not isinstance(pose,list) or len(pose)!=567 or not all(integer(v) and abs(v)<=100000000 for v in pose):raise ValueError('Invalid actual Biped pose')
    return hashlib.sha256(json.dumps(pose,separators=(',',':')).encode()).hexdigest()
def validate_meta(q,m):
    if not eligible(q) or not isinstance(m,dict):raise ValueError('Invalid Rocketbox route/setup')
    r=PINS['models'][q['rocketbox_asset']];a=PINS['animations'][r['sex']]
    duration=PINS['clipsBySex'][r['sex']][q['rocketbox_clip']]['duration']
    expected={'wave':57,'talk':59,'drink':58,'knock_door':56,'phone_talk':59,'phone_text':57}[q['rocketbox_clip']]
    if m.get('actor')!=q['actor_profile']['id'] or not isinstance(m.get('world'),str) or m.get('asset')!=q['rocketbox_asset'] or m.get('clip')!=q['rocketbox_clip'] or m.get('modelSha256')!=r['sha256'] or m.get('animSha256')!=a['sha256']:
        raise ValueError('Rocketbox actor/model/clip identity changed')
    if m.get('triangles')!=r['triangles'] or m.get('bones')!=80 or not integer(m.get('skinned')) or m['skinned']<2 or m.get('matches')!=expected or m.get('rotMatches')!=expected-1 or not bounded(m.get('maxRestAngle'),0,.025) or not bounded(m.get('baseHeight'),1.5,1.95) or not number(m.get('clipDuration')) or abs(m['clipDuration']-duration)>1e-5:
        raise ValueError('Actual source cast rig mismatch')
    soles=m.get('soleSamples',{})
    if set(soles)!=set(('left','right')) or not all(integer(v) and 12<=v<=3000 for v in soles.values()):raise ValueError('Missing actual source shoe support mesh')
    if m.get('environment')!='woodland-clearing-v1' or m.get('license')!='CC0' or m.get('trees')!=48 or m.get('treeTriangles')!=317298 or m.get('grassClusters')!=8500 or m.get('terrainMeshes')!=3:raise ValueError('Missing approved environmental evidence')
    verify_backdrop_meta(q,m)
    verify_prop_meta(q,m)
    return m
def vector(v,n):return isinstance(v,list) and len(v)==n and all(number(x) for x in v)
def validate_row(q,i,offset,res,m):
    validate_meta(q,m)
    row=res.get('rocketbox',{});cam=res.get('cameraProof',{});n=offset+i
    if offset!=q['start']-q['rocketbox_group'] or not integer(i) or not 0<=i<q['frames'] or row.get('frame')!=n or res.get('actor')!=m['actor'] or res.get('modelSha256')!=m['modelSha256'] or res.get('animSha256')!=m['animSha256']:
        raise ValueError('Stationary gesture frame/identity mismatch')
    if not number(row.get('time')) or abs(row['time']-min((n+q.get('rocketbox_source_start',0))/30,m['clipDuration']-1e-5))>1e-7 or not bounded(row.get('correction'),-.065,.065) or not bounded(row.get('drift'),0,.065):
        raise ValueError('Stationary gesture time or support bound failed')
    if not vector(row.get('position'),3) or row['position']!=[0,row['correction'],0] or res.get('pos')!={'x':0,'y':row['correction'],'z':0} or not vector(row.get('hip'),3) or not vector(row.get('head'),3) or not isinstance(row.get('hands'),list) or len(row['hands'])!=2 or not all(vector(v,3) for v in row['hands']):raise ValueError('Actual stationary actor transform malformed')
    if row.get('pose')!=res.get('pose'):raise ValueError('Actual gesture pose differs')
    digest=pose_digest(row['pose']);soles=row.get('sole',{})
    if set(soles)!=set(('left','right')):raise ValueError('Missing rendered sole geometry')
    gaps=[]
    for side,v in soles.items():
        point,ground=v.get('minPoint'),v.get('groundPoint');gap=v.get('minGap')
        if not bounded(gap,-.002,.045) or not vector(point,3) or not vector(ground,3) or abs(point[0]-ground[0])>1e-7 or abs(point[2]-ground[2])>1e-7 or abs(ground[1])>1e-7 or abs(point[1]-ground[1]-gap)>1e-7 or v.get('samples')!=m['soleSamples'][side]:
            raise ValueError('Actual shoe geometry/support ray mismatch')
        gaps.append(gap)
    if abs(min(gaps))>.002:raise ValueError('Neither actual shoe contacts trail')
    p=row.get('proofSummary',{})
    if p.get('ticks')!=n+1 or not bounded(p.get('maxPositiveSoleGap'),max(gaps),.045) or not bounded(p.get('minSoleGap'),-.002,min(gaps)) or not bounded(p.get('maxAbsCorrection'),abs(row['correction']),.065) or not bounded(p.get('maxToeDrift'),row['drift'],.065):
        raise ValueError('Skipped intermediate pose/contact tick or invalid bounds')
    device=q['rocketbox_clip']=='phone_text';close=q['rocketbox_clip']=='phone_talk' or device
    if not vector(cam.get('position'),3) or cam.get('target')!=([0,1.28,0] if device else [0,1.25,0] if close else [0,1.075,0]) or not bounded(cam.get('maxBoneX'),0,.90) or not bounded(cam.get('maxBoneY'),0,.91) or cam.get('visibleBones')!=(72 if close else 80) or not integer(res.get('triangles')) or res['triangles']<100000:
        raise ValueError('Rendered gesture camera or environment mismatch')
    if res.get('backgroundDepth')!=q.get('rocketbox_background_depth'):raise ValueError('Rendered Rocketbox backdrop differs from plan')
    prop=verify_prop_row(q,n,row,cam)
    return {'frame':n,'pose':digest,'position':row['position'],'time':row['time'],'minGap':min(gaps),'maxGap':max(gaps),'drift':row['drift'],'correction':row['correction'],'summary':p,'poseValues':row['pose'],'sole':soles,'camera':cam,'hip':row['hip'],'head':row['head'],'hands':row['hands'],'triangles':res['triangles'],**({'backgroundDepth':res['backgroundDepth']} if q.get('rocketbox_background_depth') else {}),**({'propEvidence':prop} if prop else {})}
def continuity(previous_digest,rows,offset):
    """Call per report/shard in sorted continuous group order.
    A separately replayed previous_pose is required on any nonzero offset."""
    if not isinstance(rows,list) or not rows or rows[0]['frame']!=offset or any(r['frame']!=offset+i for i,r in enumerate(rows)):raise ValueError('Gesture frame rows are not contiguous')
    if offset==0:
        if previous_digest is not None:raise ValueError('Unexpected preceding gesture pose')
    elif not isinstance(previous_digest,str) or not re.fullmatch('[a-f0-9]{64}',previous_digest):raise ValueError('Missing previous gesture pose digest')
    return rows[-1]['pose']

# Narrow lexical opt-in for generic staged gestures. The caller must parse
# full clauses, not split at commas before matching these exact conditions.
_PATTERNS={
 'pickup_carton':[
  r'in a dry (?:forest|woodland)(?: clearing)? in daylight,? (?:an adult |a )?man picks up a slim carton from a (?:wooden )?table',
  r'(?:subah|din mein) (?:sookhe|sukhe) (?:jungle|jangal) mein ek aadmi (?:mez|table) se patla dibba uthata hai',
 ],
 'phone_text':[
  r'in a dry (?:forest|woodland)(?: clearing)? in daylight,? (?:an adult |a )?woman (?:looks down at a phone already held in her hand|looks at a phone already held in her hand)',
  r'(?:subah|din mein) (?:sookhe|sukhe) (?:jungle|jangal) mein ek (?:mahila|aurat) haath mein rakhe phone ko dekhti hai',
 ],
 
 'sit_idle':[
  r'in a dry (?:forest|woodland)(?: clearing)? in daylight,? (?:an adult |a )?man sits down on a chair',
  r'(?:subah|din mein) (?:sookhe|sukhe) (?:jungle|jangal) mein ek aadmi kursi par baithta hai',
 ],
 'seat_idle':[
  r'in a dry (?:forest|woodland)(?: clearing)? in daylight,? (?:an adult |a )?(?:man|woman) (?:is already seated on a chair|is seated on a chair|rests seated on a chair)',
  r'(?:subah|din mein) (?:sookhe|sukhe) (?:jungle|jangal) mein ek (?:aadmi kursi par baitha hai|mahila kursi par baithi hai|aurat kursi par baithi hai)',
 ],
 'phone_talk':[
  r'in a dry (?:forest|woodland)(?: clearing)? in daylight,? (?:an adult |a )?woman (?:holds a phone to her ear|stands with a phone held to her ear)',
  r'(?:subah|din mein) (?:sookhe|sukhe) (?:jungle|jangal) mein ek (?:mahila|aurat) (?:phone kaan par rakhe hai|phone kaan se lagakar khadi hai|phone kaan par pakde hai)',
 ],
 
 'walk':[
  r'in a dry (?:forest|woodland)(?: clearing)? in daylight,? (?:an adult )?(?:man|woman) walks(?: along (?:the|a) (?:trail|path))?',
  r'(?:subah|din mein) (?:sookhe|sukhe) (?:jungle|jangal) mein ek (?:aadmi (?:raaste par )?chalta hai|mahila (?:raaste par )?chalti hai|aurat (?:raaste par )?chalti hai)',
 ],
 'knock_door':[
  r'in a dry (?:forest|woodland)(?: clearing)? in daylight,? (?:an adult |a )?woman knocks on (?:a closed (?:wooden )?(?:cabin|cottage) door|the closed (?:wooden )?(?:cabin|cottage) door)',
  r'(?:subah|din mein) (?:sookhe|sukhe) (?:jungle|jangal) mein ek (?:aurat|mahila) (?:lakdi ke )?(?:band darwaze par dastak deti hai|band darwaze ko khatkhatati hai)',
 ],
 
 'drink':[
  r'in a dry (?:forest|woodland)(?: clearing)? in daylight,? (?:an adult )?(?:man|woman) (?:sips from a cup|drinks from a cup|raises a cup and sips)',
  r'(?:subah|din mein) (?:sookhe|sukhe) (?:jungle|jangal) mein ek (?:aadmi cup se peeta hai|mahila cup se peeti hai|aurat cup se peeti hai)',
 ],

 'wave':[
  r'in a dry (?:forest|woodland)(?: clearing)? in daylight,? (?:an adult )?(?:man|woman) (?:waves(?: a hand)?|waves hello)',
  r'(?:subah|din mein) (?:sookhe|sukhe) (?:jungle|jangal) mein ek (?:aadmi haath hilata hai|mahila haath hilati hai|aurat haath hilati hai)',
 ],
 'talk':[
  r'in a dry (?:forest|woodland)(?: clearing)? in daylight,? (?:an adult )?(?:man|woman) (?:makes conversational hand gestures|gestures while speaking|makes hand gestures)',
  r'(?:subah|din mein) (?:sookhe|sukhe) (?:jungle|jangal) mein ek (?:aadmi baat karte hue haath se ishara karta hai|mahila baat karte hue haath se ishara karti hai|aurat baat karte hue haath se ishara karti hai)',
 ],
}
def generic_gesture(text):
    """Return a narrow route clip, or None. 'waves' in ocean text, named
    person, child, historical, weather, object, arbitrary terrain and multiple people
    do NOT match. Do not use a loose keyword alone to route real stories."""
    if not isinstance(text,str):return None
    t=' '.join(text.strip().rstrip('.!?').casefold().split())
    return next((k for k,patterns in _PATTERNS.items() if any(re.fullmatch(p,t,re.I) for p in patterns)),None)
def fixed_door_claim(text):
    """Reject unsupported explicit woodland door action instead of claiming
    the existing generic actor route performed it. Unrelated narration is
    outside this narrow claim."""
    if not isinstance(text,str):return False
    t=' '.join(text.casefold().split())
    context=re.search(r'\b(?:forest|woodland|jungle|jangal)\b',t)
    english=re.search(r'\b(?:knock(?:s|ing)?|open(?:s|ing)?)\b.{0,45}\bdoor\b',t)
    roman=re.search(r'\bdarwaz[ae]\b.{0,30}\b(?:dastak|khatkhat\w*|khol\w*)\b',t)
    return bool(context and (english or roman))
def held_device_claim(text):
    if not isinstance(text,str):return False
    t=' '.join(text.casefold().split())
    return bool(re.search(r'\b(?:forest|woodland|jungle|jangal)\b',t) and re.search(r'\b(?:phone|mobile|telephone)\b',t) and re.search(r'\b(?:looks? (?:down )?at|reads?|texts?|types?|typing|taps?|screen|dekht[aei]|message)\b',t))
def held_phone_claim(text):
    if not isinstance(text,str):return False
    t=' '.join(text.casefold().split())
    return bool(re.search(r'\b(?:forest|woodland|jungle|jangal)\b',t) and re.search(r'\b(?:phone|mobile|telephone)\b',t) and re.search(r'\b(?:ear|kaan|phone call|picks? up|calls?)\b',t))
def sit_transition_claim(text):
    if not isinstance(text,str):return False
    t=' '.join(text.casefold().split())
    if not re.search(r'\b(?:forest|woodland|jungle|jangal)\b',t):return False
    return bool(re.search(r'\b(?:sits? down|stands? up)\b.{0,40}\bchair\b',t) or re.search(r'\bkursi\b.{0,25}\b(?:baitht[ai]|utht[ai]|uth kar)\b',t))
def pickup_carton_claim(text):
    if not isinstance(text,str):return False
    t=' '.join(text.casefold().split())
    return bool(re.search(r'\b(?:forest|woodland|jungle|jangal)\b',t) and re.search(r'\b(?:carton|box|dibba|dabba)\b',t) and re.search(r'\b(?:carton|table|mez)\b',t) and re.search(r'\b(?:pick(?:s|ing)? up|put(?:s|ting)? down|lift(?:s|ing)?|uthat[ai]|rakht[ai])\b',t))
def assign_story_assets(plan,story_key,used_assets=()):
    """Pass plan after semantic classification with rocketbox_clip candidate
    field on each generic stationary gesture clause. All visible shots of a
    story actor must match this route or none may use it. Return complete plan
    with one deterministic immutable source asset per protagonist."""
    by_id={}
    for q in plan:
        a=q.get('actor_profile')
        if a:by_id.setdefault(a['id'],[]).append(q)
    chosen={};seen=set(used_assets)
    for name,shots in sorted(by_id.items()):
        flags=[q.get('rocketbox_clip') in ('wave','talk','drink','knock_door','walk','phone_talk','seat_idle','sit_idle','phone_text','pickup_carton') for q in shots]
        if not any(flags):continue
        if not all(flags):raise ValueError('Mixed unsupported actor route: preserve same Ara actor throughout instead of recasting')
        profile=shots[0]['actor_profile']
        if any(q.get('rocketbox_requested_sex',('female' if profile['female'] else 'male'))!=('female' if profile['female'] else 'male') for q in shots):raise ValueError('Mixed explicit sexes cannot share one story actor ID')
        if any(q['actor_profile']!=profile for q in shots):raise ValueError('Conflicting story identity')
        # Allocate the intersection of all source clip compatibilities once;
        # a prop cannot force a later recast. Both reference cup actors support
        # the verified ordinary talk/wave routes as well.
        clips={q['rocketbox_clip'] for q in shots}
        candidates=actor_choices(story_key=story_key,actor_id=name,clip='drink' if 'drink' in clips else shots[0]['rocketbox_clip'],sex='female' if profile['female'] else 'male',used_assets=seen)
        choices=[a for a in candidates if clips.issubset(PINS['approvedPairs'][a]) and (not any(q.get('bridge_version') for q in shots) or a in ('Female_Adult_01','Male_Adult_01'))]
        if not choices:raise ValueError('No single verified source actor supports every shot')
        sel=choices[0]
        chosen[name]=sel;seen.add(sel)
    out=[]
    for q in plan:
        a=q.get('actor_profile')
        if a and a['id'] in chosen:
            q=plan_gesture(q,story_key=story_key,clip=q['rocketbox_clip'],asset=chosen[a['id']])
        out.append(q)
    validate_story_identity(out)
    return out
def validate_story_identity(plan):
    records={}
    for q in plan:
        a=q.get('actor_profile')
        if not a:continue
        if q.get('rocketbox_version') in (VERSION,WALK_VERSION,SEAT_VERSION,SIT_VERSION,PICKUP_VERSION):
            valid=eligible_pickup(q) if q.get('rocketbox_version')==PICKUP_VERSION else eligible_sit(q) if q.get('rocketbox_version')==SIT_VERSION else eligible_seat(q) if q.get('rocketbox_version')==SEAT_VERSION else eligible_walk(q) if q.get('rocketbox_version')==WALK_VERSION else eligible(q)
            if not valid:raise ValueError('Unsupported selected Rocketbox route')
            k=('rocketbox-model-v1',q['rocketbox_asset'],PINS['models'][q['rocketbox_asset']]['sha256'])
        else:k=('existing',)
        if a['id'] in records and records[a['id']]!=k:raise ValueError('Recast actor within immutable story')
        records[a['id']]=k
    return records
def allocate_distinct_batch(requests,used_assets=()):
    """Optional explicit five-script batch allocator. With no sex constraint,
    all five currently approved source assets can be unique; constrained
    roles may exhaust the three male/two female pool. Pass stored used assets
    across future runs if distinctness across separate scripts is required."""
    seen=set(used_assets);result={}
    for req in sorted(requests,key=lambda x:(x.get('sex') is None,x['story_key'],x['actor_id'])):
        k=(req['story_key'],req['actor_id'])
        if k in result:raise ValueError('Duplicate requested script role')
        model=choose_actor(**req,used_assets=seen);seen.add(model);result[k]=model
    return result

def validate_compact_row(q,i,offset,row,m):
    if not isinstance(row,dict):raise ValueError('Missing persisted gesture evidence')
    r={'frame':row.get('frame'),'time':row.get('time'),'correction':row.get('correction'),'drift':row.get('drift'),'position':row.get('position'),'hip':row.get('hip'),'head':row.get('head'),'hands':row.get('hands'),'pose':row.get('poseValues'),'sole':row.get('sole'),'proofSummary':row.get('summary')}
    if 'propEvidence' in row:r['propEvidence']=row['propEvidence']
    res={'actor':m.get('actor'),'modelSha256':m.get('modelSha256'),'animSha256':m.get('animSha256'),'rocketbox':r,'pose':r['pose'],'cameraProof':row.get('camera'),'pos':{'x':0,'y':r['correction'],'z':0},'triangles':row.get('triangles'),**({'backgroundDepth':row.get('backgroundDepth')} if q.get('rocketbox_background_depth') else {})}
    result=validate_row(q,i,offset,res,m)
    if result!=row:raise ValueError('Persisted gesture evidence changed')
    return result
