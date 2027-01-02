/** Script-derived stationary action route. The exact actor and event clock are immutable. */
import * as T from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import * as locomotion from './vendor/human-locomotion/dist/index.js';
import {createLandscape} from './landscape.mjs';
import {createTevyForest} from './tevy_tree_kit.mjs';
import {createStationaryActionCast} from './stationary_actions.mjs';
import {createCurledGroundCover} from './curled_ground_cover.mjs';
import {createCameraVisibility} from './camera_visibility.mjs';
const inventory=await fetch('./vendor/ara-human/profile_tests/cast_manifest.json').then(r=>{if(!r.ok)throw Error('Missing roster');return r.json()});
let renderer,scene,camera,world,actor,record,fill,visibility,key;
const identity=q=>JSON.stringify([q.layout,q.actor_profile,q.stationary_group,q.stationary_version,q.ground_cover??null,q.stationary_frames,q.stationary_track]);
function dispose(){
 visibility?.dispose();visibility=null;
 const done=new Set();scene?.traverse(o=>{for(const m of [o.geometry,...(Array.isArray(o.material)?o.material:[o.material])])if(m&&!done.has(m)){for(const v of Object.values(m))if(v?.isTexture&&!done.has(v)){v.dispose();done.add(v)}m.dispose?.();done.add(m)}});
 renderer?.dispose();renderer?.domElement.remove();
}
window.setup=async q=>{
 if(q.scene!=='forest'||q.location!=='forest'||q.light!=='day'||q.wet||q.crowd_count!==0||q.parked!==true||q.textured_lead!==true||q.tevy_forest!==true||!['backdrop-v1','backdrop-v2'].includes(q.stationary_version)||q.actor_profile?.age<18||q.actor_profile?.wardrobe!=='modern_neutral')throw Error('Unsupported stationary scene');
 const next=identity(q);
 if(key!==next){
  dispose();record=inventory.actors.find(a=>a.id===q.actor_profile.id);
  if(!record||JSON.stringify(record.profile)!==JSON.stringify(q.actor_profile)||record.wardrobeMode!=='textured_full_v1'||record.detail!=='high')throw Error('Missing exact verified stationary lead');
  renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true,powerPreference:'high-performance'});renderer.setSize(innerWidth,innerHeight);renderer.setPixelRatio(1);renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.05;renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap;document.body.appendChild(renderer.domElement);
  scene=new T.Scene();camera=new T.PerspectiveCamera(43,innerWidth/innerHeight,.04,1400);
  const site={x:0,z:9,hx:2.3,hz:4.5,margin:1.5,y:.12};
  world=await createLandscape({scene,THREE:T,dependency:{},seed:q.layout,biome:'forest',light:'day',assetRoot:'./assets/',quality:'preview',wrap:true,site,trailHalfWidth:2.5,gaitCameraCorridor:true,stationaryBackdrop:true,curledGroundFactory:q.ground_cover==='curl-v1'?createCurledGroundCover:null,forestKit:o=>createTevyForest({...o,renderer})});
  actor=await createStationaryActionCast({scene,world,record,T,dependency:locomotion,GLTFLoader,track:q.stationary_track,frames:q.stationary_frames,startZ:9,correctionMode:'height-relative-v2',matrixMode:q.stationary_version==='backdrop-v2'?'full-skinned-v2':'legacy-v1'});
  actor.model.traverse(o=>{if(o.isMesh)for(const m of Array.isArray(o.material)?o.material:[o.material]){if(m.name==='Skin')m.roughness=.76;else if(['Hair','Braids','Skin details'].includes(m.name))m.roughness=.83;}});
  fill=new T.PointLight(0xe5efff,34,7,2);scene.add(fill);
  visibility=createCameraVisibility(T,renderer,scene,camera,actor.model);key=next;
 }
 return {world:key,actor:actor.id,modelSha256:actor.modelSha256,wardrobeMode:record.wardrobeMode,modelDetail:record.detail,outfit:record.outfit,correctionLimit:actor.correctionLimit,...world.counts};
};
window.drawFrame=(q,i,offset)=>{
 if(identity(q)!==key||!Number.isInteger(i)||i<0||i>=q.frames||!Number.isInteger(offset)||offset<0)throw Error('Invalid stationary timeline');
 const n=offset+i,row=actor.frame(n),[x,y,z]=row.position;
 // Three shot angles remain on the same clear, bounded camera corridor.
 const dx=q.camera==='arc'?2.1:1.25;
 camera.position.set(x+dx,Math.max(y+1.65,world.heightAt(x+dx,z-4.8)+1.65),z-4.8);
 camera.lookAt(x,world.heightAt(x,z)+.94,z);fill.position.set(x+1,y+2.1,z-1.2);world.update(camera,n/30);renderer.render(scene,camera);
 return {actor:actor.id,modelSha256:actor.modelSha256,pos:row.position,stationary:row,pose:actor.poseFingerprint(),triangles:renderer.info.render.triangles,jpeg:renderer.domElement.toDataURL('image/jpeg',.95).split(',')[1]};
};
window.previousPose=n=>{actor.frame(n);return actor.poseFingerprint()};
window.measureCameraVisibility=()=>visibility.measure();
window.ready=true;
