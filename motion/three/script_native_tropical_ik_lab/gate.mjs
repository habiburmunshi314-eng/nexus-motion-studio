/** Dormant geometry-only actual skin/pose audit. No renderer or visual approval. */
import * as T from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {buildTerrainWorld} from '../../nexus_motion_quality/motion/three/procedural_world_terrain_lab/terrain.mjs';
import {verifyProposedWalkGeometry} from '../../nexus_motion_quality/motion/three/script_locomotion_lab/script_walk_speed_path.mjs';
const key=n=>n.replace(/^.*[|:]/,'').trim().toLowerCase().replace(/[\s_-]+/g,' ');
const req=(v,m)=>{if(!v)throw Error(m)};
const pins=await (await fetch('../../nexus_motion_quality/motion/three/rocketbox_pins.json')).json();
const p=await (await fetch('proposal.json')).json(), b=p.source_binding,identity=b.source_identity;
const modelPin=pins.models.Female_Adult_01,animPin=pins.animations.female;
req(identity.source_asset==='Female_Adult_01'&&identity.model_sha256===modelPin.sha256&&identity.animation_sha256===animPin.sha256,'Identity mismatch');
const w=b.compiled.worlds[b.world_id],terrain=buildTerrainWorld(T,w,{labOnly:true});
const geometry=verifyProposedWalkGeometry(T,p,{[w.id]:terrain.binding},{labOnly:true}).geometry;
const nominalExpected=new Map(geometry.shots.flatMap(s=>s.tracks[0].samples.map(r=>[r.worldTick,r])));
req(nominalExpected.size===p.proposed_compiled.total_ticks+1&&[...nominalExpected.values()].every(r=>Math.abs(r.yaw)<1e-9),'Unverified clock/heading');
async function bytes(r){const f=await fetch('assets/'+r.file);req(f.ok,'Missing source bytes: '+r.file);const raw=await f.arrayBuffer();const h=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',raw)),v=>v.toString(16).padStart(2,'0')).join('');req(raw.byteLength===r.bytes&&h===r.sha256,'Pin mismatch '+r.file);return raw;}
const loader=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);await MeshoptDecoder.ready;
const [m,a]=await Promise.all([loader.parseAsync(await bytes(modelPin),''),loader.parseAsync(await bytes(animPin),'')]);
const model=m.scene;model.updateMatrixWorld(true);let tris=0,skinned=0;const bones=new Map(),abones=new Map(),meshes=[];
model.traverse(o=>{if(o.isBone){req(!bones.has(key(o.name)),'Duplicate model bone');bones.set(key(o.name),o)}if(o.isMesh){tris+=(o.geometry.index?.count||o.geometry.attributes.position.count)/3;if(o.isSkinnedMesh){skinned++;meshes.push(o)}}});
a.scene.traverse(o=>{if(key(o.name).startsWith('bip01 '))abones.set(key(o.name),o)});
req(bones.size===80&&tris===8732&&skinned>=2&&a.animations.length===25&&m.animations.length===0,'Source geometry changed');
const pelvis=bones.get('bip01 pelvis'),src=abones.get('bip01 pelvis'),bind=pelvis.position.clone(),scale=bind.y/src.position.y,clip=a.animations.find(c=>c.name==='walk');
req(Math.abs(clip.duration-pins.walkBySex.female.duration)<1e-5&&clip.tracks.length===55&&scale>=.9&&scale<=1.1,'Source clip mismatch');
let positionTrack,positionSource,restMax=0;const tracks=clip.tracks.map(t=>{const dot=t.name.lastIndexOf('.'),k=key(t.name.slice(0,dot)),prop=t.name.slice(dot+1),target=bones.get(k),ref=abones.get(k);req(target&&ref,'Missing bone '+k);restMax=Math.max(restMax,target.quaternion.angleTo(ref.quaternion));const entry={target,prop,interpolant:t.createInterpolant()};if(prop==='position'){req(k==='bip01 pelvis'&&!positionTrack,'Unexpected root track');positionTrack=entry;positionSource=t}else req(prop==='quaternion','Unsupported track');return entry});
req(restMax<=.025&&positionTrack,'Retarget rest mismatch');const p0=new T.Vector3().fromArray(positionTrack.interpolant.evaluate(0)),p1=new T.Vector3().fromArray(positionTrack.interpolant.evaluate(clip.duration)),stride=p1.clone().sub(p0).multiplyScalar(scale),speed=Math.hypot(stride.x,stride.z)/clip.duration;
req(Math.abs(speed-p.source_nominal_speed_mps)<=.015&&stride.z>0&&Math.abs(stride.x)<=.12&&Math.abs(stride.y)<=.07,'Source stride mismatch');
import {proposeAuthoredRootCurve} from './source_curve.mjs';
const curve=await proposeAuthoredRootCurve(p,positionSource,scale,clip.duration);
const expected=new Map(curve.samples.map(r=>[r.tick,{root:[r.xz[0],0,r.xz[1]],yaw:r.yaw}]));
const sole={left:[],right:[]},v=new T.Vector3();
for(const [side,l] of [['left','l'],['right','r']]){const ankle=bones.get('bip01 '+l+' foot').getWorldPosition(new T.Vector3());for(const [mi,mesh] of meshes.entries()){const {position:pos,skinWeight:sw,skinIndex:ix}=mesh.geometry.attributes,bn=mesh.skeleton.bones.map(o=>key(o.name)),relevant=new Set(['foot','calf','toe0'].map(n=>'bip01 '+l+' '+n));for(let i=0;i<pos.count;i++){let best=0;for(let j=1;j<4;j++)if(sw.getComponent(i,j)>sw.getComponent(i,best))best=j;if(!relevant.has(bn[ix.getComponent(i,best)]))continue;mesh.getVertexPosition(i,v).applyMatrix4(mesh.matrixWorld);if(v.y<=ankle.y+.008)sole[side].push({mesh,i,id:mi+':'+i});}}req(sole[side].length>=12,'Insufficient shoe mesh');}
const central=terrain.meshes.find(o=>o.userData.region[0]===1&&o.userData.region[1]===1),half=w.extent_m/2,ray=new T.Raycaster(new T.Vector3(),new T.Vector3(0,-1,0));
let validationRays=0,maxTriangleRayError=0,groundCount=0;
const gp=central.geometry.attributes.position,gi=central.geometry.index,N=73;
req(gp.count===N*N&&gi.count===72*72*6&&central.matrixWorld.equals(new T.Matrix4()),'Unexpected indexed tile topology');
function ground(x,z){req(Math.abs(x)<half&&Math.abs(z)<half,'Sole outside generated center tile');const i=Math.min(71,Math.max(0,Math.floor((x+half)/(2*half)*72))),j=Math.min(71,Math.max(0,Math.floor((z+half)/(2*half)*72))),offset=6*(j*72+i);let y=null;for(let k=offset;k<offset+6;k+=3){const a=gi.getX(k),b=gi.getX(k+1),c=gi.getX(k+2),ax=gp.getX(a),az=gp.getZ(a),bx=gp.getX(b),bz=gp.getZ(b),cx=gp.getX(c),cz=gp.getZ(c),d=(bz-cz)*(ax-cx)+(cx-bx)*(az-cz),u=((bz-cz)*(x-cx)+(cx-bx)*(z-cz))/d,v=((cz-az)*(x-cx)+(ax-cx)*(z-cz))/d,h=1-u-v;
if(u>=-1e-6&&v>=-1e-6&&h>=-1e-6){y=u*gp.getY(a)+v*gp.getY(b)+h*gp.getY(c);break;}}
req(Number.isFinite(y),'Missing actual indexed triangle');if(groundCount++%137===0){ray.ray.origin.set(x,terrain.stats.actualBounds.maxY+2,z);const hit=ray.intersectObject(central,false)[0];req(hit,'Independent ray missed indexed ground');maxTriangleRayError=Math.max(maxTriangleRayError,Math.abs(y-hit.point.y));validationRays++;req(maxTriangleRayError<1e-7,'Indexed triangle vs native ray mismatch');}return y;}
let maxActualCurveSlope=0;
for(const [tick,e]of expected){const [x,,z]=e.root,y=ground(x,z);e.root[1]=y;for(let k=0;k<8;k++){const a=k*Math.PI/4,h=ground(x+.35*Math.cos(a),z+.35*Math.sin(a));maxActualCurveSlope=Math.max(maxActualCurveSlope,Math.abs(h-y)/.35);}req(maxActualCurveSlope<=.60,'Actual curve slope exceeds gate');if(tick>0)req(Math.abs(y-expected.get(tick-1).root[1])<=.10,'Actual curve ground discontinuity');}

