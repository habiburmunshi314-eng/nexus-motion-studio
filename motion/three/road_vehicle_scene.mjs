/** Bounded original dry daylight civilian paved road. No driver, source audio or game.
 * True four-wheel physical state from Cannon; actual wheel meshes independently measured. */
import * as T from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
import * as C from './vendor/node_modules/cannon-es/dist/cannon-es.js';
import {createLandscape} from './landscape.mjs';
import {createTevyForest} from './tevy_tree_kit.mjs';
import {createVehicleSimulation} from './vehicle.mjs';
import {parseGLBMetadata,metadataWheelBinding} from './vehicle_metadata.mjs';
import {roadMaterial} from './road_surface.mjs';
import {roadCorridor,createRoadExtension,terrainGridHeight} from './road_extension.mjs';
import {applyDistantMaterial} from './far_material.mjs';
const params=new URLSearchParams(location.search),seed=Number(params.get('seed')||671492),mode=params.get('mode')||'brake';
if(!['drive','brake'].includes(mode))throw Error('Invalid road motion mode');
if(!Number.isInteger(seed)||seed<0||seed>0xffffffff)throw Error('Invalid seed');
const renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true,powerPreference:'high-performance'});
renderer.setSize(innerWidth,innerHeight);renderer.setPixelRatio(1);renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.06;renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap;document.body.appendChild(renderer.domElement);
const scene=new T.Scene(),camera=new T.PerspectiveCamera(49,innerWidth/innerHeight,.07,1400);
const world=await createLandscape({scene,THREE:T,dependency:{},seed,biome:'mountain',light:'day',assetRoot:'./assets/',quality:'preview',wrap:true,trailHalfWidth:4.7,site:{x:0,z:-25,hx:5.2,hz:49,margin:4,y:0,visualCorridor:roadCorridor},distantMaterialFactory:applyDistantMaterial,forestKit:o=>createTevyForest({...o,renderer})});
const road=new T.Mesh(new T.PlaneGeometry(8.8,98,1,84).rotateX(-Math.PI/2),roadMaterial(T,8.8));road.position.set(0,.012,-25);road.receiveShadow=true;scene.add(road);
const extensions=[createRoadExtension(T,world.terrainMeshes,24,1,roadMaterial(T,8.8,true)),createRoadExtension(T,world.terrainMeshes,-74,-1,roadMaterial(T,8.8,true))];scene.add(...extensions);
const pmrem=new T.PMREMGenerator(renderer);scene.environment=pmrem.fromScene(new RoomEnvironment(),.08).texture;scene.environmentIntensity=.6;
const sun=scene.children.find(o=>o.isDirectionalLight);sun.position.set(-20,38,22);sun.target.position.set(0,0,-13);sun.shadow.mapSize.set(1024,1024);Object.assign(sun.shadow.camera,{left:-20,right:20,top:20,bottom:-20,near:1,far:90});sun.shadow.normalBias=.018;
const record=await fetch('./assets/road/evsedan24.json').then(r=>{if(!r.ok)throw Error('Missing immutable car record');return r.json()});
const source=await fetch('./assets/road/evsedan24.glb').then(r=>{if(!r.ok)throw Error('Missing audited car');return r.arrayBuffer()});
const sha=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',source)),x=>x.toString(16).padStart(2,'0')).join('');
if(sha!==record.sha256||!['0f8b30a486b6885db3a75877b82201471c5306be255e1a7484456ccc5165293b','92d5e1b8768f5c36b2d72daf867ca59656b71b9cce8e8b1aedf6f8c5ec877a7e'].includes(sha))throw Error('Changed vehicle bytes');
const metadata=parseGLBMetadata(source);
const {scene:model}=await new GLTFLoader().parseAsync(source,'./assets/road/');
// The exact source glass uses full-scene transmission, which doubles CPU
// rendering. A tinted reflective alpha window retains visible seats and
// reduces pipeline cost; only this one identified material is changed.
const sourceGlass=new Set();model.traverse(o=>{if(o.isMesh&&o.material?.name==='evsedan.glass'){sourceGlass.add(o.material);}});
if(sourceGlass.size!==1)throw Error('Expected audited sedan glass material');
for(const m of sourceGlass){if(m.transmission!==1)throw Error('Unexpected source glass');m.transmission=0;m.transparent=true;m.opacity=.38;m.depthWrite=false;m.roughness=.18;m.color.setHex(0x526c76);m.envMapIntensity=.85;m.needsUpdate=true;}

