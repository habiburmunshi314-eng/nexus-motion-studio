/** Isolated fictional temperate historical tavern environment, CC0 exact model,
 * original landscaped terrain and cinematic camera. Not a named real site. */
import * as T from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {KTX2Loader} from 'three/addons/loaders/KTX2Loader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {createLandscape,random} from './landscape.mjs';
import {createTevyForest} from './tevy_tree_kit.mjs';
const renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true,powerPreference:'high-performance'});
renderer.setSize(innerWidth,innerHeight);renderer.setPixelRatio(1);renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=.95;renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap;document.body.append(renderer.domElement);
const scene=new T.Scene(),camera=new T.PerspectiveCamera(59,innerWidth/innerHeight,.1,1400);
const seed=Number(new URLSearchParams(location.search).get('seed')||29164322);
const site={x:13,z:-24,hx:9,hz:8,margin:3,y:1.1,spur:{ax:0,az:16,bx:13,bz:-17.9,width:1.45}};
function cameraClear(x,z){const ax=5,az=11,bx=13,bz=-18,dx=bx-ax,dz=bz-az,k=T.MathUtils.clamp(((x-ax)*dx+(z-az)*dz)/(dx*dx+dz*dz),0,1);return Math.hypot(x-ax-k*dx,z-az-k*dz)<7.5;}
const world=await createLandscape({scene,THREE:T,dependency:{},seed,biome:'forest',light:'twilight',assetRoot:'./assets/',quality:'preview',wrap:true,trailHalfWidth:1.8,site,forestKit:o=>{const places=o.places.filter(p=>!cameraClear(p.at[0],p.at[2])),r=random(seed^0x44319);
for(let i=0;i<700&&places.length<o.places.length+26;i++){const x=-30+r()*80,z=-38-r()*57;if(cameraClear(x,z)||o.excluded(x,z,4)||places.some(p=>Math.hypot(p.at[0]-x,p.at[2]-z)<4.85))continue;places.push({at:[x,o.heightAt(x,z),z],tree:i%2,scale:.65+r()*.38,turn:r()*6.28,tone:.9});}
return createTevyForest({...o,places,excluded:(x,z,b)=>o.excluded(x,z,b)||cameraClear(x,z),renderer});}});
const pin=await fetch('./historical_site_pin.json').then(r=>r.json());
const ktx=new KTX2Loader().setTranscoderPath('./vendor/node_modules/three/examples/jsm/libs/basis/').detectSupport(renderer),loader=new GLTFLoader().setKTX2Loader(ktx).setMeshoptDecoder(MeshoptDecoder);
const bytes=await fetch('./assets/tevy-building-candidates/'+pin.slug+'.glb').then(r=>r.arrayBuffer());
const sha=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),b=>b.toString(16).padStart(2,'0')).join('');
if(sha!==pin.sha256||pin.license!=='CC0-1.0'||bytes.byteLength!==pin.bytes)throw Error('Unverified building asset');
const mesh=(await loader.parseAsync(bytes,'')).scene;ktx.dispose();const box=new T.Box3().setFromObject(mesh,true),size=box.getSize(new T.Vector3()),center=box.getCenter(new T.Vector3());
mesh.position.set(site.x-center.x,site.y-box.min.y-.018,site.z-center.z);let triangles=0;mesh.traverse(o=>{if(o.isMesh){o.castShadow=true;o.receiveShadow=true;triangles+=(o.geometry.index?.count??o.geometry.attributes.position.count)/3;}});
if(triangles!==pin.triangles)throw Error('Unexpected building topology');scene.add(mesh);scene.updateMatrixWorld(true);
const actual=new T.Box3().setFromObject(mesh,true),ray=new T.Raycaster(new T.Vector3(),new T.Vector3(0,-1,0));
let min=Infinity,max=-Infinity;for(let i=0;i<9;i++)for(let j=0;j<9;j++){const x=T.MathUtils.lerp(actual.min.x,actual.max.x,i/8),z=T.MathUtils.lerp(actual.min.z,actual.max.z,j/8);ray.ray.origin.set(x,100,z);const h=ray.intersectObjects(world.terrainMeshes,false)[0]?.point.y;if(!Number.isFinite(h))throw Error('Site missed terrain');min=Math.min(min,h);max=Math.max(max,h);}
if(max-min>.02||Math.abs(actual.min.y-min)>.04)throw Error('Building footprint fails terrain plane check '+JSON.stringify({min,max,base:actual.min.y}));
const sun=scene.children.find(o=>o.isDirectionalLight);sun.position.set(-28,44,33);sun.target.position.set(12,0,-24);sun.shadow.mapSize.set(2048,2048);Object.assign(sun.shadow.camera,{left:-42,right:42,top:42,bottom:-42,near:1,far:125});sun.shadow.normalBias=.04;
window.meta={seed,slug:pin.slug,sha,triangles,size:size.toArray(),footprintPoints:81,terrainMin:min,terrainMax:max,modelBase:actual.min.y,counts:world.counts};
window.frame=(n,view,fixed=false)=>{
 const t=n/30;const cameras=[
  {pos:[5,3.4,11],target:[13,6,-24]},
  {pos:[9,2.1,-2],target:[13,5.6,-24]},
  {pos:[7,8,7],target:[13,5.3,-24]},
 ];
 const c=cameras[view];const move=fixed?0:t;const x=c.pos[0]+move*.22,z=c.pos[2]-move*.55;camera.position.set(x,world.heightAt(x,z)+c.pos[1],z);camera.lookAt(...c.target);world.update(camera,t);renderer.render(scene,camera);
 return {frame:n,view,triangles:renderer.info.render.triangles,draws:renderer.info.render.calls,pos:camera.position.toArray(),jpeg:renderer.domElement.toDataURL('image/jpeg',.95).split(',')[1]};
};window.ready=true;