function getSoles(){const out={};for(const [side,rows]of Object.entries(sole)){out[side]=rows.map(({mesh,i,id})=>{mesh.getVertexPosition(i,v).applyMatrix4(mesh.matrixWorld);const gy=ground(v.x,v.z);return{id,x:v.x,z:v.z,y:v.y,gap:v.y-gy}})}return out;}
const initial=expected.get(0).root;
function setPose(tick){const cycle=Math.floor(tick/36),phase=tick%36/30;for(const t of tracks){const a=t.interpolant.evaluate(phase);if(t.prop==='position')t.target.position.set(bind.x+(a[0]-src.position.x)*scale,bind.y+(a[1]-src.position.y)*scale,bind.z+(a[2]-src.position.z)*scale);else t.target.quaternion.fromArray(a).normalize();}
model.position.set(initial[0]-bind.x-(p0.x-src.position.x)*scale+cycle*stride.x,0,initial[2]-bind.z-(p0.z-src.position.z)*scale+cycle*stride.z);model.updateMatrixWorld(true);}
import {TwoBoneIK} from './TwoBoneIK.mjs';
const diagnosticBytes=await (await fetch('diagnostic.json')).arrayBuffer();
const diagnostic=JSON.parse(new TextDecoder().decode(diagnosticBytes));
const priorBytes=await (await fetch('original_pose_hold.json.txt')).arrayBuffer(),oldSHA=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',priorBytes)),x=>x.toString(16).padStart(2,'0')).join('');
req(oldSHA==='0f812d2cf53e72d2151c5db92ebaffbc3e737c3078b0f92aa04077be37741bf3','Immutable actual source HOLD changed');
const prior=JSON.parse(new TextDecoder().decode(priorBytes));
const worst=diagnostic.rows.find(r=>r.tick===102).top[0];
req(worst.q.side==='left'&&worst.q.id==='2:2859'&&worst.weights[0].bone==='Bip01_L_Toe0'&&worst.weights[0].w===1&&Math.abs(worst.slip-prior.metrics.maxSlip)<1e-12,'Measured toe-off slip diagnosis changed');
const ik=new TwoBoneIK(),chain=['thigh','calf','foot'].map(n=>bones.get('bip01 l '+n));
req(chain.every(Boolean)&&chain[1].parent===chain[0]&&chain[2].parent===chain[1],'Exact Biped leg not direct chain');
const correctionDirection=new T.Vector3(-worst.dx,0,-worst.dz).normalize(),amplitude=.001;
const weights=new Map([[101,.5],[102,1],[103,.5]]);
const correctionRows=[],poseViolations=[],correctionMetrics={maxAnkleTargetDelta:0,maxEndError:0,maxOrientationError:0,maxBoneLengthChange:0,maxLocalAngleChange:0,maxCorrectionAngleStep:0,maxRootChange:0,maxNonChainBoneChange:0,maxActualAnkleMove:0,maxToeLocalChange:0};
let priorOffsets=chain.map(()=>new T.Quaternion());
function stabilization(tick,{record=true}={}){const rootBefore=model.position.clone(),pelvisBefore=pelvis.getWorldPosition(new T.Vector3()),before=new Map([...bones.values()].map(b=>[b,{p:b.position.clone(),q:b.quaternion.clone()}]));const w=weights.get(tick)||0;
 const pos=chain.map(b=>b.getWorldPosition(new T.Vector3())),lengths=[pos[0].distanceTo(pos[1]),pos[1].distanceTo(pos[2])],rot=chain[2].getWorldQuaternion(new T.Quaternion()),toe=bones.get('bip01 l toe0'),toeBefore={p:toe.position.clone(),q:toe.quaternion.clone()};
 let result={reachable:true,error:0},target=pos[2].clone().addScaledVector(correctionDirection,amplitude*w);
 if(w){result=ik.solve({rootBone:chain[0],middleBone:chain[1],endBone:chain[2],target,poleTarget:pos[1],preserveEndRotation:true});model.updateMatrixWorld(true);}
 if(!record)return;
 const after=chain.map(b=>b.getWorldPosition(new T.Vector3())),lengthDelta=Math.max(Math.abs(after[0].distanceTo(after[1])-lengths[0]),Math.abs(after[1].distanceTo(after[2])-lengths[1])),orientationDelta=rot.angleTo(chain[2].getWorldQuaternion(new T.Quaternion())),rootDelta=Math.max(rootBefore.distanceTo(model.position),pelvisBefore.distanceTo(pelvis.getWorldPosition(new T.Vector3()))),endDelta=after[2].distanceTo(pos[2]),toeLocalDelta=Math.max(toeBefore.p.distanceTo(toe.position),toeBefore.q.angleTo(toe.quaternion));
 const offsets=chain.map(b=>before.get(b).q.clone().invert().multiply(b.quaternion).normalize()),localDelta=Math.max(...offsets.map(q=>q.angleTo(new T.Quaternion()))),offsetStep=Math.max(...offsets.map((q,i)=>q.angleTo(priorOffsets[i])));priorOffsets=offsets;
 let other=0;for(const [b,old]of before){other=Math.max(other,b.position.distanceTo(old.p));if(!chain.includes(b))other=Math.max(other,Math.max(...old.q.toArray().map((x,i)=>Math.abs(x-b.quaternion.toArray()[i]))));}
 const ms={maxAnkleTargetDelta:amplitude*w,maxEndError:result.error,maxOrientationError:orientationDelta,maxBoneLengthChange:lengthDelta,maxLocalAngleChange:localDelta,maxCorrectionAngleStep:offsetStep,maxRootChange:rootDelta,maxNonChainBoneChange:other,maxActualAnkleMove:endDelta,maxToeLocalChange:toeLocalDelta};
 for(const [k,v]of Object.entries(ms))correctionMetrics[k]=Math.max(correctionMetrics[k],v);
 if(!result.reachable||result.error>1e-5||orientationDelta>1e-6||lengthDelta>1e-7||rootDelta>1e-10||other>1e-6||localDelta>.035||offsetStep>.018||endDelta>.0011||toeLocalDelta>1e-6)poseViolations.push({tick,result,ms});
 if(w||offsetStep>1e-8)correctionRows.push({tick,w,result,ms,lengths,offsets:offsets.map(q=>q.toArray())});}

