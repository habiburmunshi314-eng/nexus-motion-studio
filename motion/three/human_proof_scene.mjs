import * as T from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
import {createProceduralHuman, StaticGroundDetector,mixamoMapping} from './vendor/human-locomotion/dist/index.js';
import {createGroundedActor} from './locomotion.mjs';
import {calibrateAraToePivots} from './human_rig_calibration.mjs';
const renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});
renderer.setSize(innerWidth,innerHeight);renderer.setPixelRatio(1);renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=.83;renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap;document.body.appendChild(renderer.domElement);
const camera=new T.PerspectiveCamera(40,innerWidth/innerHeight,.03,120),scene=new T.Scene();
scene.background=new T.Color(0x8e9a9d); const pmrem=new T.PMREMGenerator(renderer);scene.environment=pmrem.fromScene(new RoomEnvironment(),.04).texture;scene.environmentIntensity=.45;scene.add(new T.HemisphereLight(0xebf4ff,0x8f806b,1.5));const sun=new T.DirectionalLight(0xffead6,2.5);sun.position.set(-3,6,4);sun.castShadow=true;sun.shadow.mapSize.set(1024,1024);Object.assign(sun.shadow.camera,{left:-5,right:5,top:5,bottom:-5,far:20});scene.add(sun,sun.target);
const height=(x,z)=>.035*x+.06*Math.sin(z*.4);
const geo=new T.PlaneGeometry(30,30,60,60).rotateX(-Math.PI/2);const v=geo.attributes.position;for(let i=0;i<v.count;i++)v.setY(i,height(v.getX(i),v.getZ(i)));geo.computeVertexNormals();const floor=new T.Mesh(geo,new T.MeshStandardMaterial({color:0x777c80,roughness:1}));floor.receiveShadow=true;scene.add(floor);scene.updateMatrixWorld(true);
function unprefix(v){if(typeof v==='string')return v.replace(/^mixamorig/,'');if(Array.isArray(v))return v.map(unprefix);if(v&&typeof v==='object')return Object.fromEntries(Object.entries(v).map(([k,val])=>[k,unprefix(val)]));return v;}
const mapping=unprefix(mixamoMapping);
let model,actor,metadata,warning,soleSamples;
window.loadProfile=async({id,height_m,seed})=>{
 if(model){scene.remove(model);model.traverse(o=>{o.geometry?.dispose();for(const m of (Array.isArray(o.material)?o.material:[o.material]))if(m){for(const t of Object.values(m))if(t?.isTexture)t.dispose();m.dispose()}});}
 const gltf=await new GLTFLoader().loadAsync('./vendor/ara-human/profile_tests/'+id+'.glb');model=gltf.scene;scene.add(model);model.updateMatrixWorld(true);
 const calibration=calibrateAraToePivots(model,T);
 const box=new T.Box3().setFromObject(model,true),nativeHeight=box.max.y-box.min.y;
 if(!(nativeHeight>.8&&nativeHeight<2.5))throw Error('Invalid actor bounds');
 model.scale.setScalar(height_m/nativeHeight);model.updateMatrixWorld(true);
 const bones=[]; const mats=new Set();model.traverse(o=>{if(o.isBone)bones.push(o.name);if(o.isMesh){o.castShadow=true;o.receiveShadow=true;for(const m of (Array.isArray(o.material)?o.material:[o.material]))if(m)mats.add(m.name);}});
 if(gltf.animations.length)throw Error('Unexpected embedded actions');
 if(!bones.includes('Hips'))throw Error('Invalid unprefixed rig: '+bones.join(','));
 soleSamples={left:[],right:[]};
 for(const side of ['left','right']){
  const cap=side[0].toUpperCase()+side.slice(1);const ankle=model.getObjectByName(cap+'Foot').getWorldPosition(new T.Vector3());
  model.traverse(mesh=>{
   if(!mesh.isSkinnedMesh)return;const geo=mesh.geometry;const pos=geo.attributes.position,w=geo.attributes.skinWeight,idx=geo.attributes.skinIndex;if(!w||!idx)return;
   const names=mesh.skeleton.bones.map(b=>b.name);const relevant=new Set([cap+'Foot',cap+'Leg',cap+'ToeBase',cap+'Toe_End']);
   const out=[];
   for(let i=0;i<pos.count;i++){let best=0;for(let j=1;j<4;j++)if(w.getComponent(i,j)>w.getComponent(i,best))best=j;if(!relevant.has(names[idx.getComponent(i,best)]))continue;
    const v=mesh.getVertexPosition(i,new T.Vector3()).applyMatrix4(mesh.matrixWorld);if(v.y<=ankle.y+.008)out.push(i);}
   if(out.length)soleSamples[side].push({mesh,indices:out});
  });
  if(soleSamples[side].reduce((n,x)=>n+x.indices.length,0)<8)throw Error('Insufficient shoe vertices');
 }
 metadata={id,nativeHeight,height_m,bones,materials:[...mats],animations:gltf.animations.length,seed,calibration,soleVertexCounts:Object.fromEntries(Object.entries(soleSamples).map(([k,v])=>[k,v.reduce((n,x)=>n+x.indices.length,0)]))};
 actor=createGroundedActor({model,mapping,terrain:[floor],dependency:{createProceduralHuman,StaticGroundDetector},fps:30});
 warning=actor.human.warnings;
 actor.renderFrame(15); // settle procedural idle away from bind pose before output
 actor.moveTo(new T.Vector3(0,0,5));
 return {...metadata,warnings:warning};
}
window.frame=(i,view=0)=>{
 const state=actor.renderFrame(i+15);state.frame=i;
 const pos=actor.human.position;const h=metadata.height_m;
 const angle=[.8,2.1,0.18][view]??.8;const dist=view===2?1.5:3.9;
 const eyeY=view===2?h*.87:h*.6;
 camera.position.set(pos.x+Math.sin(angle)*dist,pos.y+eyeY+.16,pos.z+Math.cos(angle)*dist);camera.lookAt(pos.x,pos.y+eyeY,pos.z);
 sun.position.set(pos.x-3,pos.y+6,pos.z+4);sun.target.position.copy(pos);
 renderer.render(scene,camera);
 const sole={};for(const side of ['left','right']){
  let gap=Infinity,peak=-Infinity;for(const {mesh,indices} of soleSamples[side])for(const idx of indices){
   const p=mesh.getVertexPosition(idx,new T.Vector3()).applyMatrix4(mesh.matrixWorld);const d=p.y-height(p.x,p.z);gap=Math.min(gap,d);peak=Math.max(peak,d);
  }
  sole[side]={phase:actor.human.footPhase(side),minGap:gap,maxGap:peak};
 }
 return {...state,sole,id:metadata.id,contactEvents:actor.contacts.map(c=>({...c,frame:c.frame-15,ankleAboveTerrain:Math.abs(c.position[1]-height(c.position[0],c.position[2]))})),render:renderer.info.render.triangles,frameData:renderer.domElement.toDataURL('image/jpeg',.95)};
}
window.ready=true;
