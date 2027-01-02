import * as T from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {KTX2Loader} from 'three/addons/loaders/KTX2Loader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
import {createLandscape} from './landscape.mjs';
import {createTevyForest} from './bike_tree_kit_lab.mjs';
import {roadCorridor,createRoadExtension} from './road_extension.mjs';
import {applyDistantMaterial} from './far_material.mjs';
import {roadMaterial} from './road_surface.mjs';
const seed=Number(new URLSearchParams(location.search).get('seed')||671492),renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true,powerPreference:'high-performance'});renderer.setSize(innerWidth,innerHeight);renderer.setPixelRatio(1);renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.06;renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFShadowMap;document.body.appendChild(renderer.domElement);
const scene=new T.Scene(),camera=new T.PerspectiveCamera(45,innerWidth/innerHeight,.04,1600);
const world=await createLandscape({scene,THREE:T,dependency:{},seed,biome:'mountain',light:'day',assetRoot:'./assets/',quality:'preview',wrap:true,trailHalfWidth:4.7,site:{x:0,z:-25,hx:5.2,hz:49,margin:4,y:-.012,visualCorridor:roadCorridor},distantMaterialFactory:applyDistantMaterial,forestKit:o=>createTevyForest({...o,renderer,gaitCameraCorridor:true})});
const sun=scene.children.find(o=>o.isDirectionalLight);Object.assign(sun.shadow.camera,{left:-12,right:12,top:12,bottom:-12,near:1,far:85});sun.shadow.normalBias=.012;
const pm=new T.PMREMGenerator(renderer);scene.environment=pm.fromScene(new RoomEnvironment(),.06).texture;scene.environmentIntensity=.55;
const ktx=new KTX2Loader().setTranscoderPath('./vendor/node_modules/three/examples/jsm/libs/basis/').detectSupport(renderer),loader=new GLTFLoader().setKTX2Loader(ktx).setMeshoptDecoder(MeshoptDecoder);await MeshoptDecoder.ready;
const expected={'cyclist':'e345ba216132d32217d099b6c4bbbdb2e8370d58a1c5bee38ee107facd80ebc5','road-bicycle':'8f8ce5470f74eb84fad9efacbdf1a9c78d17038d748333be5ba75f917ffddcd0','european-beech':'f52e44fc1de7bcd31c1eb6a2cdcd509e5fae18d7ab2162f89d1bdbe17eac5f00'};
async function asset(name){const b=await fetch('./assets/bicycle/'+name+'.glb').then(r=>r.arrayBuffer()),sha=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),x=>x.toString(16).padStart(2,'0')).join('');if(sha!==expected[name])throw Error('Wrong pinned model');return loader.parseAsync(b,'./assets/bicycle/');}
const [{scene:actor},{scene:bike}]=await Promise.all(['cyclist','road-bicycle'].map(asset));ktx.dispose();
const travel=new T.Group();scene.add(travel);travel.add(actor,bike);const AS=1.1,BS=.92;actor.scale.setScalar(AS);bike.scale.setScalar(BS);travel.updateMatrixWorld(true);
const B=n=>actor.getObjectByName(n),P=n=>bike.getObjectByName(n),vec=(x,y,z)=>new T.Vector3(x,y,z),pos=o=>o.getWorldPosition(new T.Vector3()),rot=o=>o.getWorldQuaternion(new T.Quaternion());
const rest=new Map();actor.traverse(o=>{if(o.isBone)rest.set(o,{p:o.position.clone(),q:o.quaternion.clone()});});
const restWorld=Object.fromEntries([...rest.keys()].map(o=>[o.name,rot(o)]));
let skinned;actor.traverse(o=>{if(o.isSkinnedMesh)skinned=o;if(o.isMesh){o.castShadow=true;o.receiveShadow=true;}});bike.traverse(o=>{if(o.isMesh){o.castShadow=true;o.receiveShadow=true;}});
const bp={};for(const n of ['cranks','pedal_L','pedal_R','wheel_F','wheel_R','handlebar'])bp[n]={o:P(n),q:P(n).quaternion.clone()};
function setW(o,q){const parent=rot(o.parent).invert();o.quaternion.copy(parent.multiply(q));o.updateMatrixWorld(true);}
function aim(o,child,v){const from=pos(child).sub(pos(o)).normalize(),to=v.clone().sub(pos(o)).normalize(),q=new T.Quaternion().setFromUnitVectors(from,to).multiply(rot(o));setW(o,q);}
function solve(a,b,c,target,bend){
 const A=pos(a),l1=A.distanceTo(pos(b)),l2=pos(b).distanceTo(pos(c)),d=A.distanceTo(target),dir=target.clone().sub(A).normalize();
 if(d>l1+l2-.0001||d<Math.abs(l1-l2)+.0001)throw Error('Unreachable '+a.name+' '+d+' vs '+(l1+l2));
 let pole=bend.clone().sub(dir.clone().multiplyScalar(bend.dot(dir))).normalize(),along=(l1*l1-l2*l2+d*d)/(2*d),h=Math.sqrt(Math.max(0,l1*l1-along*along)),joint=A.clone().addScaledVector(dir,along).addScaledVector(pole,h);
 aim(a,b,joint);aim(b,c,target);return {gap:pos(c).distanceTo(target),len:[l1,l2],joint:pos(b).toArray()};
}
const X=vec(1,0,0),Y=vec(0,1,0),Z=vec(0,0,1);
const road=new T.Mesh(new T.PlaneGeometry(8.8,98,1,84).rotateX(-Math.PI/2),roadMaterial(T,8.8));road.position.set(0,0,-25);road.receiveShadow=true;scene.add(road);
const extensions=[createRoadExtension(T,world.terrainMeshes,24,1,roadMaterial(T,8.8,true)),createRoadExtension(T,world.terrainMeshes,-74,-1,roadMaterial(T,8.8,true))];
for(const ext of extensions){const a=ext.geometry.attributes.position;for(let i=0;i<9;i++)a.setY(i,0);a.needsUpdate=true;ext.geometry.computeVertexNormals();scene.add(ext);}
const actualRoadRay=new T.Raycaster(vec(0,4,0),vec(0,-1,0));
function roadProbe(x,z){actualRoadRay.ray.origin.set(x,4,z);const hit=actualRoadRay.intersectObject(road,false)[0];if(!hit||Math.abs(hit.point.y)>1e-7)throw Error('Road plane mismatch');return hit.point.y;}
function footWorldQ(side){return restWorld['foot_'+side].clone();}
function handWorldQ(side){let x=vec(0,side==='L'?-1:1,0),z=x.clone().cross(Z);return new T.Quaternion().setFromRotationMatrix(new T.Matrix4().makeBasis(x,Z,z));}
scene.updateMatrixWorld(true);
// Identify actual skin vertices on forefoot, palm, shorts seat in the bind pose.
const skinA=skinned.geometry.attributes.position,skinI=skinned.geometry.attributes.skinIndex,skinW=skinned.geometry.attributes.skinWeight,samples={};
skinned.skeleton.update();skinned.updateMatrixWorld(true);
for(const [side,sign] of [['L',1],['R',-1]]){
 const fi=skinned.skeleton.bones.indexOf(B('foot_'+side)),ti=skinned.skeleton.bones.indexOf(B('toe_'+side)),hi=skinned.skeleton.bones.indexOf(B('hand_'+side));
 const f0=pos(B('foot_'+side)),hand=B('hand_'+side),inv=hand.matrixWorld.clone().invert();let sole=[],palm=[];
 for(let i=0;i<skinA.count;i++){
  const idx=[skinI.getX(i),skinI.getY(i),skinI.getZ(i),skinI.getW(i)],ww=[skinW.getX(i),skinW.getY(i),skinW.getZ(i),skinW.getW(i)],foot=ww.reduce((a,w,j)=>a+((idx[j]===fi||idx[j]===ti)?w:0),0),wHand=ww.reduce((a,w,j)=>a+(idx[j]===hi?w:0),0);
  if(foot>.65||wHand>.65){const v=skinned.getVertexPosition(i,vec(0,0,0)).applyMatrix4(skinned.matrixWorld);
   if(foot>.65&&v.y<.020*AS&&v.z-f0.z>.045*AS&&v.z-f0.z<.155*AS)sole.push(i);
   if(wHand>.65){const h=v.clone().applyMatrix4(inv);if(h.y>.025&&h.y<.088)palm.push(i);}
  }
 }
 if(sole.length<10||palm.length<10)throw Error('Missing actual sole/palm skin samples '+side+' '+sole.length+' '+palm.length);samples[side]={sole,palm};
}
const seatSamples=[];for(let i=0;i<skinA.count;i++){const idx=[skinI.getX(i),skinI.getY(i),skinI.getZ(i),skinI.getW(i)],ww=[skinW.getX(i),skinW.getY(i),skinW.getZ(i),skinW.getW(i)],hips=ww.reduce((a,w,j)=>a+(skinned.skeleton.bones[idx[j]]?.name==='hips'?w:0),0);if(hips>.45)seatSamples.push(i);}
const point=i=>skinned.getVertexPosition(i,vec(0,0,0)).applyMatrix4(skinned.matrixWorld);
const actual=[],speed=4.8,ratio=2.8,wheelRadius=.336*BS;
function apply(n){
 const t=n/60,dist=speed*t,wh=dist/wheelRadius,cr=wh/ratio;travel.position.set(1.7,0,dist-9);travel.updateMatrixWorld(true);
 for(const [o,r] of rest){o.position.copy(r.p);o.quaternion.copy(r.q);}actor.position.set(0,0,0);actor.updateMatrixWorld(true);
 B('hips').position.set(0,.916/AS,-.19/AS);B('hips').quaternion.copy(new T.Quaternion().setFromAxisAngle(X,.62));B('spine').quaternion.multiply(new T.Quaternion().setFromAxisAngle(X,.17));actor.updateMatrixWorld(true);setW(B('head'),restWorld.head);
 for(const n of ['wheel_F','wheel_R'])bp[n].o.quaternion.copy(bp[n].q).multiply(new T.Quaternion().setFromAxisAngle(X,wh));
 bp.cranks.o.quaternion.copy(bp.cranks.q).multiply(new T.Quaternion().setFromAxisAngle(X,cr));for(const n of ['pedal_L','pedal_R'])bp[n].o.quaternion.copy(bp[n].q).multiply(new T.Quaternion().setFromAxisAngle(X,-cr));bike.updateMatrixWorld(true);
 const pedals={},hands={};
 for(const [side,sign] of [['L',1],['R',-1]]){
  const ped=P('pedal_'+side),pedal=ped.localToWorld(vec(sign*.04,.014,0)),target=pedal.clone().add(vec(-sign*.014*AS,.0768*AS,-.082*AS));
  const r=solve(B('thigh_'+side),B('calf_'+side),B('foot_'+side),target,vec(sign*.14,.03,1));setW(B('foot_'+side),footWorldQ(side));pedals[side]={...r,pedal:pedal.toArray(),ankle:pos(B('foot_'+side)).toArray(),target:target.toArray(),footQ:rot(B('foot_'+side)).toArray(),pedalQ:rot(ped).toArray()};
  const grip=travel.localToWorld(vec(sign*.207*BS,.923*BS,.536*BS)),handQ=handWorldQ(side),wrist=grip.clone().sub(vec(0,.019*AS,.062*AS));
  const a=solve(B('upperarm_'+side),B('forearm_'+side),B('hand_'+side),wrist,vec(sign*.24,-1,-.10));setW(B('hand_'+side),handQ);for(const f of ['index','middle','ring','pinky'])for(let i=1;i<=3;i++){const bone=B(f+'_0'+i+'_'+side);if(bone)bone.quaternion.multiply(new T.Quaternion().setFromAxisAngle(X,-(i===1?.44:.58)));}hands[side]={...a,grip:grip.toArray(),wrist:pos(B('hand_'+side)).toArray(),target:wrist.toArray()};
 }
 travel.updateMatrixWorld(true);skinned.skeleton.update();
 for(const side of ['L','R']){
  const ped=vec(...pedals[side].pedal),grip=vec(...hands[side].grip);
  const sole=samples[side].sole.map(i=>point(i)),palm=samples[side].palm.map(i=>point(i));
  // Real skinned sole points within the physical tread platform footprint.
  const nearSole=sole.filter(v=>Math.abs(v.x-ped.x)<.052&&Math.abs(v.z-ped.z)<.048);
  pedals[side].soleSamples=nearSole.length;pedals[side].soleGap=nearSole.length?Math.min(...nearSole.map(v=>v.y-ped.y)):null;
  hands[side].palmSamples=palm.length;hands[side].palmDistance=Math.min(...palm.map(v=>v.distanceTo(grip)));
 }
 const seatPoint=travel.localToWorld(vec(0,.944*BS,-.183*BS)),seatNear=seatSamples.map(i=>point(i)).filter(v=>Math.abs(v.x-seatPoint.x)<.073&&Math.abs(v.z-seatPoint.z)<.116);
 const seatGap=seatNear.length?Math.min(...seatNear.map(v=>v.y-seatPoint.y)):null;
 const wheelGap=[];for(const w of ['wheel_F_mesh','wheel_R_mesh']){const o=P(w),a=o.geometry.attributes.position;let min=Infinity;for(let i=0;i<a.count;i++){const v=vec(0,0,0).fromBufferAttribute(a,i).applyMatrix4(o.matrixWorld);min=Math.min(min,v.y);}const hub=pos(o);wheelGap.push(min-roadProbe(hub.x,hub.z));}
 const r={tick:n,t,dist,cr,wh,pedals,hands,hips:pos(B('hips')).toArray(),wheelGap,seatGap,seatSamples:seatNear.length,actorHeight:AS*1.688,bikeScale:BS,pose:{cranks:rot(P('cranks')).toArray(),wheel_F:rot(P('wheel_F')).toArray(),wheel_R:rot(P('wheel_R')).toArray()}};actual[n]=r;return r;
}
let tick=-1;const offsets=[[2.7,1.1,4.25],[-2.4,.85,3.7],[3.8,.95,.6],[-2.6,.8,-3.5],[2.7,2.45,-4.9]];
window.frame=(f,view=0)=>{for(let n=tick+1;n<=f*2;n++){apply(n);tick=n;}const r=actual[f*2],target=travel.position.clone().add(vec(0,1.07,0));camera.position.copy(target).add(vec(...offsets[view%5]));camera.lookAt(target);world.update(camera,f/30);sun.position.copy(target).add(vec(-9,18,12));sun.target.position.copy(target);sun.target.updateMatrixWorld(true);renderer.render(scene,camera);
 return {...r,seed,frame:f,view,triangles:renderer.info.render.triangles,landscape:world.counts,image:renderer.domElement.toDataURL('image/jpeg',.94).split(',')[1]};};
