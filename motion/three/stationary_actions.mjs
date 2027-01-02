/** Bounded civilian stationary crouch/stand/jump on an audited flat pad.
 * Exact same CC0 human model; pinned MIT source physics; visible shoe IK.
 * No claims for climbing, sitting, obstacles, running jumps, children or crowds. */
import {createGroundedActor} from './locomotion.mjs';
import {collectSoles,measureSoles,unprefix} from './grounded_cast.mjs';
import {calibrateAraToePivots} from './human_rig_calibration.mjs';

export function validateStationaryActions(track,frames){
 if(!Number.isInteger(frames)||frames<60||frames>240||!Array.isArray(track)||!track.length||track.length>8)throw Error('Unsupported stationary track');
 let prev=-1,crouched=false,stood=-20,jumps=0;
 const out=[];
 for(const row of track){
  const {frame,action}=row;if(!Number.isInteger(frame)||frame<=prev||frame<10||frame>=frames-1)throw Error('Unbounded action event');prev=frame;
  if(action==='crouch'){if(crouched||frame>frames-20||!Number.isFinite(row.amount)||row.amount<.25||row.amount>.82)throw Error('Invalid crouch');crouched=true;out.push(Object.freeze({frame,action,amount:row.amount}));}
  else if(action==='stand'){if(!crouched||frame>frames-20)throw Error('Stand without crouch');crouched=false;stood=frame;out.push(Object.freeze({frame,action}));}
  else if(action==='jump'){if(++jumps>1||crouched||frame-stood<24||frame>frames-45||!Number.isFinite(row.height)||row.height<.15||row.height>.28)throw Error('Unsupported stationary jump');out.push(Object.freeze({frame,action,height:row.height}));}
  else throw Error('Unknown stationary action');
 }
 if(crouched)throw Error('Track must return to standing');
 return Object.freeze(out);
}

