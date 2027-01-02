/** Candidate: same pinned MIT Rocketbox Biped actor and authored walking
 * clip, actual displayed shoe geometry and flat trail raycast evidence.
 * Deterministic 30 Hz, no inferred locomotion or terrain/IK claims. */
import * as T from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {exactBytes,boneKey} from './rocketbox_cast.mjs';
export const version='rocketbox-walk-v1',fps=30,cycleFrames=36;
const finite=v=>typeof v==='number'&&Number.isFinite(v);
const norm=v=>Math.hypot(...v);
export function validWalkPlan(q,pins){
 const a=q?.actor_profile,r=pins?.models?.[q?.rocketbox_asset];
 return q?.rocketbox_version===version&&q.rocketbox_clip==='walk'&&q.scene==='walk'&&q.location==='forest'&&q.light==='day'&&q.wet===false&&q.parked===false&&q.crowd_count===0
 &&!q.stationary_version&&!q.stationary_track&&!q.gait&&!q.gait_track&&!q.textured_lead&&!q.tevy_forest&&!q.rocketbox_prop&&!q.rocketbox_source_start
 &&(q.action===undefined||q.action==='default')&&a&&typeof a.id==='string'&&/^[a-f0-9]{16}$/.test(a.id)&&Number.isInteger(a.age)&&a.age>=18&&a.age<=65&&a.wardrobe==='modern_neutral'
 &&typeof a.female==='boolean'&&(a.female?'female':'male')===r?.sex&&r?.bones===80&&pins.approvedPairs[q.rocketbox_asset]?.includes('walk')
 &&Number.isInteger(q.layout)&&q.layout>=0&&q.layout<=0xffffffff&&Number.isInteger(q.rocketbox_frames)&&q.rocketbox_frames>=3&&q.rocketbox_frames<=181
 &&Number.isInteger(q.rocketbox_group)&&q.rocketbox_group>=0&&Number.isInteger(q.frames)&&q.frames>=1&&q.frames<=q.rocketbox_frames&&Number.isInteger(q.start)&&q.start>=q.rocketbox_group&&q.start+q.frames<=q.rocketbox_group+q.rocketbox_frames
 &&['push','arc','pull'].includes(q.camera);
}
function collectSoles(model,bones){
 const sole={left:[],right:[]},v=new T.Vector3();let meshID=0;
 for(const [side,letter] of [['left','l'],['right','r']]){
  const ankle=bones.get('bip01 '+letter+' foot')?.getWorldPosition(new T.Vector3());
  if(!ankle)throw Error('Missing source ankle '+side);
  model.traverse(mesh=>{
   if(!mesh.isSkinnedMesh)return;const {position:pos,skinWeight:w,skinIndex:ix}=mesh.geometry.attributes;if(!w||!ix)return;
   const bn=mesh.skeleton.bones.map(b=>boneKey(b.name)),relevant=new Set(['foot','calf','toe0'].map(n=>'bip01 '+letter+' '+n)),indices=[];
   for(let i=0;i<pos.count;i++){
    let best=0;for(let j=1;j<4;j++)if(w.getComponent(i,j)>w.getComponent(i,best))best=j;if(!relevant.has(bn[ix.getComponent(i,best)]))continue;
    mesh.getVertexPosition(i,v).applyMatrix4(mesh.matrixWorld);if(v.y<=ankle.y+.008)indices.push(i);
   }
   if(indices.length)sole[side].push({mesh,meshID:meshID++,indices});
  });
  if(sole[side].reduce((n,m)=>n+m.indices.length,0)<12)throw Error('Insufficient source shoe geometry '+side);
 }
 return sole;
}
// Actual deck boards have narrow open seams. Use each low source shoe
// vertex with a genuine rendered surface intersection, not a fake plane or
// nearest-gap guess. Every retained contact has its own ray evidence.
// Acceleration structure for *exact immutable rendered triangles*. A
// vertical triangle barycentric intersection has the identical y as a ray
// through the mesh; retain per-contact source, and independently raycast the
// selected lowest support point to ensure the fast path never invents ground.
function supportIndex(ground){
 const cells=new Map(),step=.10,vec=new T.Vector3();
 for(const root of ground){root.updateMatrixWorld(true);root.traverse(o=>{
  if(!o.isMesh)return;const p=o.geometry.attributes.position,idx=o.geometry.index,n=(idx?.count??p.count);
  for(let i=0;i<n;i+=3){const tri=[];
   for(let j=0;j<3;j++){vec.fromBufferAttribute(p,idx?idx.getX(i+j):i+j).applyMatrix4(o.matrixWorld);tri.push(vec.toArray());}
   const [a,b,c]=tri,ylo=Math.min(a[1],b[1],c[1]),yhi=Math.max(a[1],b[1],c[1]);if(yhi<-.015||ylo>.015)continue;
   const normalY=(b[2]-a[2])*(c[0]-a[0])-(b[0]-a[0])*(c[2]-a[2]);if(normalY<=1e-10)continue;
   const x0=Math.max(-1.2,Math.min(a[0],b[0],c[0])),x1=Math.min(1.2,Math.max(a[0],b[0],c[0])),z0=Math.max(-3.6,Math.min(a[2],b[2],c[2])),z1=Math.min(8.0,Math.max(a[2],b[2],c[2]));if(x1<x0||z1<z0)continue;
   const den=(b[2]-c[2])*(a[0]-c[0])+(c[0]-b[0])*(a[2]-c[2]);if(Math.abs(den)<1e-12)continue;
   const row={a,b,c,den,source:o.name};
   for(let x=Math.floor(x0/step);x<=Math.floor(x1/step);x++)for(let z=Math.floor(z0/step);z<=Math.floor(z1/step);z++){const k=x+','+z;const list=cells.get(k)||[];list.push(row);cells.set(k,list);}
  }
 });}
 return (x,z)=>{let found=null;for(const {a,b,c,den,source} of cells.get(Math.floor(x/step)+','+Math.floor(z/step))||[]){const u=((b[2]-c[2])*(x-c[0])+(c[0]-b[0])*(z-c[2]))/den,v=((c[2]-a[2])*(x-c[0])+(a[0]-c[0])*(z-c[2]))/den,w=1-u-v;if(Math.min(u,v,w)<-1e-9)continue;const y=u*a[1]+v*b[1]+w*c[1];if(Math.abs(y)>.015)continue;if(!found||y>found.y)found={y,source};}return found;};
}
function measureSoles(sole,ground,index,threshold=.009){
 const v=new T.Vector3(),ray=new T.Raycaster(new T.Vector3(),new T.Vector3(0,-1,0),0,4),result={};
 for(const [side,groups] of Object.entries(sole)){
  const points=[];let minY=Infinity;
  for(const {mesh,indices,meshID} of groups)for(const i of indices){mesh.getVertexPosition(i,v).applyMatrix4(mesh.matrixWorld);if(!finite(v.y))throw Error('Invalid deformed shoe vertex');minY=Math.min(minY,v.y);points.push([meshID+':'+i,v.x,v.y,v.z]);}
  let low=null,lowGap=Infinity,groundLow=null,source=null;const hits=[];
  // Face-normal tops within 15mm of the board/approach plane only. Never
  // count ditch bed, under-bridge logs, or a handrail as support.
  for(const [id,x,y,z] of points){if(y>minY+.035)continue;const h=index(x,z);
   if(!h)continue;const gap=y-h.y;hits.push({id,x,y,z,gap,groundY:h.y,object:h.source});
   if(gap<lowGap){lowGap=gap;low=new T.Vector3(x,y,z);groundLow=new T.Vector3(x,h.y,z);source=h.source;}
  }
  if(!low)throw Error('No real walkable board/approach surface under shoe '+side+' at lowest Y '+minY);
  ray.ray.origin.set(low.x,low.y+2,low.z);const actual=ray.intersectObjects(ground,true).find(r=>Math.abs(r.point.y)<.015);const rayError=actual?Math.abs(actual.point.y-groundLow.y):Infinity;if(rayError>1e-6||actual.object.name!==source)throw Error('Indexed support disagrees with actual visible ray '+JSON.stringify({source,rayError}));
  const contacts=lowGap>.014?[]:hits.filter(p=>p.gap<=threshold);
  result[side]={minGap:lowGap,minPoint:low.toArray(),groundPoint:groundLow.toArray(),samples:points.length,contacts,source,rayHits:hits.length,rayError};
 }
 return result;
}
function median(a){if(!a.length)return 0;const q=[...a].sort((x,y)=>x-y),m=q.length>>1;return q.length%2?q[m]:(q[m-1]+q[m])*.5}
function consecutive(prev,now){
 const out=[];
 if(!prev)return out;
 for(const side of ['left','right']){
  const old=new Map(prev[side].contacts.map(v=>[v.id,v]));
  for(const p of now[side].contacts){const a=old.get(p.id);if(a)out.push({side,id:p.id,dx:p.x-a.x,dz:p.z-a.z});}
 }
 return out;
}
export async function createBridgeWalk({scene,ground,pins,q,assetRoot='./assets/rocketbox/',diagnostic=false,stabilize=false}){
 if(!validWalkPlan(q,pins)||!Array.isArray(ground)||ground.length<2)throw Error('Unsupported exact walking plan');
 const source=pins.models[q.rocketbox_asset],animPin=pins.animations[source.sex],loader=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
 await MeshoptDecoder.ready;
 const [modelRaw,animRaw]=await Promise.all([exactBytes(assetRoot,source),exactBytes(assetRoot,animPin)]);
 const [gltf,anims]=await Promise.all([loader.parseAsync(modelRaw,assetRoot),loader.parseAsync(animRaw,assetRoot)]);
 if(gltf.animations.length||anims.animations.length!==25)throw Error('Unexpected exact source animation count');
 const model=gltf.scene;scene.add(model);model.updateMatrixWorld(true);
 const byKey=new Map(),bones=[];let tris=0,skinned=0;
 model.traverse(o=>{const k=boneKey(o.name);if(o.isBone){if(byKey.has(k))throw Error('Duplicate source bone');byKey.set(k,o);bones.push(o);}if(o.isMesh){o.castShadow=true;o.receiveShadow=true;o.frustumCulled=false;tris+=(o.geometry.index?.count||o.geometry.attributes.position.count)/3;if(o.isSkinnedMesh)skinned++;}});
 if(bones.length!==source.bones||tris!==source.triangles||skinned<2)throw Error('Unexpected actual model geometry');
 const baseHeight=new T.Box3().setFromObject(model,true).getSize(new T.Vector3()).y;if(baseHeight<1.5||baseHeight>1.95)throw Error('Unverified adult body size');
 const spec=pins.walkBySex[source.sex],clip=anims.animations.find(x=>x.name==='walk');if(!clip||Math.abs(clip.duration-spec.duration)>1e-5||clip.tracks.length!==spec.tracks)throw Error('Changed exact walking clip');
 const sourceBones=new Map();anims.scene.traverse(b=>{if(boneKey(b.name).startsWith('bip01 '))sourceBones.set(boneKey(b.name),b);});
 const pelvis=byKey.get('bip01 pelvis'),srcPelvis=sourceBones.get('bip01 pelvis'),hipScale=pelvis.position.y/srcPelvis?.position.y;if(!finite(hipScale)||hipScale<.9||hipScale>1.1)throw Error('Biped reference mismatch');
 const bindPelvis=pelvis.position.clone();let rot=0,trans=0,maxRestAngle=0,maxSeamAngle=0,positionTrack;
 const trackData=clip.tracks.map(t=>{
  const dot=t.name.lastIndexOf('.'),k=boneKey(t.name.slice(0,dot)),prop=t.name.slice(dot+1),target=byKey.get(k),rest=sourceBones.get(k);
  if(!target||!rest)throw Error('Missing matched walking bone '+t.name);
  const delta=target.quaternion.angleTo(rest.quaternion);if(!finite(delta)||delta>.025)throw Error('Biped rest mismatch');maxRestAngle=Math.max(maxRestAngle,delta);
  const interpolant=t.createInterpolant(),entry={target,k,prop,interpolant};
  if(prop==='position'){if(k!=='bip01 pelvis'||t.values.length!==t.times.length*3)throw Error('Unexpected non-pelvis root translation');trans++;positionTrack=entry;}
  else if(prop==='quaternion'){rot++;const a=new T.Quaternion().fromArray(Array.from(interpolant.evaluate(0))),b=new T.Quaternion().fromArray(Array.from(interpolant.evaluate(clip.duration)));maxSeamAngle=Math.max(maxSeamAngle,a.angleTo(b));}
  else throw Error('Unsupported clip track');return entry;
 });
 if(trans!==1||rot!==spec.tracks-1||!positionTrack)throw Error('Incomplete exact walk track binding');
 const p0=new T.Vector3().fromArray(positionTrack.interpolant.evaluate(0)),p1=new T.Vector3().fromArray(positionTrack.interpolant.evaluate(clip.duration)),stride=p1.clone().sub(p0).multiplyScalar(hipScale);
 const speed=Math.hypot(stride.x,stride.z)/clip.duration;
 if(!finite(speed)||Math.abs(speed-spec.speed)>.015||stride.z<=0||Math.abs(stride.x)>.12||Math.abs(stride.y)>.07||maxSeamAngle>.8)throw Error('Unverified root-motion cycle '+JSON.stringify({speed,stride:stride.toArray(),maxSeamAngle}));
 const sole=collectSoles(model,byKey),index=supportIndex(ground);let tick=-1,last=null,previousSupport=null,corrX=0,corrZ=0;let contactAnchors=new Map();const allSlip=[],allContactDrift=[],summary={ticks:0,maxSwingGap:0,minGap:0,maxCorrection:0,maxRootHorizontalCorrection:0,maxSupportGap:0,contactFrames:{left:0,right:0},swingFrames:{left:0,right:0},doubleSupport:0,singleSupport:0,maxStep:0,maxSlip:0,maxContactDrift:0,commonContactSamples:0};
 const q0=[bindPelvis.x+(p0.x-srcPelvis.position.x)*hipScale,bindPelvis.y+(p0.y-srcPelvis.position.y)*hipScale,bindPelvis.z+(p0.z-srcPelvis.position.z)*hipScale];
 function fingerprint(){const v=[];for(const b of bones)for(const x of [...b.position.toArray(),...b.quaternion.toArray()]){if(!finite(x))throw Error('Invalid actual bone pose');v.push(Math.round(x*10000)||0)}for(const x of [...model.position.toArray(),...model.quaternion.toArray()])v.push(Math.round(x*10000)||0);return v;}
 function poseAt(frame){
  const cycles=Math.floor(frame/cycleFrames),phase=frame%cycleFrames/fps;
  for(const {target,prop,interpolant} of trackData){const v=interpolant.evaluate(phase);
   if(prop==='position')target.position.set(bindPelvis.x+(v[0]-srcPelvis.position.x)*hipScale,bindPelvis.y+(v[1]-srcPelvis.position.y)*hipScale,bindPelvis.z+(v[2]-srcPelvis.position.z)*hipScale);
   else target.quaternion.fromArray(v).normalize();
  }
  model.position.set(-q0[0]+cycles*stride.x+corrX,0,-2.4-q0[2]+cycles*stride.z+corrZ);model.updateMatrixWorld(true);
  const raw=measureSoles(sole,ground,index);let correction=-Math.min(raw.left.minGap,raw.right.minGap);
  model.position.y=correction;model.updateMatrixWorld(true);
  let grounded=measureSoles(sole,ground,index),deltas=consecutive(previousSupport,grounded),stepCorr=[0,0];
  // Optional bounded, actual common contact sole vertex guidance. This is
  // horizontal root translation only; never infer a full-body physics solver.
  if(stabilize&&deltas.length>=3){
   const dx=median(deltas.map(v=>v.dx)),dz=median(deltas.map(v=>v.dz));
   const len=Math.hypot(dx,dz),factor=len>.014?.014/len:1;
   stepCorr=[-dx*factor,-dz*factor];corrX+=stepCorr[0];corrZ+=stepCorr[1];model.position.x+=stepCorr[0];model.position.z+=stepCorr[1];model.updateMatrixWorld(true);
   grounded=measureSoles(sole,ground,index);
   // Horizontal median changed the actual board sampled beneath the sole.
   // Re-ground the already shifted root against actual mesh, never relax
   // the flat-route existing 2mm penetration gate.
   const yAdjust=-Math.min(grounded.left.minGap,grounded.right.minGap);
   correction+=yAdjust;model.position.y+=yAdjust;model.updateMatrixWorld(true);
   grounded=measureSoles(sole,ground,index);deltas=consecutive(previousSupport,grounded);
  }
  const hip=pelvis.getWorldPosition(new T.Vector3()).toArray(),pose=fingerprint(),contact={};
  for(const [s,v] of Object.entries(grounded)){
   const gp=v.minGap,planted=v.contacts.length>0;
   contact[s]={phase:planted?'contact':'swing',minGap:gp,minPoint:v.minPoint,groundPoint:v.groundPoint,samples:v.samples,contactVertices:v.contacts.length,source:v.source,rayHits:v.rayHits,rayError:v.rayError};
   if(planted)summary.contactFrames[s]++;else summary.swingFrames[s]++;
   summary.maxSwingGap=Math.max(summary.maxSwingGap,gp);summary.minGap=Math.min(summary.minGap,gp);
  }
  const anchors=new Map();let contactDrift=0;
  for(const side of ['left','right'])for(const p of grounded[side].contacts){
   const key=side+':'+p.id,anchor=contactAnchors.get(key)||[p.x,p.z],d=Math.hypot(p.x-anchor[0],p.z-anchor[1]);
   anchors.set(key,anchor);contactDrift=Math.max(contactDrift,d);allContactDrift.push(d);
  }
  contactAnchors=anchors;summary.maxContactDrift=Math.max(summary.maxContactDrift,contactDrift);
  const supportCount=Number(contact.left.phase==='contact')+Number(contact.right.phase==='contact');
  if(supportCount===1)summary.singleSupport++;else if(supportCount===2)summary.doubleSupport++;
  else throw Error('No actual supporting sole during walk');
  summary.maxSupportGap=Math.max(summary.maxSupportGap,Math.min(grounded.left.minGap,grounded.right.minGap));
  const slip=deltas.map(d=>Math.hypot(d.dx,d.dz)),maxSlip=Math.max(0,...slip);
  allSlip.push(...slip);summary.maxSlip=Math.max(summary.maxSlip,maxSlip);summary.commonContactSamples+=slip.length;
  if(!finite(correction)||Math.abs(correction)>.04||Math.min(contact.left.minGap,contact.right.minGap)<-.002||Math.min(contact.left.minGap,contact.right.minGap)>.002||Math.max(contact.left.minGap,contact.right.minGap)>.13)throw Error('Actual walking shoe support failed '+JSON.stringify({frame,correction,contact}));
  const step=last?Math.hypot(hip[0]-last.hip[0],hip[2]-last.hip[2]):0;
  summary.maxStep=Math.max(summary.maxStep,step);summary.maxCorrection=Math.max(summary.maxCorrection,Math.abs(correction));summary.maxRootHorizontalCorrection=Math.max(summary.maxRootHorizontalCorrection,Math.hypot(corrX,corrZ));summary.ticks++;
  if(step>.075||maxSlip>.022||contactDrift>.055||Math.abs(hip[0])>.9||hip[2]>7.3||hip[2]<-3.3||Math.hypot(corrX,corrZ)>.45)throw Error('Walk exceeded audited trail corridor');
  previousSupport=grounded;
  last={frame,phase,cycles,hip,position:model.position.toArray(),contact,correction,stepCorrection:stepCorr,totalHorizontalCorrection:[corrX,corrZ],supportCount,slipSamples:slip.length,slipMax:maxSlip,slipMedian:median(slip),contactDrift,step,pose,summary:{...summary,contactFrames:{...summary.contactFrames},swingFrames:{...summary.swingFrames}}};
  return last;
 }
 const at=frame=>{if(!Number.isInteger(frame)||frame<tick||frame>=q.rocketbox_frames)throw Error('Invalid immutable walking tick');while(tick<frame){tick++;poseAt(tick);}return last;};
 const audit=()=>{const slips=[...allSlip].sort((a,b)=>a-b),drifts=[...allContactDrift].sort((a,b)=>a-b);return{...summary,contactDriftP95:drifts.length?drifts[Math.floor((drifts.length-1)*.95)]:null,slipP95:slips.length?slips[Math.floor((slips.length-1)*.95)]:null,slipMean:slips.length?slips.reduce((a,b)=>a+b,0)/slips.length:null,hip:last?.hip,stabilize};};
 return {id:q.actor_profile.id,model,modelSha256:source.sha256,animSha256:animPin.sha256,at,audit,stats:{triangles:tris,bones:bones.length,skinned,baseHeight,cycleFrames,clipDuration:clip.duration,matches:clip.tracks.length,rotMatches:rot,maxRestAngle,maxSeamAngle,stride:stride.toArray(),speed,soleSamples:Object.fromEntries(Object.entries(sole).map(([k,v])=>[k,v.reduce((s,x)=>s+x.indices.length,0)]))}};
}
