/** Lab crowd on a broad park path. Actual immutable, rigged source cast. */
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
import {createGroundedCast} from './grounded_cast.mjs';
import {createGroundedCrowd} from './grounded_crowd.mjs';
const inventory=await fetch('./vendor/ara-human/profile_tests/crowd_manifest.json').then(r=>{if(!r.ok)throw Error('Missing exact crowd manifest');return r.json()});
const renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});renderer.setSize(innerWidth,innerHeight);renderer.setPixelRatio(1);renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.12;renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap;document.body.appendChild(renderer.domElement);
const scene=new T.Scene(),camera=new T.PerspectiveCamera(58,innerWidth/innerHeight,.04,1400);
const setting=inventory.world??{seed:823,biome:'mountain',light:'day'};if(!['forest','mountain'].includes(setting.biome)||!['day','twilight'].includes(setting.light)||!Number.isInteger(setting.seed))throw Error('Unsupported crowd location');
const world=await createLandscape({scene,THREE:T,dependency:{growLevels,createGrove,growTree,createMatureGrove,planLandscaping,compileLandscapingV10,addTriplanarProjection,createRockFeature},seed:setting.seed,biome:setting.biome,light:setting.light,assetRoot:'./assets/',quality:'preview',wrap:true,trailHalfWidth:4.2});
const count=inventory.actors.length,wide=count>14;const crowd=await createGroundedCrowd({scene,world,records:inventory.actors,T,dependency:locomotion,GLTFLoader,createCast:createGroundedCast,layout:{startZ:wide?19:4,seed:setting.seed}});
window.frame=(i,view)=>{
 const state=crowd.frame(i);
 const positions=wide?[[0,10,29],[3.2,4.5,23],[-3.2,5.3,24]]:[[0,3.5,14],[3.2,2.3,9],[-3.2,3.1,10]],t=wide?[0,1,7]:[0,1.15,1];
 camera.position.set(...positions[view]);camera.lookAt(...t);world.update(camera,i/30);renderer.render(scene,camera);
 return {...state,triangles:renderer.info.render.triangles,image:renderer.domElement.toDataURL('image/jpeg',.94).split(',')[1]};
};
window.ready=true;