export async function createStationaryActionCast({scene,world,record,T,dependency,GLTFLoader,track,frames,startZ=9,correctionMode='fixed-v1',matrixMode='legacy-v1',assetRoot='./vendor/ara-human/profile_tests/'}){
 const events=validateStationaryActions(track,frames),profile=record?.profile;if(!profile||profile.id!==record.id||typeof record.sha256!=='string'||!/^[a-f0-9]{64}$/.test(record.sha256)||profile.age<18||profile.wardrobe!=='modern_neutral'||!world.walkMeshes?.length)throw Error('Unverified stationary cast');
 if(!['legacy-v1','full-skinned-v2'].includes(matrixMode))throw Error('Unsupported stationary matrix mode');
 if(!['fixed-v1','height-relative-v2'].includes(correctionMode)||!Number.isFinite(profile.height_m)||profile.height_m<1.45||profile.height_m>1.95)throw Error('Unsupported stationary body/correction mode');
 // A fixed metre limit unfairly excludes taller bodies: keep the same
 // correction as a proportion of body height, with a strict 8.5cm cap.
 const correctionLimit=correctionMode==='height-relative-v2'?Math.min(.085,.075*profile.height_m/1.70):.075;
 const x=world.trail(startZ),floor=world.heightAt(x,startZ);
 // Flat pad condition checks actual rendered terrain independently at five locations.
 const probe=new T.Raycaster(new T.Vector3(),new T.Vector3(0,-1,0));
 scene.updateMatrixWorld(true);
 for(const [dx,dz] of [[0,0],[.65,0],[-.65,0],[0,.65],[0,-.65]]){probe.ray.origin.set(x+dx,floor+3,startZ+dz);const hit=probe.intersectObjects(world.walkMeshes,false)[0];if(!hit||Math.abs(hit.point.y-floor)>.012)throw Error('Stationary action requires exact flat terrain');}
 const data=await fetch(assetRoot+record.id+'.glb').then(r=>{if(!r.ok)throw Error('Missing exact actor');return r.arrayBuffer()});
 const sha=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',data)),b=>b.toString(16).padStart(2,'0')).join('');
 if(sha!==record.sha256)throw Error('Changed exact actor');
 const gltf=await new GLTFLoader().parseAsync(data,assetRoot);if(gltf.animations.length)throw Error('Unexpected baked actions');
 const model=gltf.scene;scene.add(model);model.updateMatrixWorld(true);const calibration=calibrateAraToePivots(model,T),height=new T.Box3().setFromObject(model,true).getSize(new T.Vector3()).y;
 if(!(height>.8&&height<2.5))throw Error('Invalid human bounds');model.scale.setScalar(profile.height_m/height);model.updateMatrixWorld(true);const sole=collectSoles(model,T);
 model.traverse(o=>{if(o.isMesh){o.castShadow=true;o.receiveShadow=true;}});model.position.set(x,floor,startZ);model.rotation.y=Math.PI;model.updateMatrixWorld(true);scene.updateMatrixWorld(true);
 world.groundDetector??=new dependency.StaticGroundDetector(world.walkMeshes);
 const ctrl=createGroundedActor({model,mapping:unprefix(dependency.mixamoMapping),terrain:world.walkMeshes,dependency,groundDetector:world.groundDetector,fps:30,config:{walkSpeed:1.30,jogSpeed:2.60,runSpeed:3.80}});
 ctrl.renderFrame(15);ctrl.human.targetSpeed=0;const solver=new dependency.TwoBoneIK(),chains=Object.fromEntries(['left','right'].map(side=>{const k=side[0].toUpperCase()+side.slice(1);return [side,['UpLeg','Leg','Foot'].map(y=>model.getObjectByName(k+y))]}));
 let n=-1,visualRest=null,accepted=null,last=null;
 const restore=()=>{if(visualRest){for(const [b,q] of visualRest)b.quaternion.copy(q);model.updateMatrixWorld(true);visualRest=null;}};
 function correct(){let report=measureSoles({sole,controller:ctrl,world,T,verifyRaycast:n===0}),fixes=[];
  for(let pass=0;pass<3;pass++){let changed=false;
   for(const [side,v] of Object.entries(report)){const gap=v.minGap;if(Math.abs(gap)<.009||(v.phase!=='PLANTED'&&gap>=-.009))continue;
    if(Math.abs(gap)>correctionLimit)throw Error('Stationary action ankle correction beyond verified bound '+JSON.stringify({frame:n,side,gap,correctionLimit}));
    if(!visualRest)visualRest=Object.values(chains).flat().map(b=>[b,b.quaternion.clone()]);
    const [rootBone,middleBone,endBone]=chains[side],target=endBone.getWorldPosition(new T.Vector3());target.y-=gap;
    const sol=solver.solve({rootBone,middleBone,endBone,target,poleTarget:middleBone.getWorldPosition(new T.Vector3()),preserveEndRotation:true});
    if(!Number.isFinite(sol.error)||sol.error>.045)throw Error('Stationary action ankle unreachable');model.updateMatrixWorld(true);changed=true;fixes.push({side,gap,error:sol.error});}
   if(!changed)break;report=measureSoles({sole,controller:ctrl,world,T});}
  return {report,fixes};}
 // Compare exactly the quantized displayed rig, not just a root position,
 // across independent shards. No change to motion or replay state.
 function poseFingerprint(){
  model.updateMatrixWorld(true);const values=[];
  model.traverse(b=>{if(b.isBone)for(const v of [...b.position.toArray(),...b.quaternion.toArray()]){if(!Number.isFinite(v))throw Error('Invalid rig transform');const n=Math.round(v*10000);values.push(n===0?0:n);}});
  return values;
 }
 return {model,modelSha256:sha,id:record.id,calibration,correctionLimit,poseFingerprint,frame(frame){
  if(!Number.isInteger(frame)||frame<n||frame>=frames)throw Error('Invalid immutable action tick');
  while(n<frame){restore();n++;const event=events.find(e=>e.frame===n);if(event?.action==='crouch')ctrl.human.targetCrouch=event.amount;else if(event?.action==='stand')ctrl.human.targetCrouch=0;else if(event?.action==='jump'){accepted=ctrl.human.jump({height:event.height});if(!accepted)throw Error('Planned stationary jump not accepted');}
   // The controller updates selected bones, not every SkinnedMesh bind
   // matrix. A real render updates those matrices; skipped replay ticks
   // must do the exact same before visible sole measurement/IK.
   ctrl.renderFrame(15+n);if(matrixMode==='full-skinned-v2')model.updateMatrixWorld(true);const p=ctrl.human.position,hip=model.getObjectByName('Hips').getWorldPosition(new T.Vector3()),{report,fixes}=correct();
   if(Object.values(report).some(v=>v.minGap<-.014||(v.phase==='PLANTED'&&Math.abs(v.minGap)>.03))||Math.hypot(p.x-x,p.z-startZ)>.08||ctrl.human.speed>.05)throw Error('Actual stationary contact or bounded root physics failed at '+n);
   last={frame:n,position:p.toArray(),hip:hip.toArray(),speed:ctrl.human.speed,crouch:ctrl.human.crouch,phase:ctrl.human.jumpPhase,airborne:ctrl.human.airborne,sole:report,fixes,accepted};}
  return last;
 }};
}
