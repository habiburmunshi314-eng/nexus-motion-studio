import * as T from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';import {KTX2Loader} from 'three/addons/loaders/KTX2Loader.js';import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {createBridgeWalk} from './rocketbox_bridge_cast.mjs';import {createBridgeEnvironment} from './rocketbox_bridge_environment.mjs';
import {validWalkPlan} from './rocketbox_walk_cast.mjs';
const PIN='db29a777f138da421350b15dfb3fbbcaa95c24e8a6650ab0837475ac152c5359',VERSION='woodland-footbridge-v1';
const pins=await fetch('./rocketbox_pins.json').then(r=>r.json());let renderer,camera,scene,actor,world,bridge,source,key;
const basis='./vendor/node_modules/three/examples/jsm/libs/basis/';
const identity=q=>JSON.stringify([q.rocketbox_version,q.bridge_version,q.bridge_clause,q.layout,q.rocketbox_group,q.rocketbox_frames,q.rocketbox_asset,q.rocketbox_clip,q.actor_profile]);
window.setup=async q=>{
 if(!validWalkPlan(q,pins)||q.bridge_version!==VERSION||q.rocketbox_frames!==155||!['Female_Adult_01','Male_Adult_01'].includes(q.rocketbox_asset))throw Error('Unverified bridge context');
 const next=identity(q);
 if(key!==next){
  renderer?.dispose();renderer?.domElement.remove();
  renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});renderer.setPixelRatio(1);renderer.setSize(innerWidth,innerHeight);renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.06;renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFShadowMap;document.body.appendChild(renderer.domElement);
  camera=new T.PerspectiveCamera(48,innerWidth/innerHeight,.04,260);scene=new T.Scene();
  world=await createBridgeEnvironment({scene,renderer,seed:q.layout,assetRoot:'./assets/',basisRoot:basis,backgroundDepth:false});
  const ktx=new KTX2Loader().setTranscoderPath(basis).detectSupport(renderer),loader=new GLTFLoader().setKTX2Loader(ktx).setMeshoptDecoder(MeshoptDecoder);await MeshoptDecoder.ready;
  const data=await fetch('./assets/tevy/wooden-footbridge-lod0.glb').then(r=>r.arrayBuffer()),sha=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',data)),x=>x.toString(16).padStart(2,'0')).join('');
  if(data.byteLength!==964532||sha!==PIN)throw Error('Changed exact CC0 bridge bytes');
  const g=await loader.parseAsync(data,''),b=g.scene;b.rotation.y=Math.PI*.5;b.position.y=-.3995;scene.add(b);b.updateMatrixWorld(true);bridge=b;let tris=0;
  b.traverse(o=>{if(o.isMesh){tris+=(o.geometry.index?.count??o.geometry.attributes.position.count)/3;o.name='source-wooden-footbridge';o.castShadow=o.receiveShadow=true;}});
  if(tris!==2906||g.animations.length)throw Error('Changed bridge mesh');
  source={sha,triangles:tris,bounds:new T.Box3().setFromObject(b,true).getSize(new T.Vector3()).toArray(),offsetY:-.3995};ktx.dispose();
  actor=await createBridgeWalk({scene,ground:[world.ground,bridge],pins,q,stabilize:true});key=next;
 }
 return {world:key,actor:actor.id,asset:q.rocketbox_asset,clip:'walk',correctionMode:'contact-median-v1',...actor.stats,...world.counts,source,modelSha256:actor.modelSha256,animSha256:actor.animSha256,bridgeVersion:VERSION};
};
window.drawFrame=(q,i,offset)=>{
 if(identity(q)!==key||!Number.isInteger(i)||i<0||i>=q.frames||offset!==q.start-q.rocketbox_group)throw Error('Invalid bridge frame clock');
 const n=offset+i,r=actor.at(n),h=r.hip,side={push:0,arc:1,pull:2}[q.camera];
 const az=side===0?31:side===1?-35:75,dist=side===2?6.8:5.5,a=T.MathUtils.degToRad(az);
 camera.position.set(h[0]+Math.sin(a)*dist,2.45,h[2]+Math.cos(a)*dist);camera.lookAt(h[0],.8,h[2]);camera.updateMatrixWorld(true);
 let maxX=0,maxY=0,bones=0;actor.model.traverse(o=>{if(o.isBone){const p=o.getWorldPosition(new T.Vector3()).project(camera);if(!Number.isFinite(p.x)||p.z<-1||p.z>1)throw Error('Bridge subject left camera depth');maxX=Math.max(maxX,Math.abs(p.x));maxY=Math.max(maxY,Math.abs(p.y));bones++;}});
 if(maxX>.9||maxY>.91||bones!==80)throw Error('Bridge subject not fully framed');
 world.reflection(n/30);renderer.render(scene,camera);
 return {actor:actor.id,modelSha256:actor.modelSha256,animSha256:actor.animSha256,pos:{x:h[0],y:r.correction,z:h[2]},walk:r,pose:r.pose,cameraProof:{position:camera.position.toArray(),target:[h[0],.8,h[2]],maxBoneX:maxX,maxBoneY:maxY,visibleBones:bones},triangles:renderer.info.render.triangles,jpeg:renderer.domElement.toDataURL('image/jpeg',.95).split(',')[1]};
};
window.previousRocketboxWalkPose=n=>actor.at(n).pose;window.advanceRocketboxWalk=n=>actor.at(n);window.rocketboxWalkAudit=()=>actor.audit();window.ready=true;
