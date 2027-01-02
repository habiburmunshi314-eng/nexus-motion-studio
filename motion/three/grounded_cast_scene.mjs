/** Lab-only combined renderer: actual CC0 character and actual terrain. */
import * as T from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import * as locomotion from './vendor/human-locomotion/dist/index.js';
import {planLandscaping} from './vendor/rocks/src/landscaping-planner.js';
import {compileLandscapingV10} from './vendor/rocks/src/landscaping-compiler.js';
import {addTriplanarProjection} from './vendor/rocks/src/landscaping-materials.js';
import {createRockFeature} from './rocks.mjs';
import {createGrove,growLevels,createMatureGrove} from './vendor/WeedsJS/src/grove.js';
import {growTree} from './vendor/WeedsJS/src/trees.js';
import {createLandscape} from './landscape.mjs';
import {eligibleShot,worldKey,cameraPosition,gaitCameraPosition} from './shot_contract.mjs';
import {createGroundedCast} from './grounded_cast.mjs';
import {createCameraVisibility} from './camera_visibility.mjs';
import {createTevyForest} from './tevy_tree_kit.mjs';
let renderer,scene,camera,world,actor,activeKey,record,fill,visibilityProbe;
const inventory=await fetch('./vendor/ara-human/profile_tests/cast_manifest.json').then(r=>{if(!r.ok)throw Error('Missing cast manifest');return r.json();});
window.setup=async(q)=>{
 if(!eligibleShot(q)||!q.actor_profile||q.actor_profile.age<18||q.actor_profile.wardrobe!=='modern_neutral'||q.crowd_count||!['walk','forest','mountain','road'].includes(q.scene))throw Error('Unverified grounded cast shot');
 const key=worldKey(q);if(activeKey===key)return {world:key,actor:actor.id,modelSha256:actor.modelSha256,wardrobeMode:record.wardrobeMode??null,modelDetail:record.detail??'medium',outfit:record.outfit??null,...world.counts};
 if(scene){visibilityProbe?.dispose();visibilityProbe=null;actor?.dispose();const done=new Set();scene.traverse(ob=>{for(const m of [ob.geometry,...(Array.isArray(ob.material)?ob.material:[ob.material])])if(m&&!done.has(m)){for(const val of Object.values(m))if(val?.isTexture&&!done.has(val)){val.dispose();done.add(val)}m.dispose?.();done.add(m)}});renderer?.dispose();renderer?.domElement.remove();}
 record=inventory.actors.find(a=>a.id===q.actor_profile.id);if(!record||JSON.stringify(record.profile)!==JSON.stringify(q.actor_profile))throw Error('No verified exact cast profile');
 renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true,powerPreference:'high-performance'});renderer.setSize(innerWidth,innerHeight);renderer.setPixelRatio(1);renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.05;renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap;document.body.appendChild(renderer.domElement);
 scene=new T.Scene();camera=new T.PerspectiveCamera(47,innerWidth/innerHeight,.04,1400);
 world=await createLandscape({scene,THREE:T,dependency:{growLevels,createGrove,growTree,createMatureGrove,planLandscaping,compileLandscapingV10,addTriplanarProjection,createRockFeature},seed:q.layout,biome:q.location,light:q.light,assetRoot:'./assets/',quality:'preview',wrap:true,mossForest:q.moss_forest===true,...(q.gait_track?{trailHalfWidth:2.5,gaitCameraCorridor:true}:{}),...(q.tevy_forest?{forestKit:o=>createTevyForest({...o,renderer})}:{})});
 // Soft local fill simulates sky bounce into faces under shaded foliage.
 fill=new T.PointLight(0xe5efff,24,7,2);scene.add(fill);
 actor=await createGroundedCast({scene,world,profile:q.actor_profile,modelRecord:record,T,dependency:locomotion,GLTFLoader,walk:q.scene==='walk'&&!q.parked,gaitTrack:q.gait_track??null});activeKey=key;
 return {world:key,actor:actor.id,modelSha256:actor.modelSha256,wardrobeMode:record.wardrobeMode??null,modelDetail:record.detail??'medium',outfit:record.outfit??null,calibration:actor.calibration,...world.counts};
};
window.drawFrame=(q,i,offset)=>{
 if(!Number.isInteger(i)||i<0||i>=q.frames||!Number.isInteger(offset)||offset<0||activeKey!==worldKey(q))throw Error('Invalid deterministic scene frame');
 const a=actor.frame(offset+i),p=a.position,prog=i/Math.max(1,q.frames-1),shot=q.gait_track?gaitCameraPosition(world,p,q.gait==='run'?'run':q.camera,prog):cameraPosition(world,p,q.camera,prog,true);
 camera.position.set(...shot.eye);camera.lookAt(...shot.target);const toward=camera.position.clone().sub(new T.Vector3(p.x,p.y+1.4,p.z)).normalize();fill.position.set(p.x+toward.x*2,p.y+2.3,p.z+toward.z*2);world.update(camera,(offset+i)/30);renderer.render(scene,camera);
 return {jpeg:renderer.domElement.toDataURL('image/jpeg',.96).split(',')[1],actor:a.id,modelSha256:a.modelSha256,draws:renderer.info.render.calls,triangles:renderer.info.render.triangles,pos:p,view:shot.eye,sole:a.sole,contactCount:a.contactCount,speed:a.speed,...(a.gait?{gait:a.gait,trailOffset:a.trailOffset}:{})};
};
window.measureCameraVisibility=()=>{visibilityProbe??=createCameraVisibility(T,renderer,scene,camera,actor.model);return visibilityProbe.measure();};
window.ready=true;
