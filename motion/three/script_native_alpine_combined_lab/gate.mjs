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
const modelPin=pins.models.Male_Adult_12,animPin=pins.animations.male;
req(identity.source_asset==='Male_Adult_12'&&identity.model_sha256===modelPin.sha256&&identity.animation_sha256===animPin.sha256,'Identity mismatch');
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
req(bones.size===80&&tris===6722&&skinned>=2&&a.animations.length===25&&m.animations.length===0,'Source geometry changed');
const pelvis=bones.get('bip01 pelvis'),src=abones.get('bip01 pelvis'),bind=pelvis.position.clone(),scale=bind.y/src.position.y,clip=a.animations.find(c=>c.name==='walk');
req(Math.abs(clip.duration-pins.walkBySex.male.duration)<1e-5&&clip.tracks.length===53&&scale>=.9&&scale<=1.1,'Source clip mismatch');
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
let prev=null,anchors=new Map(),rows=[],metrics={maxRootXZError:0,maxCutXZError:0,maxPenetration:0,maxSupportGap:0,maxSwingGap:0,maxVerticalCorrectionFromRootGround:0,maxSlip:0,maxContactDrift:0,minStep:Infinity,maxStep:0,commonContactSamples:0,doubleSupport:0,singleSupport:0,supportFrames:{left:0,right:0},totalSoleSamples:0};
const cuts=new Set(p.proposed_compiled.shots.map(s=>s.end_tick));
for(let tick=0;tick<expected.size;tick++){const e=expected.get(tick);setPose(tick);let raw=getSoles(),minimum=Math.min(...Object.values(raw).flat().map(q=>q.gap));model.position.y=-minimum;model.updateMatrixWorld(true);const all=getSoles(),hip=pelvis.getWorldPosition(new T.Vector3()).toArray(),rootError=Math.hypot(hip[0]-e.root[0],hip[2]-e.root[2]);metrics.maxRootXZError=Math.max(metrics.maxRootXZError,rootError);if(cuts.has(tick))metrics.maxCutXZError=Math.max(metrics.maxCutXZError,rootError);
metrics.maxVerticalCorrectionFromRootGround=Math.max(metrics.maxVerticalCorrectionFromRootGround,Math.abs(model.position.y-e.root[1]));
let lows={},contacts=[],slip=0,drift=0,na=new Map();for(const [side,pts]of Object.entries(all)){const low=Math.min(...pts.map(q=>q.gap));lows[side]=low;metrics.totalSoleSamples+=pts.length;metrics.maxPenetration=Math.max(metrics.maxPenetration,-low);metrics.maxSwingGap=Math.max(metrics.maxSwingGap,low);if(low<=.014){metrics.supportFrames[side]++;for(const q of pts)if(q.gap<=.009){const id=side+':'+q.id,last=prev?.contacts.find(r=>r.id===id),anc=anchors.get(id)||[q.x,q.z];if(last){metrics.commonContactSamples++;slip=Math.max(slip,Math.hypot(q.x-last.x,q.z-last.z));}drift=Math.max(drift,Math.hypot(q.x-anc[0],q.z-anc[1]));na.set(id,anc);contacts.push({...q,id});}}}
const supporting=Object.values(lows).filter(x=>x<=.014).length;if(supporting===1)metrics.singleSupport++;if(supporting===2)metrics.doubleSupport++;metrics.maxSupportGap=Math.max(metrics.maxSupportGap,Math.min(...Object.values(lows)));metrics.maxSlip=Math.max(metrics.maxSlip,slip);metrics.maxContactDrift=Math.max(metrics.maxContactDrift,drift);
const step=prev?Math.hypot(hip[0]-prev.hip[0],hip[2]-prev.hip[2]):0;if(prev){metrics.maxStep=Math.max(metrics.maxStep,step);metrics.minStep=Math.min(metrics.minStep,step);}const pose=[...bones.values()].flatMap(o=>[...o.position.toArray(),...o.quaternion.toArray()]);req(pose.every(Number.isFinite),'Nonfinite actual pose');
rows.push({tick,hip,expectedRoot:e.root,rootError,lows,contacts:contacts.length,slip,drift,step,rootY:model.position.y,poseChecksum:pose.reduce((s,x,i)=>s+x*(i+1),0)});prev={hip,contacts};anchors=na;}
const limits={maxRootXZError:1e-6,maxCutXZError:1e-6,maxPenetration:.002,maxSupportGap:.002,maxSwingGap:.13,maxVerticalCorrectionFromRootGround:.04,maxSlip:.022,maxContactDrift:.055,maxStep:.075};
const failures=Object.entries(limits).filter(([k,val])=>!Number.isFinite(metrics[k])||metrics[k]>val).map(([k,limit])=>({k,value:metrics[k],limit}));
if(metrics.singleSupport+metrics.doubleSupport!==expected.size||metrics.commonContactSamples<100||!metrics.supportFrames.left||!metrics.supportFrames.right)failures.push({k:'insufficientSupportEvidence'});
window.receipt={status:failures.length?'HOLD_actual_walk_pose':'actual_walk_pose_geometry_pass_native_render_hold',renderAuthorized:false,rasterCount:0,curveProposal:curve,actualCurveGroundAudit:{maxActualCurveSlope,validationRays,maxTriangleRayError,groundCount},source:{model:modelPin.sha256,anim:animPin.sha256,tracks:tracks.length,triangles:tris,bones:bones.size,skinMeshes:skinned,restMax,clipDuration:clip.duration,stride:stride.toArray(),speed,soleSamples:{left:sole.left.length,right:sole.right.length}},terrain:terrain.stats,actorId:b.actor_id,ticks:expected.size,limits,metrics,failures,rows};

