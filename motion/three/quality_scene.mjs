/** Explicit lab renderer. No per-story scene or identity constants. */
import * as T from 'three';
import {planLandscaping} from './vendor/rocks/src/landscaping-planner.js';
import {compileLandscapingV10} from './vendor/rocks/src/landscaping-compiler.js';
import {addTriplanarProjection} from './vendor/rocks/src/landscaping-materials.js';
import {createRockFeature} from './rocks.mjs';
import {createGrove,growLevels,createMatureGrove} from './vendor/WeedsJS/src/grove.js';
import {growTree,growConifer} from './vendor/WeedsJS/src/trees.js';
import {createPerson} from './vendor/roamwright/rendering/people/person.js';
import {todaysGarments} from './vendor/roamwright/geometry/people/wardrobe-today.js';
import {createActor} from './actors.mjs';
import {createLandscape} from './landscape.mjs';
import {makeDistantRelief} from './far_erosion.mjs';
import {applyDistantMaterial} from './far_material.mjs';
import {createDistantStands} from './forest_stands.mjs';
import {eligibleShot,worldKey,actorPosition,cameraPosition} from './shot_contract.mjs';
let renderer,scene,camera,world,actor,speed,activeKey;
window.setup=async(q)=>{
 if(q.distant_relief&&(q.distant_relief!=='thermal-slope-v1'||q.location!=='mountain'||q.actor_profile||q.light!=='day'||!['mountain','forest','road'].includes(q.scene)))throw new Error('Unverified distant relief shot');
 if(q.distant_stands&&(q.distant_stands!=='temperate-stand-v1'||q.distant_relief!=='thermal-slope-v1'))throw Error('Unverified distant stand shot');
 if(!eligibleShot(q))throw new Error('Unverified lab shot type');
 const key=worldKey(q);
 if(activeKey===key)return {world:key,actor:actor?.id,trees:world.counts.trees,grass:world.counts.grass,rocks:world.counts.rocks,rockFailures:world.counts.rockFailures,...(q.distant_relief?{relief:Object.fromEntries(Object.entries(world.counts).filter(([k])=>k.startsWith('relief')))}:{}),...(q.distant_stands?{stands:Object.fromEntries(Object.entries(world.counts).filter(([k])=>k.startsWith('stand')))}:{})};
 // Clean previous rendering resources between distinct worlds.
 if(scene){actor?.dispose();const disposed=new Set();scene.traverse(ob=>{for(const m of [ob.geometry,...(Array.isArray(ob.material)?ob.material:[ob.material])])if(m&&!disposed.has(m)){for(const val of Object.values(m))if(val?.isTexture&&!disposed.has(val)){val.dispose();disposed.add(val)}m.dispose?.();disposed.add(m)}});renderer?.dispose();renderer?.domElement.remove()}
 renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true,powerPreference:'high-performance'});renderer.setSize(innerWidth,innerHeight);renderer.setPixelRatio(1);renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.03;renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap;document.body.appendChild(renderer.domElement);
 scene=new T.Scene();camera=new T.PerspectiveCamera(47,innerWidth/innerHeight,.04,1400);
 world=await createLandscape({scene,THREE:T,dependency:{growLevels,createGrove,growTree,createMatureGrove,planLandscaping,compileLandscapingV10,addTriplanarProjection,createRockFeature},seed:q.layout,biome:q.location,light:q.light,assetRoot:'./assets/',quality:'preview',...(q.distant_relief?{distantReliefFactory:makeDistantRelief,distantMaterialFactory:applyDistantMaterial}:{}),...(q.distant_stands?{distantStandFactory:o=>createDistantStands({...o,growConifer,growTree})}:{})});
 actor=q.actor_profile?createActor({scene,THREE:T,dependency:{createPerson,todaysGarments},profile:q.actor_profile}):null;
 speed=actor?.setAction(q.scene==='walk'&&!q.parked?'walk':'stand',.85)??0;
 activeKey=key;
 return {world:key,actor:actor?.id,trees:world.counts.trees,grass:world.counts.grass,rocks:world.counts.rocks,rockFailures:world.counts.rockFailures,...(q.distant_relief?{relief:Object.fromEntries(Object.entries(world.counts).filter(([k])=>k.startsWith('relief')))}:{}),...(q.distant_stands?{stands:Object.fromEntries(Object.entries(world.counts).filter(([k])=>k.startsWith('stand')))}:{})};
};
window.drawFrame=(q,i,offset)=>{
 if(!Number.isInteger(i)||i<0||i>=q.frames||!Number.isInteger(offset)||offset<0||activeKey!==worldKey(q))throw new Error('Invalid deterministic shot frame');
 const t=(offset+i)/30,progress=i/Math.max(1,q.frames-1),pos=actorPosition(world,speed,t);
 if(actor)actor.frame(t,camera.position,{...pos,yaw:Math.PI,travel:false});
 const shot=cameraPosition(world,pos,q.camera,progress,!!actor);
 camera.position.set(...shot.eye);camera.lookAt(...shot.target);
 world.update(camera,t);renderer.render(scene,camera);
 return {jpeg:renderer.domElement.toDataURL('image/jpeg',.96).split(',')[1],actor:actor?.id??null,draws:renderer.info.render.calls,triangles:renderer.info.render.triangles,pos,view:shot.eye};
};
window.ready=true;
