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

const key=new URLSearchParams(location.search).get('world');
if(!key||!/^\d+-(forest|mountain)-(day|twilight)-\d+-(?:none|[0-9a-f]{16})$/.test(key))throw Error('Invalid crowd world');
const inventory=await fetch('./vendor/ara-human/profile_tests/crowd_worlds.json').then(r=>{if(!r.ok)throw Error('Missing crowd scene manifest');return r.json()});
const entry=inventory.worlds?.[key];if(!entry||entry.actors.length!==entry.count+(entry.lead?1:0)||entry.lead&&entry.actors[0].id!==entry.lead)throw Error('Incomplete crowd scene manifest');
const hash=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',new TextEncoder().encode(entry.actors.map(r=>r.id+':'+r.sha256).join('\n')))),b=>b.toString(16).padStart(2,'0')).join('');
if(hash!==entry.rosterSha256)throw Error('Crowd roster hash mismatch');
const renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});renderer.setSize(innerWidth,innerHeight);renderer.setPixelRatio(1);renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.12;renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap;document.body.appendChild(renderer.domElement);
const scene=new T.Scene(),camera=new T.PerspectiveCamera(58,innerWidth/innerHeight,.04,1400);
const setting=entry.world;if(!['forest','mountain'].includes(setting.biome)||!['day','twilight'].includes(setting.light)||!Number.isInteger(setting.seed))throw Error('Unsupported crowd location');
const world=await createLandscape({scene,THREE:T,dependency:{growLevels,createGrove,growTree,createMatureGrove,planLandscaping,compileLandscapingV10,addTriplanarProjection,createRockFeature},seed:setting.seed,biome:setting.biome,light:setting.light,assetRoot:'./assets/',quality:'preview',wrap:true,trailHalfWidth:4.2});
const wide=entry.count>14;const crowd=await createGroundedCrowd({scene,world,records:entry.actors,T,dependency:locomotion,GLTFLoader,createCast:createGroundedCast,layout:{startZ:wide?19:4,seed:setting.seed,lead:!!entry.lead}});
const fill=new T.HemisphereLight(0xc5d6ed,0x777665,.55);scene.add(fill);
function valid(q){
 return q?.scene==='walk'&&q.crowd_terrain_explicit===true&&q.location===setting.biome&&q.light===setting.light&&q.layout===setting.seed&&!q.wet&&!q.parked&&q.crowd_count===entry.count&&(q.actor_profile?.id??null)===entry.lead&&Number.isInteger(q.frames)&&q.frames>0;
}
window.setup=q=>{
 if(!valid(q))throw Error('Crowd source world does not match plan');
 return {world:'grounded-crowd:'+key,actor:entry.lead,rosterSha256:hash,crowdCount:entry.count+Number(!!entry.lead),modelSha256:entry.lead?entry.actors[0].sha256:null,wardrobeMode:entry.lead?entry.actors[0].wardrobeMode??null:null,modelDetail:entry.lead?entry.actors[0].detail??'medium':null,outfit:entry.lead?entry.actors[0].outfit??null:null,...world.counts};
};
window.drawFrame=(q,i,offset)=>{
 if(!valid(q)||!Number.isInteger(i)||i<0||i>=q.frames||!Number.isInteger(offset)||offset<0||i+offset>=150)throw Error('Invalid crowd frame');
 const state=crowd.frame(i+offset),lead=entry.lead?state.actors[0]:null;
 if(state.actors.length!==entry.actors.length||state.minSpacing<.75)throw Error('Crowd frame clearance or count failed');
 let gap=0,planted=0;
 for(const a of state.actors)for(const s of Object.values(a.sole)){
  if(s.phase==='PLANTED'){gap=Math.max(gap,Math.abs(s.minGap));planted++;}
 }
 if(gap>.035)throw Error('Crowd planted sole gap exceeds 35 mm');
 const k=i/Math.max(1,q.frames-1),view=q.camera==='arc'?1:q.camera==='pull'?2:0;
 const positions=wide?[[0,10,29],[3.2,4.5,23],[-3.2,5.3,24]]:[[0,3.5,14],[3.2,2.3,9],[-3.2,3.1,10]],t=wide?[0,1,7]:[0,1.15,1];
 camera.position.set(...positions[view]);camera.position.z-=k*.28;camera.lookAt(...t);
 if(lead&&view===1){const p=lead.position;camera.position.set(p.x+2.6,p.y+2.6,p.z+5.2);camera.lookAt(p.x,p.y+1.0,p.z-1.5);}
 world.update(camera,(i+offset)/30);renderer.render(scene,camera);
 return {actor:entry.lead,modelSha256:lead?.modelSha256??null,rosterSha256:hash,crowdCount:state.actors.length,crowdMinSpacing:state.minSpacing,crowdMaxSoleGap:gap,crowdPlantedSamples:planted,crowdContacts:state.actors.reduce((n,x)=>n+x.contactCount,0),pos:lead?.position??{x:camera.position.x,y:camera.position.y,z:camera.position.z},jpeg:renderer.domElement.toDataURL('image/jpeg',.96).split(',')[1]};
};
window.ready=true;