import {verifyImmutableCombinedReceipts} from './combined_contract.mjs';
import {verifyCombinedSkinEnvironment} from './combined_gate.mjs';
import {prepareVerifiedCombinedNative} from './native_renderer.mjs';
import {buildAlpinePanorama} from '../mountain_panorama_environment/motion/three/alpine_panorama_terrain.mjs';
import {buildAlpineNativeScatter} from '../mountain_panorama_environment/motion/three/alpine_native_scatter.mjs';
import {attachAlpinePanoramaMaterial} from '../mountain_panorama_environment/motion/three/alpine_panorama_material.mjs';
const rawReceipts={tracking:await(await fetch('actual_scenic_camera_receipt.json.txt')).text(),curve:await(await fetch('actual_mountain_pose_receipt.json.txt')).text(),proposal:await(await fetch('proposal.json')).text()},verified=await verifyImmutableCombinedReceipts(rawReceipts,'alpine-actual-combined-geometry-lab'),tracking=verified.tracking;
req(!failures.length&&JSON.stringify(verified.curve.rows)===JSON.stringify(rows)&&JSON.stringify(verified.curve.metrics)===JSON.stringify(metrics),'Actual new M12 source pose changed');
const world=p.proposed_compiled.worlds.alpine,pan=buildAlpinePanorama(T,world,terrain,{mode:'script-world-alpine-panorama-geometry-lab'}),next=pan.terrain;
const rawCamera=rawReceipts.tracking,rawForestReceipts={proposal:rawReceipts.proposal,pose:rawReceipts.curve,boxes:await(await fetch('actual_mountain_boxes.json.txt')).text()};
const scatter=await buildAlpineNativeScatter({THREE:T,world,panorama:pan,rawReceipts:rawForestReceipts,cameraReceipt:tracking,rawCamera,mode:'script-world-alpine-scatter-geometry-lab'});
req(pan.stats.geometryPass&&pan.stats.rootSourceUnchanged&&scatter.stats.geometryPass&&scatter.stats.grass>=500&&scatter.stats.rocks>=10&&scatter.stats.combinedTerrainTriangles<=650000,'Actual alpine terrain/scatter structural HOLD');
const forest={group:scatter.group,renderAuthorized:false,productionEligible:false,qualityHold:true,stats:{geometryPass:true,reasons:[],panorama:pan.stats,scatter:scatter.stats,qualityCaveats:['Static native grass and rocks, no wind deformation','No visual grade until representative review']}};
const poseAt=tick=>{setPose(tick);model.position.y=rows[tick].rootY;model.updateMatrixWorld(true);return model;};
window.combinedReceipt=await verifyCombinedSkinEnvironment({T,p,curve,rows,tracking,forest,terrain:next,poseAt,mode:'alpine-actual-combined-geometry-lab'});
// Same approved dense camera sample grid, now occlusion tested against actual scatter.
const cam=new T.PerspectiveCamera(50,1080/1920,.05,6500),rays=new T.Raycaster(),farRows=[];
for(const tick of [0,15,30,45,59,60,75,90,105,120]){const q=tracking.samples[tick];cam.position.set(...q.eye);cam.quaternion.set(...q.quat);cam.setFocalLength(q.focalMm);cam.updateMatrixWorld(true);cam.updateProjectionMatrix();let count=0,far100=0,far300=0,sky=0,maxDepth=0,blocked=0;
 for(const y of [-.3,-.1,.1,.3,.5,.7,.9])for(const x of [-.9,-.6,-.3,0,.3,.6,.9]){count++;rays.setFromCamera(new T.Vector2(x,y),cam);rays.near=.05;rays.far=6500;const h=rays.intersectObjects(next.meshes,false)[0];if(!h){sky++;continue;}if(h.distance<100)continue;const obstruction=rays.intersectObjects(scatter.group.children,false)[0];if(obstruction&&obstruction.distance<h.distance){blocked++;continue;}far100++;if(h.distance>=300)far300++;maxDepth=Math.max(maxDepth,h.distance);}
 farRows.push({tick,count,far100Ratio:far100/count,far300Ratio:far300/count,skyRatio:sky/count,maxDepth,blocked});
}
const farPass=farRows.every(q=>q.tick<60?q.far100Ratio>=tracking.limits.estFar100Ratio&&q.far300Ratio>=tracking.limits.estFar300Ratio:q.far100Ratio>=tracking.limits.trackFar100Ratio);
window.combinedReceipt={...window.combinedReceipt,actualCombinedFarRays:farRows,actualCombinedFarPass:farPass};
if(!farPass){window.combinedReceipt.status='HOLD_combined_scenic_visibility';window.combinedReceipt.failures.push('HOLD actual low grass/rocks block approved far composition');}
window.ready=true;
window.prepareDiagnostic=async({optIn=false}={})=>{
 req(optIn&&window.combinedReceipt.status==='actual_combined_skin_geometry_pass_quality_review_required'&&window.combinedReceipt.failures.length===0&&window.combinedReceipt.environmentHolds.length===0&&farPass,'Alpine combined native geometry HOLD');
 const receipt=await(await fetch('../../nexus_motion_quality/motion/three/script_world_macro_asset_receipt.json')).json(),statistics=await(await fetch('../../nexus_motion_quality/motion/three/script_terrain_macro_statistics.json')).json(),textures={},loader=new T.TextureLoader(),textureProof=[];
 for(const l of ['forest_floor','ambientcg_grass002','rocky_terrain']){textures[l]={};for(const [tag,suffix]of [['diff','Diffuse'],['normal','nor_gl'],['rough','Rough']]){const filename=l+'_'+suffix+'.jpg',r=receipt.find(x=>x.file===filename);req(r?.license==='CC0','Unverified macro texture');const res=await fetch('macro-assets/'+filename);req(res.ok,'Missing exact macro texture '+filename);const data=await res.arrayBuffer(),sha=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',data)),x=>x.toString(16).padStart(2,'0')).join('');req(sha===r.sha256&&data.byteLength===r.bytes,'Macro texture exact bytes changed');const blob=URL.createObjectURL(new Blob([data],{type:'image/jpeg'}));let tex;try{tex=await loader.loadAsync(blob);}finally{URL.revokeObjectURL(blob);}req(tex.image.width===1024&&tex.image.height===1024,'Macro texture dimension mismatch');textures[l][tag]=tex;textureProof.push({filename,sha,width:1024,height:1024});}}
 const native=await prepareVerifiedCombinedNative({T,world,terrain:next,tracking,poseAt,forest,combined:window.combinedReceipt,attachMaterial:(T0,args)=>attachAlpinePanoramaMaterial(T0,{...args,mode:'script-world-alpine-material-lab'}),textures,statistics,assetReceipt:receipt,optIn:true});document.body.style.margin='0';document.body.appendChild(native.renderer.domElement);window.combinedShaderReceipt={...native.shaderProof,textureProof};window.renderDiagnostic=native.renderDiagnostic;return window.combinedShaderReceipt;
};