const carSpace=new T.Group();carSpace.rotation.y=Math.PI/2;carSpace.position.set(-2.05,0,9);scene.add(carSpace);
// Bind while the parent transform is identity: authored hub coordinates remain exact.
carSpace.rotation.y=0;carSpace.position.set(0,0,0);carSpace.updateMatrixWorld(true);
const binding=metadataWheelBinding({T,scene:carSpace,model,metadata});model.traverse(o=>{if(o.isMesh&&o.material?.name==='evsedan.glass')o.castShadow=false;});
const sim=createVehicleSimulation({CANNON:C,heightAt:()=>.012,seed,config:binding.config});
carSpace.rotation.y=Math.PI/2;carSpace.position.set(-2.05,0,9);scene.updateMatrixWorld(true);
const ray=new T.Raycaster(new T.Vector3(),new T.Vector3(0,-1,0));const point=new T.Vector3();
function checkRoad(x,z){ray.ray.origin.set(x,5,z);const hit=ray.intersectObject(road,false)[0];if(!hit||Math.abs(hit.point.y-.012)>1e-5)throw Error('Rendered road and collider differ');return hit.point.y;}
const continuationProbes=[];for(const ext of extensions){const a=ext.geometry.attributes.position;for(const r of [10,35,65,95,130]){const j=r*9+4,x=a.getX(j),z=a.getZ(j);ray.ray.origin.set(x,1000,z);const ground=ray.intersectObjects(world.terrainMeshes,false)[0];if(!ground||Math.abs(ground.point.y-terrainGridHeight(world.terrainMeshes,x,z))>.002)throw Error('Road extension terrain grid mismatch');continuationProbes.push(Math.abs(ground.point.y-a.getY(j)));}}
const probes=[];for(const x of [-4,-2,0,2,4])for(const z of [-40,-25,-10,0,10])probes.push(checkRoad(x,z));
let last=-1,lastState;
const evidence=[];
function advance(n){
 if(!Number.isInteger(n)||n<last||n>150)throw Error('Invalid fixed frame');
 for(let i=last+1;i<=n;i++){
  const st=sim.renderFrame(i,{throttle:mode==='drive'||i<100?.53:0,steer:0,brake:mode==='brake'&&i>110?.6:0});
  if(st.contacts!==4||Math.abs(st.position[2])>.1||st.wheels.some(w=>Math.abs(w.terrainGap)>.025))throw Error('Physical road contact failed '+JSON.stringify(st));
  if(i===90&&st.speed<1.5)throw Error('Car did not accelerate');
  if(mode==='brake'&&i===150&&st.speed>.25)throw Error('Car did not brake');
  evidence.push({frame:i,position:st.position,speed:st.speed,contacts:st.contacts,wheels:st.wheels});
  lastState=st;last=i;
 }
 return lastState;
}
window.frame=(n,view=0)=>{
 const st=advance(n);binding.update(st);scene.updateMatrixWorld(true);
 const wheels=binding.groups.map((g,j)=>{
  let min=Infinity,count=0;
  g.spin.traverse(o=>{if(!o.isMesh)return;const a=o.geometry.attributes.position;for(let k=0;k<a.count;k++){point.fromBufferAttribute(a,k).applyMatrix4(o.matrixWorld);min=Math.min(min,point.y-.012);count++;}});
  if(count<16||!Number.isFinite(min)||Math.abs(min)>.035)throw Error('Actual wheel visual ground mismatch '+JSON.stringify({j,min,count}));
  const pos=g.spin.getWorldPosition(new T.Vector3());checkRoad(pos.x,pos.z);
  return {id:j,minGap:min,samples:count,contact:st.wheels[j].contact,rotation:st.wheels[j].rotation,suspension:st.wheels[j].suspension};
 });
 const pos=binding.chassis.getWorldPosition(new T.Vector3()),offs=[[3.7,2.85,12.9],[-4.1,2.4,-12.8],[4.0,5.5,-13]][view];
 camera.position.copy(pos).add(new T.Vector3(...offs));camera.lookAt(pos.x,pos.y-.1,pos.z);sun.target.position.copy(pos);sun.position.copy(pos).add(new T.Vector3(-18,37,20));sun.target.updateMatrixWorld();
 world.update(camera,n/30);renderer.render(scene,camera);
 return {jpeg:renderer.domElement.toDataURL('image/jpeg',.95).split(',')[1],frame:n,seed,sha,world:'paved-vehicle-v2-'+seed,actor:null,position:pos.toArray(),pos:{x:pos.x,y:pos.y,z:pos.z},speed:st.speed,contacts:st.contacts,wheels,triangles:renderer.info.render.triangles,roadProbes:probes.length,continuationProbes,view,counts:world.counts,physical:st};
};
window.motionEvidence=()=>evidence;
window.previousVehicleState=n=>advance(n);
window.setup=q=>{if(q.road_vehicle!=='evsedan24-v1'||q.road_vehicle_mode!==mode||mode!=='drive'||q.layout!==seed||q.actor_profile||q.crowd_count||q.wet||q.parked||q.location!=='mountain'||q.light!=='day')throw Error('Unverified planned vehicle');return {world:'paved-vehicle-v2-'+seed+'-'+q.road_vehicle_group,actor:null,vehicleSha:sha,vehicleSource:record.sourceCommit,roadProbes:probes.length,continuationProbes};};
window.drawFrame=(q,i,offset)=>{window.setup(q);const row=window.frame(i+offset,({push:0,arc:1,pull:2})[q.camera]??0);row.world='paved-vehicle-v2-'+seed+'-'+q.road_vehicle_group;return row;};
window.ready=true;
