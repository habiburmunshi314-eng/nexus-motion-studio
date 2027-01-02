/** Deterministic stationary civilian adult gesture cast: Microsoft Rocketbox
 * MIT models and converted clips, verified SHA256 and model mesh evidence.
 * No walking, object pickup, lip-sync or full-body physics inference. */
import * as T from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {calibratedCups,createCup,bindProp,collectContactMesh,cupContactEvidence} from './prop_attach.mjs';
import {TEXT_PHONE,createTextPhone,textPhoneEvidence} from './phone_text_hold.mjs';
import {PHONE,createHeldPhone,heldPhoneEvidence} from './phone_hold.mjs';
import {doorCalibration,validDoorPlan,collectDoorSamples,doorEvidence,doorGeometry} from './door_contact.mjs';
export const fps=30,version='rocketbox-stationary-v1';
export const boneKey=n=>n.replace(/^.*[|:]/,'').trim().toLowerCase().replace(/[\s_-]+/g,' ');
const finite=v=>typeof v==='number'&&Number.isFinite(v);
const sha256=async data=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',data)),x=>x.toString(16).padStart(2,'0')).join('');
export async function exactBytes(root,r){
 if(!r||!/^[a-f0-9]{64}$/.test(r.sha256)||!Number.isInteger(r.bytes)||r.bytes<1||!/^[A-Za-z0-9_.-]+$/.test(r.file))throw Error('Invalid immutable asset record');
 const response=await fetch(root+r.file);if(!response.ok)throw Error('Missing asset '+r.file);
 const data=await response.arrayBuffer();if(data.byteLength!==r.bytes||await sha256(data)!==r.sha256)throw Error('Changed exact asset '+r.file);return data;
}
export function validCupPlan(q){
 if(q?.rocketbox_clip==='phone_text')return q.rocketbox_asset===TEXT_PHONE.asset&&q.rocketbox_prop==='held-device-v1'&&q.rocketbox_frames===TEXT_PHONE.frames&&q.rocketbox_source_start===TEXT_PHONE.sourceStart;
 if(q?.rocketbox_clip==='phone_talk')return q.rocketbox_asset===PHONE.asset&&q.rocketbox_prop==='held-phone-v1'&&q.rocketbox_frames===PHONE.frames&&q.rocketbox_source_start===PHONE.sourceStart;
 if(q?.rocketbox_clip==='knock_door')return validDoorPlan(q);
 if(q?.rocketbox_clip!=='drink')return q?.rocketbox_prop===undefined&&q?.rocketbox_source_start===undefined;
 const c=calibratedCups[q.rocketbox_asset],start=q.rocketbox_source_start;
 return !!c&&q.rocketbox_prop==='held-cup-v1'&&Number.isInteger(q.rocketbox_frames)&&q.rocketbox_frames>=70&&q.rocketbox_frames<=c.frames&&start===c.frames-q.rocketbox_frames;
}
export function validRocketboxPlan(q,pins){
 const a=q?.actor_profile,r=pins?.models?.[q?.rocketbox_asset];
 return validCupPlan(q)&&q?.rocketbox_version===version&&q.scene==='forest'&&q.location==='forest'&&q.light==='day'&&q.wet===false&&q.parked===true&&q.crowd_count===0
 &&!q.stationary_version&&!q.stationary_track&&!q.gait&&!q.gait_track&&!q.textured_lead&&!q.tevy_forest
 &&(q.action===undefined||q.action==='default')&&a&&typeof a.id==='string'&&/^[a-f0-9]{16}$/.test(a.id)&&Number.isInteger(a.age)&&a.age>=18&&a.age<=65&&a.wardrobe==='modern_neutral'
 &&(typeof a.female==='boolean'&&(a.female?'female':'male')===r?.sex)
 &&r&&r.bones===80&&pins.approvedPairs?.[q.rocketbox_asset]?.includes(q.rocketbox_clip)&&Number.isInteger(q.layout)&&q.layout>=0&&q.layout<=0xffffffff
 &&Number.isInteger(q.rocketbox_frames)&&q.rocketbox_frames>=3&&q.rocketbox_frames<=pins.clipsBySex?.[r.sex]?.[q.rocketbox_clip]?.frames
 &&Number.isInteger(q.rocketbox_group)&&q.rocketbox_group>=0&&Number.isInteger(q.frames)&&q.frames>=1&&q.frames<=q.rocketbox_frames
 &&Number.isInteger(q.start)&&q.start>=q.rocketbox_group&&q.start+q.frames<=q.rocketbox_group+q.rocketbox_frames
 &&['push','arc','pull'].includes(q.camera);
}
export const identity=q=>JSON.stringify([q.rocketbox_version,q.layout,q.rocketbox_group,q.rocketbox_frames,q.rocketbox_asset,q.rocketbox_clip,q.rocketbox_prop??null,q.rocketbox_source_start??0,q.actor_profile]);
function collectSoles(model,bones){
 const sole={left:[],right:[]},v=new T.Vector3();
 for(const [side,letter] of [['left','l'],['right','r']]){
  const ankle=bones.get('bip01 '+letter+' foot')?.getWorldPosition(new T.Vector3());
  if(!ankle)throw Error('Missing source ankle '+side);
  model.traverse(mesh=>{
   if(!mesh.isSkinnedMesh)return;const {position:pos,skinWeight:w,skinIndex:ix}=mesh.geometry.attributes;if(!w||!ix)return;
   const bn=mesh.skeleton.bones.map(b=>boneKey(b.name)),relevant=new Set(['foot','calf','toe0'].map(n=>'bip01 '+letter+' '+n)),indices=[];
   for(let i=0;i<pos.count;i++){
    let best=0;for(let j=1;j<4;j++)if(w.getComponent(i,j)>w.getComponent(i,best))best=j;
    if(!relevant.has(bn[ix.getComponent(i,best)]))continue;
    mesh.getVertexPosition(i,v).applyMatrix4(mesh.matrixWorld);
    if(v.y<=ankle.y+.008)indices.push(i);
   }
   if(indices.length)sole[side].push({mesh,indices});
  });
  if(sole[side].reduce((n,m)=>n+m.indices.length,0)<12)throw Error('Insufficient source shoe geometry '+side);
 }
 return sole;
}
function measureSoles(sole,ground){
 const v=new T.Vector3(),ray=new T.Raycaster(new T.Vector3(),new T.Vector3(0,-1,0)),result={};
 for(const [side,groups] of Object.entries(sole)){
  let low=null,count=0;
  for(const {mesh,indices} of groups)for(const i of indices){mesh.getVertexPosition(i,v).applyMatrix4(mesh.matrixWorld);if(!finite(v.y))throw Error('Invalid deformed shoe vertex');if(!low||v.y<low.y)low=v.clone();count++;}
  ray.ray.origin.set(low.x,low.y+2,low.z);
  const hit=ray.intersectObject(ground,false)[0];if(!hit)throw Error('Shoe left actual ground mesh');
  result[side]={minGap:low.y-hit.point.y,minPoint:low.toArray(),groundPoint:hit.point.toArray(),samples:count};
 }
 return result;
}
export async function createRocketboxCast({scene,ground,pins,q,doorMesh=null,assetRoot='./assets/rocketbox/'}){
 if(!validRocketboxPlan(q,pins)||!ground?.isMesh)throw Error('Unsupported stationary civilian route');
 const source=pins.models[q.rocketbox_asset],animPin=pins.animations[source.sex],loader=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
 await MeshoptDecoder.ready;
 const [modelRaw,animRaw]=await Promise.all([exactBytes(assetRoot,source),exactBytes(assetRoot,animPin)]);
 const [gltf,anims]=await Promise.all([loader.parseAsync(modelRaw,assetRoot),loader.parseAsync(animRaw,assetRoot)]);
 if(gltf.animations.length||anims.animations.length!==25)throw Error('Unexpected asset animation count');
 const model=gltf.scene;scene.add(model);model.updateMatrixWorld(true);
 const byKey=new Map(),bones=[];let tris=0,skinned=0;
 model.traverse(o=>{
  const k=boneKey(o.name);
  if(o.isBone){if(byKey.has(k))throw Error('Duplicate source bone');byKey.set(k,o);bones.push(o);}
  if(o.isMesh){o.castShadow=true;o.receiveShadow=true;o.frustumCulled=false;tris+=(o.geometry.index?.count||o.geometry.attributes.position.count)/3;if(o.isSkinnedMesh)skinned++;}
 });
 if(bones.length!==source.bones||tris!==source.triangles||skinned<2)throw Error('Unexpected actual model geometry');
 const baseHeight=new T.Box3().setFromObject(model,true).getSize(new T.Vector3()).y;if(baseHeight<1.5||baseHeight>1.95)throw Error('Unverified standing body size');
 const sourceClip=anims.animations.find(c=>c.name===q.rocketbox_clip);if(!sourceClip||Math.abs(sourceClip.duration-pins.clipsBySex[source.sex][q.rocketbox_clip].duration)>1e-5)throw Error('Unverified gesture clip');
 const sourceBones=new Map();anims.scene.traverse(b=>{if(boneKey(b.name).startsWith('bip01 '))sourceBones.set(boneKey(b.name),b);});
 // Direct same-sex Biped motion is permitted only on equivalent rest rigs.
 // Preserve rig proportions: only pelvis translation is legal, then scale its
 // deltas about the identical or measured reference rest height.
 const pelvis=byKey.get('bip01 pelvis'),srcPelvis=sourceBones.get('bip01 pelvis'),hipScale=pelvis.position.y/srcPelvis?.position.y;
 if(!finite(hipScale)||hipScale<.9||hipScale>1.1)throw Error('Biped reference mismatch');
 let matches=0,rotMatches=0,transMatches=0,maxRestAngle=0;
 const tracks=sourceClip.tracks.map(t=>{
  const dot=t.name.lastIndexOf('.'),k=boneKey(t.name.slice(0,dot)),prop=t.name.slice(dot+1),target=byKey.get(k),rest=sourceBones.get(k);
  if(!target||!rest)throw Error('Missing matched source bone '+t.name);
  const delta=target.quaternion.angleTo(rest.quaternion);if(!finite(delta)||delta>.025)throw Error('Biped rest rotation incompatible '+k+' '+delta);maxRestAngle=Math.max(maxRestAngle,delta);
  const out=t.clone();out.name=target.name+'.'+prop;
  if(prop==='position'){
   if(k!=='bip01 pelvis'||out.values.length!==out.times.length*3)throw Error('Illegal non-root position animation');transMatches++;
   for(let i=0;i<out.values.length;i+=3)for(let j=0;j<3;j++)out.values[i+j]=pelvis.position.getComponent(j)+(out.values[i+j]-srcPelvis.position.getComponent(j))*hipScale;
  }else if(prop==='quaternion'){rotMatches++;}else throw Error('Unsupported animation track '+prop);
  matches++;return out;
 });
 if(transMatches!==1||rotMatches<50||matches!==sourceClip.tracks.length)throw Error('Incomplete gesture rig binding');
 const clip=new T.AnimationClip(sourceClip.name,sourceClip.duration,tracks),mix=new T.AnimationMixer(model),action=mix.clipAction(clip);action.setLoop(T.LoopOnce,1);action.clampWhenFinished=true;action.play();
 const sole=collectSoles(model,byKey);let tick=-1,last=null;
 const cal=q.rocketbox_clip==='drink'?calibratedCups[q.rocketbox_asset]:null;let held=null,heldContact=null,propMeta=null;
 const propSummary={ticks:0,minNearHand:Infinity,maxPenetration:0,minRim:Infinity,maxMatrixError:0};
 if(cal){
  if(cal.sha256!==source.sha256)throw Error('Changed held-cup actor source');
  const prop=createCup({radius:cal.radius,height:cal.height,color:q.actor_profile.female?0x6c3442:0x426b97});
  held=bindProp(model,prop,'right',undefined,cal.delta);heldContact=collectContactMesh(model,'right');
  propMeta={version:'held-cup-v1',radius:cal.radius,height:cal.height,delta:cal.delta,sourceStart:q.rocketbox_source_start,verifiedSourceFrames:cal.frames,hand:'right'};
 }

 const doorCal=q.rocketbox_clip==='knock_door'?doorCalibration[q.rocketbox_asset]:null,doorSamples=doorCal?collectDoorSamples(model):null;
 const doorSummary={ticks:0,minRightGap:Infinity,minBodyGap:Infinity,minLeftGap:Infinity,minKnobClearance:Infinity,contactTicks:0};
 if(doorCal){
  if(doorCal.sha256!==source.sha256)throw Error('Changed door actor');
  propMeta={version:'fixed-door-v1',x:doorCal.x,z:doorCal.z,hand:'right',samples:doorSamples.counts,closed:true,geometry:doorGeometry(doorMesh,doorCal)};
 }
 const heldPhone=q.rocketbox_clip==='phone_talk'?createHeldPhone(model):null;
 const phoneSummary={ticks:0,minNearHand:Infinity,maxHandPen:0,maxFacePen:0,maxFaceGap:0,maxMatrixError:0};
 if(heldPhone){
  if(source.sha256!==PHONE.sha256||animPin.sha256!==PHONE.animationSha256)throw Error('Changed held phone source');
  propMeta={version:'held-phone-v1',sourceStart:PHONE.sourceStart,verifiedSourceFrames:PHONE.frames,position:PHONE.position,quaternion:PHONE.quaternion,outerHalf:PHONE.outerHalf,hand:'right',bounds:{min:heldPhone.bounds.min.toArray(),max:heldPhone.bounds.max.toArray()}};
 }
 const heldTextPhone=q.rocketbox_clip==='phone_text'?createTextPhone(model):null;
 const deviceSummary={ticks:0,minNearHand:Infinity,maxHandPen:0,maxFacePen:0,maxOtherPen:0,maxThumbGap:0,minThumbGap:Infinity,minScreenTowardHead:Infinity,maxMatrixError:0,maxRawQuaternionNormError:0,nearThumbTicks:0};
 if(heldTextPhone){
  if(source.sha256!==TEXT_PHONE.sha256||animPin.sha256!==TEXT_PHONE.animationSha256)throw Error('Changed device-reading source');
  propMeta={version:'held-device-v1',sourceStart:TEXT_PHONE.sourceStart,verifiedSourceFrames:TEXT_PHONE.frames,position:TEXT_PHONE.position,quaternion:TEXT_PHONE.quaternion,outerHalf:TEXT_PHONE.outerHalf,hand:'right',thumbSamples:heldTextPhone.thumbCount,otherSamples:heldTextPhone.otherCount,bounds:{min:heldTextPhone.bounds.min.toArray(),max:heldTextPhone.bounds.max.toArray()}};
 }
 const firstToes={},proofSummary={ticks:0,maxPositiveSoleGap:0,minSoleGap:0,maxAbsCorrection:0,maxToeDrift:0};
 function poseFingerprint(){const v=[];for(const b of bones)for(const x of [...b.position.toArray(),...b.quaternion.toArray()]){if(!finite(x))throw Error('Invalid actual bone pose');v.push(Math.round(x*10000)||0);}v.push(0,Math.round(model.position.y*10000)||0,0,0,0,0,10000);return v;}
 const at=frame=>{
  if(!Number.isInteger(frame)||frame<tick||frame>=q.rocketbox_frames)throw RangeError('Invalid monotonic stationary clock');
  while(tick<frame){
   tick++;model.position.set(0,0,0);
   const sourceFrame=tick+((cal||heldPhone||heldTextPhone)?q.rocketbox_source_start:0),time=Math.min(sourceFrame/fps,clip.duration-1e-5);mix.setTime(time);model.updateMatrixWorld(true);
   const uncorrected=measureSoles(sole,ground);const correction=-Math.min(uncorrected.left.minGap,uncorrected.right.minGap);
   if(Math.abs(correction)>.065)throw Error('Excessive flat sole correction '+JSON.stringify({tick,correction,asset:q.rocketbox_asset,clip:clip.name}));
   model.position.y=correction;model.updateMatrixWorld(true);const grounded=measureSoles(sole,ground);
   let drift=0;
   for(const [side,l] of [['left','l'],['right','r']]){
    const foot=byKey.get('bip01 '+l+' toe0').getWorldPosition(new T.Vector3());if(!firstToes[side])firstToes[side]=foot.clone();
    drift=Math.max(drift,Math.hypot(foot.x-firstToes[side].x,foot.z-firstToes[side].z));
    const g=grounded[side].minGap;if(!finite(g)||g<-.002||g>.045)throw Error('Actual stationary shoe contact failed '+JSON.stringify({tick,side,g,asset:q.rocketbox_asset,clip:clip.name}));
   }
   if(drift>.065)throw Error('Stationary actor moved laterally '+JSON.stringify({tick,drift,asset:q.rocketbox_asset,clip:clip.name}));
   proofSummary.ticks++;proofSummary.maxPositiveSoleGap=Math.max(proofSummary.maxPositiveSoleGap,grounded.left.minGap,grounded.right.minGap);proofSummary.minSoleGap=Math.min(proofSummary.minSoleGap,grounded.left.minGap,grounded.right.minGap);proofSummary.maxAbsCorrection=Math.max(proofSummary.maxAbsCorrection,Math.abs(correction));proofSummary.maxToeDrift=Math.max(proofSummary.maxToeDrift,drift);
   const pose=poseFingerprint(),hip=pelvis.getWorldPosition(new T.Vector3()).toArray(),head=byKey.get('bip01 head').getWorldPosition(new T.Vector3()).toArray(),hands=['l','r'].map(l=>byKey.get('bip01 '+l+' hand').getWorldPosition(new T.Vector3()).toArray());
   let propEvidence;
   if(held){
    const e=cupContactEvidence(held,heldContact,cal);
    if(e.nearHand<35||e.maxPen>.004||e.minHand>.004||e.matrixError>1e-8||!Number.isFinite(e.minRim)||e.minRim>1)throw Error('Held-cup contact failed '+JSON.stringify({tick,e}));
    propSummary.ticks++;propSummary.minNearHand=Math.min(propSummary.minNearHand,e.nearHand);propSummary.maxPenetration=Math.max(propSummary.maxPenetration,e.maxPen);
    propSummary.minRim=Math.min(propSummary.minRim,e.minRim);propSummary.maxMatrixError=Math.max(propSummary.maxMatrixError,e.matrixError);
    propEvidence={sourceFrame,...e,summary:{...propSummary}};
   }
   if(doorCal){
    const e=doorEvidence(doorSamples,doorCal,doorMesh);
    doorSummary.ticks++;doorSummary.minRightGap=Math.min(doorSummary.minRightGap,e.rightGap);doorSummary.minBodyGap=Math.min(doorSummary.minBodyGap,e.bodyGap);doorSummary.minLeftGap=Math.min(doorSummary.minLeftGap,e.leftGap);doorSummary.contactTicks+=Number(e.rightGap<=.015);doorSummary.minKnobClearance=Math.min(doorSummary.minKnobClearance,e.knobClearance);
    if(tick===94&&(doorSummary.minRightGap>.005||doorSummary.contactTicks<5))throw Error('No actual closed door knock contact');
    propEvidence={...e,summary:{...doorSummary}};
   }
   if(heldPhone){
    const e=heldPhoneEvidence(heldPhone);
    phoneSummary.ticks++;phoneSummary.minNearHand=Math.min(phoneSummary.minNearHand,e.near);phoneSummary.maxHandPen=Math.max(phoneSummary.maxHandPen,e.hPen);phoneSummary.maxFacePen=Math.max(phoneSummary.maxFacePen,e.fPen);phoneSummary.maxFaceGap=Math.max(phoneSummary.maxFaceGap,e.faceGap);phoneSummary.maxMatrixError=Math.max(phoneSummary.maxMatrixError,e.matrixError);
    propEvidence={sourceFrame,...e,summary:{...phoneSummary}};
   }
   if(heldTextPhone){
    const e=textPhoneEvidence(heldTextPhone);
    deviceSummary.ticks++;deviceSummary.minNearHand=Math.min(deviceSummary.minNearHand,e.near);deviceSummary.maxHandPen=Math.max(deviceSummary.maxHandPen,e.hPen);deviceSummary.maxFacePen=Math.max(deviceSummary.maxFacePen,e.fPen);deviceSummary.maxOtherPen=Math.max(deviceSummary.maxOtherPen,e.otherPen);
    deviceSummary.maxThumbGap=Math.max(deviceSummary.maxThumbGap,e.thumbScreenGap);deviceSummary.minThumbGap=Math.min(deviceSummary.minThumbGap,e.thumbScreenGap);deviceSummary.minScreenTowardHead=Math.min(deviceSummary.minScreenTowardHead,e.screenTowardHead);deviceSummary.maxMatrixError=Math.max(deviceSummary.maxMatrixError,e.matrixError);deviceSummary.nearThumbTicks+=Number(e.thumbScreenGap<=.004);deviceSummary.maxRawQuaternionNormError=Math.max(deviceSummary.maxRawQuaternionNormError,e.rawQuaternionNormError);
    if(tick===TEXT_PHONE.frames-1&&(deviceSummary.minThumbGap>.004||deviceSummary.nearThumbTicks<5))throw Error('No verified near-screen thumb gesture');
    propEvidence={sourceFrame,...e,summary:{...deviceSummary}};
   }
   last={frame:tick,time,correction,sole:grounded,drift,position:[0,correction,0],hip,head,hands,pose,proofSummary:{...proofSummary},...(propEvidence?{propEvidence}:{})};
  }
  return last;
 };
 return {id:q.actor_profile.id,model,modelSha256:source.sha256,animSha256:animPin.sha256,stats:{triangles:tris,bones:bones.length,skinned,baseHeight,clipDuration:clip.duration,matches,rotMatches,maxRestAngle,soleSamples:Object.fromEntries(Object.entries(sole).map(([k,v])=>[k,v.reduce((s,x)=>s+x.indices.length,0)]))},at,poseFingerprint,held,heldPhone,heldTextPhone,propMeta,doorCal};
}
