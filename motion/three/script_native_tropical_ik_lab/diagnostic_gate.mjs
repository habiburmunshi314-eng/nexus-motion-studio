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

let last=null,rr=[];
for(const tick of [99,100,101,102,103,104,105]){setPose(tick);let raw=getSoles();model.position.y=-Math.min(...Object.values(raw).flat().map(q=>q.gap));model.updateMatrixWorld(true);const all=getSoles(),contacts=[];
 for(const [side,pts]of Object.entries(all)){if(Math.min(...pts.map(q=>q.gap))<=.014)for(const q of pts)if(q.gap<=.009)contacts.push({...q,side});}
 const pairs=last?.contacts.flatMap(old=>{const q=contacts.find(v=>v.id===old.id&&v.side===old.side);if(!q)return[];return[{old,q,dx:q.x-old.x,dz:q.z-old.z,slip:Math.hypot(q.x-old.x,q.z-old.z)}];})||[];
 pairs.sort((a,b)=>b.slip-a.slip);for(const pair of pairs.slice(0,3)){const [mi,i]=pair.q.id.split(':').map(Number),mesh=meshes[mi],w=mesh.geometry.attributes.skinWeight,ix=mesh.geometry.attributes.skinIndex;pair.weights=Array.from({length:4},(_,k)=>({bone:mesh.skeleton.bones[ix.getComponent(i,k)].name,w:w.getComponent(i,k)}));}
 const leg={};for(const [side,l]of [['left','l'],['right','r']])leg[side]=['thigh','calf','foot','toe0'].map(n=>{const b=bones.get('bip01 '+l+' '+n);return{name:b?.name,parent:b?.parent?.name,position:b?.getWorldPosition(new T.Vector3()).toArray(),local:b?.position.toArray(),quat:b?.getWorldQuaternion(new T.Quaternion()).toArray()}});
 rr.push({tick,contactCounts:Object.fromEntries(['left','right'].map(s=>[s,contacts.filter(q=>q.side===s).length])),pairCount:pairs.length,top:pairs.slice(0,3),leg});last={contacts};}
window.diagnosticReceipt={status:'worst_actual_planted_contact_diagnostic',sourceModel:modelPin.sha256,sourceAnimation:animPin.sha256,rows:rr};window.ready=true;