let prev=null,anchors=new Map(),rows=[],metrics={maxRootXZError:0,maxCutXZError:0,maxPenetration:0,maxSupportGap:0,maxSwingGap:0,maxVerticalCorrectionFromRootGround:0,maxSlip:0,maxContactDrift:0,minStep:Infinity,maxStep:0,commonContactSamples:0,doubleSupport:0,singleSupport:0,supportFrames:{left:0,right:0},totalSoleSamples:0};
const cuts=new Set(p.proposed_compiled.shots.map(s=>s.end_tick));
for(let tick=0;tick<expected.size;tick++){const e=expected.get(tick);setPose(tick);let raw=getSoles(),minimum=Math.min(...Object.values(raw).flat().map(q=>q.gap));model.position.y=-minimum;model.updateMatrixWorld(true);stabilization(tick);const all=getSoles(),hip=pelvis.getWorldPosition(new T.Vector3()).toArray(),rootError=Math.hypot(hip[0]-e.root[0],hip[2]-e.root[2]);metrics.maxRootXZError=Math.max(metrics.maxRootXZError,rootError);if(cuts.has(tick))metrics.maxCutXZError=Math.max(metrics.maxCutXZError,rootError);
metrics.maxVerticalCorrectionFromRootGround=Math.max(metrics.maxVerticalCorrectionFromRootGround,Math.abs(model.position.y-e.root[1]));
let lows={},contacts=[],slip=0,drift=0,na=new Map();for(const [side,pts]of Object.entries(all)){const low=Math.min(...pts.map(q=>q.gap));lows[side]=low;metrics.totalSoleSamples+=pts.length;metrics.maxPenetration=Math.max(metrics.maxPenetration,-low);metrics.maxSwingGap=Math.max(metrics.maxSwingGap,low);if(low<=.014){metrics.supportFrames[side]++;for(const q of pts)if(q.gap<=.009){const id=side+':'+q.id,last=prev?.contacts.find(r=>r.id===id),anc=anchors.get(id)||[q.x,q.z];if(last){metrics.commonContactSamples++;slip=Math.max(slip,Math.hypot(q.x-last.x,q.z-last.z));}drift=Math.max(drift,Math.hypot(q.x-anc[0],q.z-anc[1]));na.set(id,anc);contacts.push({...q,id});}}}
const supporting=Object.values(lows).filter(x=>x<=.014).length;if(supporting===1)metrics.singleSupport++;if(supporting===2)metrics.doubleSupport++;metrics.maxSupportGap=Math.max(metrics.maxSupportGap,Math.min(...Object.values(lows)));metrics.maxSlip=Math.max(metrics.maxSlip,slip);metrics.maxContactDrift=Math.max(metrics.maxContactDrift,drift);
const step=prev?Math.hypot(hip[0]-prev.hip[0],hip[2]-prev.hip[2]):0;if(prev){metrics.maxStep=Math.max(metrics.maxStep,step);metrics.minStep=Math.min(metrics.minStep,step);}const pose=[...bones.values()].flatMap(o=>[...o.position.toArray(),...o.quaternion.toArray()]);req(pose.every(Number.isFinite),'Nonfinite actual pose');
rows.push({tick,hip,expectedRoot:e.root,rootError,lows,contacts:contacts.length,slip,drift,step,rootY:model.position.y,poseChecksum:pose.reduce((s,x,i)=>s+x*(i+1),0)});prev={hip,contacts};anchors=na;}
const limits={maxRootXZError:1e-6,maxCutXZError:1e-6,maxPenetration:.002,maxSupportGap:.002,maxSwingGap:.13,maxVerticalCorrectionFromRootGround:.04,maxSlip:.022,maxContactDrift:.055,maxStep:.075};
const failures=Object.entries(limits).filter(([k,val])=>!Number.isFinite(metrics[k])||metrics[k]>val).map(([k,limit])=>({k,value:metrics[k],limit}));
if(metrics.singleSupport+metrics.doubleSupport!==expected.size||metrics.commonContactSamples<100||!metrics.supportFrames.left||!metrics.supportFrames.right)failures.push({k:'insufficientSupportEvidence'});
if(poseViolations.length)failures.push({k:'bounded_ik_pose_integrity',poseViolations});
window.receipt={correction:{status:'explicit_source_specific_candidate',originalHoldSha256:oldSHA,amplitude,correctionDirection:correctionDirection.toArray(),weightedTickWindow:[...weights],metrics:correctionMetrics,rows:correctionRows,poseViolations},status:failures.length?'HOLD_actual_walk_pose':'actual_walk_pose_geometry_pass_native_render_hold',renderAuthorized:false,rasterCount:0,curveProposal:curve,actualCurveGroundAudit:{maxActualCurveSlope,validationRays,maxTriangleRayError,groundCount},source:{model:modelPin.sha256,anim:animPin.sha256,tracks:tracks.length,triangles:tris,bones:bones.size,skinMeshes:skinned,restMax,clipDuration:clip.duration,stride:stride.toArray(),speed,soleSamples:{left:sole.left.length,right:sole.right.length}},terrain:terrain.stats,actorId:b.actor_id,ticks:expected.size,limits,metrics,failures,rows};
const camera=new T.PerspectiveCamera(50,1080/1920,.05,6500);
const cameraRows=[];let minMargin=Infinity,minCameraGround=Infinity,camFails=[];
const projected=new T.Vector3();
function setCamera(tick){const s=p.proposed_compiled.shots.find(q=>tick>=q.start_tick&&tick<q.end_tick)||p.proposed_compiled.shots.at(-1),f=Math.min(1,(tick-s.start_tick)/(s.end_tick-s.start_tick)),c=s.camera;
 const eye=c.start_m.map((x,i)=>x+(c.end_m[i]-x)*f);
 camera.position.set(...eye);camera.setFocalLength(c.focal_mm);camera.lookAt(...c.look_at_m);camera.updateMatrixWorld(true);camera.updateProjectionMatrix();return {eye,s};
}
for(const r of rows){setPose(r.tick);model.position.y=r.rootY;model.updateMatrixWorld(true);stabilization(r.tick,{record:false});const {eye}=setCamera(r.tick);
 // actual skinned bounding box: conservative whole-actor visibility
 const bb=new T.Box3().setFromObject(model,true);let pxmin=Infinity,pxmax=-Infinity,pymin=Infinity,pymax=-Infinity,behind=false;
 for(const x of [bb.min.x,bb.max.x])for(const y of [bb.min.y,bb.max.y])for(const z of [bb.min.z,bb.max.z]){projected.set(x,y,z).project(camera);pxmin=Math.min(pxmin,projected.x);pxmax=Math.max(pxmax,projected.x);pymin=Math.min(pymin,projected.y);pymax=Math.max(pymax,projected.y);behind ||=projected.z< -1||projected.z>1;}
 const margin=Math.min(1+pxmin,1-pxmax,1+pymin,1-pymax),clearance=eye[1]-ground(eye[0],eye[2]);minMargin=Math.min(minMargin,margin);minCameraGround=Math.min(minCameraGround,clearance);
 if(margin<0||behind||clearance<.10)camFails.push(r.tick);cameraRows.push({tick:r.tick,margin,clearance,ndc:[pxmin,pxmax,pymin,pymax],behind});
}
window.cameraReceipt={status:camFails.length?'HOLD_original_camera':'actual_conservative_actor_bounds_and_camera_ground_pass',minMargin,minCameraGround,failedTicks:camFails,rows:cameraRows,renderAuthority:false,scope:'bare terrain only; no occlusion or visual-grade proof'};

import {proposeTrackingCamera} from './tracking_camera.mjs';
const actualBoxes=rows.map(r=>{setPose(r.tick);model.position.y=r.rootY;model.updateMatrixWorld(true);stabilization(r.tick,{record:false});const bb=new T.Box3().setFromObject(model,true);return {tick:r.tick,min:bb.min.toArray(),max:bb.max.toArray()};});
if(!failures.length)window.trackingReceipt=await proposeTrackingCamera(T,p,curve,actualBoxes,ground,window.cameraReceipt,{optIn:true});
window.ready=true;
