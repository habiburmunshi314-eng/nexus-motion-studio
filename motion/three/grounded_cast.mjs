/** Reusable grounded actor for a verified adult CC0 story profile.
 * The model and terrain are actual geometry; no timeline-dependent recasting.
 * The real rendered sole samples are measured against the exact visible ground.
 */
import {calibrateAraToePivots} from './human_rig_calibration.mjs';
import {createGroundedActor} from './locomotion.mjs';
export function unprefix(v){if(typeof v==='string')return v.replace(/^mixamorig/,'');if(Array.isArray(v))return v.map(unprefix);if(v&&typeof v==='object')return Object.fromEntries(Object.entries(v).map(([k,val])=>[k,unprefix(val)]));return v;}
export function collectSoles(model,T){
 const sole={left:[],right:[]};
 for(const side of ['left','right']){
  const cap=side[0].toUpperCase()+side.slice(1),ankle=model.getObjectByName(cap+'Foot')?.getWorldPosition(new T.Vector3());
  if(!ankle)throw Error('Missing actor ankle');
  model.traverse(mesh=>{
   if(!mesh.isSkinnedMesh)return;const {position:pos,skinWeight:w,skinIndex:idx}=mesh.geometry.attributes;if(!w||!idx)return;
   const names=mesh.skeleton.bones.map(b=>b.name),relevant=new Set([cap+'Foot',cap+'Leg',cap+'ToeBase',cap+'Toe_End']),out=[];
   for(let i=0;i<pos.count;i++){let best=0;for(let j=1;j<4;j++)if(w.getComponent(i,j)>w.getComponent(i,best))best=j;if(!relevant.has(names[idx.getComponent(i,best)]))continue;
    const v=mesh.getVertexPosition(i,new T.Vector3()).applyMatrix4(mesh.matrixWorld);if(v.y<=ankle.y+.008)out.push(i);}
   if(out.length)sole[side].push({mesh,indices:out});
  });
  if(sole[side].reduce((n,x)=>n+x.indices.length,0)<8)throw Error('Insufficient shoe vertices');
 }
 return sole;
}
export function measureSoles({sole,controller,world,T}){
 const ray=new T.Raycaster(new T.Vector3(),new T.Vector3(0,-1,0)),out={};
 for(const side of ['left','right']){
  let candidates=[];
  for(const {mesh,indices} of sole[side])for(const idx of indices){
   const p=mesh.getVertexPosition(idx,new T.Vector3()).applyMatrix4(mesh.matrixWorld);
   const approx=p.y-world.heightAt(p.x,p.z);
   // Keep the most likely ground contact points, then raycast against rendered mesh.
   if(candidates.length<12||approx<candidates.at(-1).approx){candidates.push({p,approx});candidates.sort((a,b)=>a.approx-b.approx);if(candidates.length>12)candidates.pop();}
  }
  let min=Infinity,max=-Infinity;
  for(const {p} of candidates){ray.ray.origin.set(p.x,p.y+2,p.z);const hit=ray.intersectObjects(world.walkMeshes,false)[0];if(!hit)throw Error('Rendered sole left ground mesh');const d=p.y-hit.point.y;min=Math.min(min,d);max=Math.max(max,d);}
  out[side]={phase:controller.human.footPhase(side),minGap:min,maxSampleGap:max,samples:candidates.length};
 }
 return out;
}
export async function createGroundedCast({scene,world,profile,modelRecord,T,dependency,GLTFLoader,assetRoot='./vendor/ara-human/profile_tests/',walk=true,route=null}){
 if(!profile||profile.age<18||profile.wardrobe!=='modern_neutral'||!modelRecord||modelRecord.id!==profile.id||!world.walkMeshes?.length)throw TypeError('Unverified adult cast, terrain or profile');
 const url=assetRoot+profile.id+'.glb',response=await fetch(url);if(!response.ok)throw Error('Missing immutable GLB '+profile.id);
 const data=await response.arrayBuffer();const digest=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',data)),b=>b.toString(16).padStart(2,'0')).join('');
 if(digest!==modelRecord.sha256)throw Error('Changed actor byte identity');
 const gltf=await new GLTFLoader().parseAsync(data,assetRoot);if(gltf.animations.length)throw Error('Unexpected baked actions');
 const model=gltf.scene;scene.add(model);model.updateMatrixWorld(true);
 const calibration=calibrateAraToePivots(model,T),box=new T.Box3().setFromObject(model,true),height=box.max.y-box.min.y;
 if(!(height>.8&&height<2.5))throw Error('Invalid actor bounds');
 model.scale.setScalar(profile.height_m/height);model.updateMatrixWorld(true);
 const sole=collectSoles(model,T);
 model.traverse(o=>{if(o.isMesh){o.castShadow=true;o.receiveShadow=true;}});
 // Start on exact displayed terrain, facing the forward direction of the trail.
 const z0=route?.startZ??7,lane=route?.laneOffset??0,dir=route?Math.sign(route.endZ-route.startZ):-1,x0=world.trail(z0)+lane;if(route&&(![-1,1].includes(dir)||!Number.isFinite(lane)||!Number.isFinite(z0)||Math.abs(lane)+.55>world.trailHalfWidth))throw Error('Invalid bounded walking route');model.position.set(x0,world.heightAt(x0,z0),z0);model.rotation.y=dir<0?Math.PI:0;model.updateMatrixWorld(true);scene.updateMatrixWorld(true);
 const ctrl=createGroundedActor({model,mapping:unprefix(dependency.mixamoMapping),terrain:world.walkMeshes,dependency,fps:30,config:route?{walkSpeed:route.walkSpeed}: {}});
 ctrl.renderFrame(15);
 let nextZ=route?.endZ??(z0-6),frame=-1;const target=()=>ctrl.moveTo(new T.Vector3(world.trail(nextZ)+lane,world.heightAt(world.trail(nextZ)+lane,nextZ),nextZ));
 if(walk)target();
 const at=(n,{measure=true}={})=>{
  if(!Number.isInteger(n)||n<frame||n>9000)throw RangeError('Non-monotonic or invalid actor frame');
  while(frame<n){frame++;const p=ctrl.human.position;if(walk&&!route&&p.z<nextZ+.45&&nextZ>-50){nextZ-=6;target();}ctrl.renderFrame(frame+15);}
  const p=ctrl.human.position;return{id:profile.id,modelSha256:digest,frame,position:{x:p.x,y:p.y,z:p.z},speed:ctrl.human.speed,contactCount:ctrl.contacts.length,sole:measure?measureSoles({sole,controller:ctrl,world,T}):null};
 };
 return {id:profile.id,model,calibration,modelSha256:digest,frame:at,dispose(){scene.remove(model);model.traverse(o=>{o.geometry?.dispose();for(const m of (Array.isArray(o.material)?o.material:[o.material]))if(m){for(const x of Object.values(m))if(x?.isTexture)x.dispose();m.dispose()}});}};
}