window.motionEvidence=()=>actual;
window.setup=q=>{if(q.bicycle_route!=='generic-female-cyclist-v1'||q.scene!=='road'||q.location!=='mountain'||q.light!=='day'||q.action!=='default'||q.actor_profile||q.crowd_count!==0||q.wet||q.parked||q.layout!==seed||!Number.isInteger(q.bicycle_group)||q.bicycle_group<0||!Number.isInteger(q.frames)||q.frames<1||q.frames>151||!['push','arc','pull'].includes(q.camera))throw Error('Unsupported standalone generic cyclist route');return {actor:null,rider_source:'tevy-cyclist-v1-lod0',world:'generic-female-cyclist-v1-'+seed+'-'+q.bicycle_group,seed,sourceShas:expected,sourceTriangles:{cyclist:28000,'road-bicycle':57900,'european-beech':5708},riderHeight:AS*1.688,bikeScale:BS,forestManifestSHA:'9efe74b541dc68232b029e750013d83c7160960683712d536103670c41c89525',landscape:world.counts};};
window.previousBikeState=n=>{if(!Number.isInteger(n)||n<0||n>150||n*2<tick)throw Error('Invalid previous bike state');for(let k=tick+1;k<=n*2;k++){apply(k);tick=k;}return actual[n*2];};
window.drawFrame=(q,i,offset)=>{const meta=window.setup(q),n=i+offset,r=window.frame(n,({push:0,arc:1,pull:3})[q.camera]);const {image,...row}=r;return {...row,jpeg:image,world:meta.world,actor:null,rider_source:meta.rider_source,sourceShas:expected,forestManifestSHA:meta.forestManifestSHA,pos:{x:1.7,y:0,z:r.dist-9},stepEvidence:actual.slice(n===0?0:2*n-1,2*n+1)};};
window.ready=true;

