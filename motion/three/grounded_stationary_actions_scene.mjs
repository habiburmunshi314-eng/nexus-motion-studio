import * as T from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import * as locomotion from './vendor/human-locomotion/dist/index.js';
import {createLandscape} from './landscape.mjs';
import {createTevyForest} from './tevy_tree_kit.mjs';
import {createStationaryActionCast} from './stationary_actions.mjs';
import {createCameraVisibility} from './camera_visibility.mjs';
const query=new URLSearchParams(location.search),actorId=query.get('actor')||'452b0977b9f98568';
const record=(await fetch('./vendor/ara-human/profile_tests/cast_manifest.json').then(r=>r.json())).actors.find(x=>x.id===actorId);
const renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true,powerPreference:'high-performance'});renderer.setSize(innerWidth,innerHeight);renderer.setPixelRatio(1);renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.05;renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap;document.body.appendChild(renderer.domElement);
const scene=new T.Scene(),camera=new T.PerspectiveCamera(43,innerWidth/innerHeight,.04,1400);
const seed=Number(query.get('seed')||3325628955),site={x:0,z:9,hx:2.3,hz:4.5,margin:1.5,y:.12};
const world=await createLandscape({scene,THREE:T,dependency:{},seed,biome:'forest',light:'day',assetRoot:'./assets/',quality:'preview',wrap:true,site,trailHalfWidth:2.5,gaitCameraCorridor:true,forestKit:o=>createTevyForest({...o,renderer})});
const track=[{frame:20,action:'crouch',amount:.82},{frame:58,action:'stand'},{frame:88,action:'jump',height:.28}];
const actor=await createStationaryActionCast({scene,world,record,T,dependency:locomotion,GLTFLoader,track,frames:141,startZ:9});
const sha=actor.modelSha256,fill=new T.PointLight(0xe5efff,27,7,2);scene.add(fill);
const probe=createCameraVisibility(T,renderer,scene,camera,actor.model);
let n=-1,rows=[];
window.frame=(frame,view)=>{
 if(!Number.isInteger(frame)||frame<=n||frame>145)throw Error('Invalid action proof clock');
 while(n<frame){n++;rows.push(actor.frame(n));}
 const row=rows.at(-1),[x,y,z]=row.position;camera.position.set(x+(view===1?2.1:1.25),Math.max(y+1.65,world.heightAt(x+1.25,z-4.8)+1.65),z-4.8);camera.lookAt(x,world.heightAt(x,z)+.94,z);fill.position.set(x+1,y+2.1,z-1.2);world.update(camera,n/30);renderer.render(scene,camera);
 return {...row,sha,triangles:renderer.info.render.triangles,jpeg:renderer.domElement.toDataURL('image/jpeg',.95).split(',')[1],visibility:probe.measure()};
};window.metrics=()=>rows;window.ready=true;
