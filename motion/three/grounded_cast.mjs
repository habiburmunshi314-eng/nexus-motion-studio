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
export function measureSoles({sole,controller,world,T,verifyRaycast=false}){
 const ray=new T.Raycaster(new T.Vector3(),new T.Vector3(0,-1,0)),out={},hit={point:new T.Vector3(),normal:new T.Vector3(),distance:0};
 for(const side of ['left','right']){
  let candidates=[];
  for(const {mesh,indices} of sole[side])for(const idx of indices){
   const p=mesh.getVertexPosition(idx,new T.Vector3()).applyMatrix4(mesh.matrixWorld);
   const approx=p.y-world.heightAt(p.x,p.z);
   // Keep the most likely ground contact points, then raycast against rendered mesh.
   if(candidates.length<12||approx<candidates.at(-1).approx){candidates.push({p,approx});candidates.sort((a,b)=>a.approx-b.approx);if(candidates.length>12)candidates.pop();}
  }
  let min=Infinity,max=-Infinity;
  for(const {p} of candidates){
   ray.ray.origin.set(p.x,p.y+2,p.z);
   let y;
   if(world.groundDetector){
    if(!world.groundDetector.castDown(ray.ray.origin,4,hit))throw Error('Rendered sole left ground mesh');
    y=hit.point.y;
    if(verifyRaycast){const exact=ray.intersectObjects(world.walkMeshes,false)[0];if(!exact||Math.abs(exact.point.y-y)>1e-5)throw Error('Accelerated mesh floor disagrees with independent exact raycast');}
   }else{const exact=ray.intersectObjects(world.walkMeshes,false)[0];if(!exact)throw Error('Rendered sole left ground mesh');y=exact.point.y;}
   const d=p.y-y;min=Math.min(min,d);max=Math.max(max,d);
  }
  out[side]={phase:controller.human.footPhase(side),minGap:min,maxSampleGap:max,samples:candidates.length};
 }
 return out;
}
export async function createGroundedCast({scene,world,profile,modelRecord,T,dependency,GLTFLoader,assetRoot='./vendor/ara-human/profile_tests/',walk=true,route=null,gait='walk',gaitTrack=null}){
 if(!['walk','run'].includes(gait)||gait==='run'&&!walk)throw Error('Unsupported locomotion gait');
 if(gaitTrack!==null){if(!walk||!Array.isArray(gaitTrack)||!gaitTrack.length||gaitTrack[0]?.start!==0||gaitTrack.at(-1)?.end>240||!gaitTrack.some(a=>a.gait==='run')||gaitTrack.some((a,i)=>!Number.isInteger(a.start)||!Number.isInteger(a.end)||a.end<=a.start||!['walk','run'].includes(a.gait)||(i>0&&a.start!==gaitTrack[i-1].end)))throw Error('Invalid immutable gait track');}
 const runCapable=gait==='run'||gaitTrack!==null;const gaitAt=n=>gaitTrack?.find(a=>a.start<=n&&n<a.end)?.gait??(gaitTrack?gaitTrack.at(-1).gait:gait);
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
 const z0=route?.startZ??(runCapable?12:7),lane=route?.laneOffset??0,dir=route?Math.sign(route.endZ-route.startZ):-1,x0=world.trail(z0)+lane;if(route&&(![-1,1].includes(dir)||!Number.isFinite(lane)||!Number.isFinite(z0)||Math.abs(lane)+.55>world.trailHalfWidth))throw Error('Invalid bounded walking route');model.position.set(x0,world.heightAt(x0,z0),z0);model.rotation.y=dir<0?Math.PI:0;model.updateMatrixWorld(true);scene.updateMatrixWorld(true);
 world.groundDetector??=new dependency.StaticGroundDetector(world.walkMeshes);
 const ctrl=createGroundedActor({model,mapping:unprefix(dependency.mixamoMapping),terrain:world.walkMeshes,dependency,groundDetector:world.groundDetector,fps:30,config:runCapable?{walkSpeed:1.30,jogSpeed:2.60,runSpeed:3.80}:route?{walkSpeed:route.walkSpeed,...(route.stepLength?{stepLength:route.stepLength,stepFrequency:route.stepFrequency,walkLandingLead:.60}: {})}: {walkSpeed:.93,stepLength:.50,stepFrequency:1.85,walkLandingLead:.60}});
 ctrl.renderFrame(15);
 let nextZ=route?.endZ??(z0-(runCapable?14:6)),frame=-1,visualRest=null,corrections=[],lastSoles=null;
 const chains=Object.fromEntries(['left','right'].map(side=>{const k=side[0].toUpperCase()+side.slice(1);return [side,['UpLeg','Leg','Foot'].map(n=>model.getObjectByName(k+n))]}));
 const solver=walk?new dependency.TwoBoneIK():null;
 // The controller uses an ankle estimate. Some real shoe shapes extend
 // differently on slopes. Correct the actual visible planted mesh with a
 // bounded two-bone IK pass, preserving limb lengths and ankle orientation.
 // Restore the simulation pose before advancing the controller clock.
 const restore=()=>{if(visualRest){for(const [bone,q] of visualRest)bone.quaternion.copy(q);model.updateMatrixWorld(true);visualRest=null;}};
 const sample=()=>measureSoles({sole,controller:ctrl,world,T,verifyRaycast:frame===0});
 const correct=()=>{
  let report=sample();if(!solver||visualRest)return report;corrections=[];
  for(let pass=0;pass<2;pass++){
   let changed=false;
   for(const [side,value] of Object.entries(report)){
    const gap=value.minGap;if(Math.abs(gap)<.009||(value.phase!=='PLANTED'&&!(runCapable&&gap<-.009)))continue;
    if(Math.abs(gap)>.075)throw Error('Actual shoe requires unsupported large IK correction: '+JSON.stringify({id:profile.id,frame,side,gap,position:ctrl.human.position.toArray()}));
    if(!visualRest)visualRest=Object.values(chains).flat().map(b=>[b,b.quaternion.clone()]);
    const [rootBone,middleBone,endBone]=chains[side];
    const target=endBone.getWorldPosition(new T.Vector3());target.y-=gap;
    const poleTarget=middleBone.getWorldPosition(new T.Vector3());
    const result=solver.solve({rootBone,middleBone,endBone,target,poleTarget,preserveEndRotation:true});
    if(!Number.isFinite(result.error)||result.error>.045)throw Error('Visible planted ankle target unreachable');
    corrections.push({side,pass,beforeGap:gap,ikError:result.error,reachable:result.reachable});
    model.updateMatrixWorld(true);changed=true;
   }
   if(!changed)break;report=sample();
  }
  return report;
 };
 const target=()=>ctrl.moveTo(new T.Vector3(world.trail(nextZ)+lane,world.heightAt(world.trail(nextZ)+lane,nextZ),nextZ));
 const commandGait=(mode)=>{const p=ctrl.human.position,zGoal=p.z+dir*Math.min(4,Math.abs(nextZ-p.z)),xGoal=world.trail(zGoal)+lane,heading=Math.atan2(xGoal-p.x,zGoal-p.z)-(dir<0?Math.PI:0);ctrl.human.targetHeading=Math.atan2(Math.sin(heading),Math.cos(heading));ctrl.human.targetSpeed=Math.abs(nextZ-p.z)>2?(mode==='run'?3.6:1.25):0;};
 const startDelay=route?.startDelay??0;
 if(walk&&startDelay===0&&!runCapable)target();
 const at=(n,{measure=true}={})=>{
  if(!Number.isInteger(n)||n<frame||n>9000)throw RangeError('Non-monotonic or invalid actor frame');
  // The visual IK pass updates skeleton matrices that the next controller
  // step observes. Every fixed tick must run the same correction/restoration
  // sequence, even when a shard seeks directly to a later frame.
  while(frame<n){
   restore();corrections=[];frame++;
   if(walk&&startDelay>0&&frame===startDelay&&!runCapable)target();
   const p=ctrl.human.position;
   if(walk&&!route&&p.z<nextZ+(runCapable?3:.45)&&nextZ>-50){nextZ-=runCapable?14:6;if(!runCapable)target();}
   if(runCapable&&frame>=startDelay){if(Math.abs(p.x-world.trail(p.z)-lane)>.65)throw Error('Runner left verified trail corridor');commandGait(gaitAt(frame));}
   ctrl.renderFrame(frame+15);lastSoles=correct();
   for(const v of Object.values(lastSoles)){if(v.phase==='PLANTED'&&Math.abs(v.minGap)>(route ? .035 : .03))throw Error('Continuous actual planted sole gate: '+JSON.stringify({id:profile.id,frame,gap:v.minGap}));if(runCapable&&v.minGap<-.014)throw Error('Running shoe penetrated terrain: '+JSON.stringify({id:profile.id,frame,phase:v.phase,gap:v.minGap}));}
  }
  const p=ctrl.human.position,soles=measure?lastSoles:null;return{id:profile.id,modelSha256:digest,frame,position:{x:p.x,y:p.y,z:p.z},speed:ctrl.human.speed,contactCount:ctrl.contacts.length,sole:soles,corrections:measure?corrections.slice():[],...(runCapable?{gait:gaitAt(frame),trailOffset:Math.abs(p.x-world.trail(p.z)-lane)}:{})};
 };
 return {id:profile.id,model,calibration,modelSha256:digest,frame:at,dispose(){scene.remove(model);model.traverse(o=>{o.geometry?.dispose();for(const m of (Array.isArray(o.material)?o.material:[o.material]))if(m){for(const x of Object.values(m))if(x?.isTexture)x.dispose();m.dispose()}});}};
}
