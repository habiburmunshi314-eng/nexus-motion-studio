import fs from 'node:fs';import assert from 'node:assert/strict';import * as T from '../vendor/node_modules/three/build/three.module.js';
import {makeRidgeTerrain} from './ridge_terrain.mjs';import {makeScriptTriangleSampler} from '../script_world_triangle_sampler.mjs';
const plan=JSON.parse(fs.readFileSync(new URL('./ridge_fixture.json',import.meta.url),'utf8')),out=makeRidgeTerrain(T,plan,{labOnly:true});
console.log('RIDGE',JSON.stringify(out.stats));assert.ok(out.stats.geometryPass);
const s=makeScriptTriangleSampler(T,out.world,out.terrain).at,cam=new T.PerspectiveCamera(48,1080/1920,.05,6500),ray=new T.Raycaster();
let passed=0;
for(const x of [-4,0,4])for(const off of [5,8])for(const h of [1.9,2.8]){
 const eye=[x,s(x,-off)+h,-off],target=[0,s(0,1)+1.4,1];
 cam.position.set(...eye);cam.lookAt(...target);cam.setFocalLength(36);cam.updateMatrixWorld(true);cam.updateProjectionMatrix();
 let bins=[0,0,0,0,0],max=0;
 // Upper 5 rows, actual triangle rays; sky does not count as distant terrain.
 for(let i=0;i<5;i++)for(let j=0;j<5;j++){ray.setFromCamera(new T.Vector2(-.8+.4*j,.02+.2*i),cam);const hit=ray.intersectObjects(out.terrain.meshes,false)[0];if(hit){let d=hit.distance;bins[d<100?0:d<350?1:d<800?2:3]++;max=Math.max(d,max)}else bins[4]++;}
 const far=(bins[1]+bins[2]+bins[3])/25,pass=far>=.15&&bins[2]+bins[3]>0;if(pass)passed++;
 console.log('SCENIC',JSON.stringify({eye,target,bins,far,max,pass}));
}
console.log('SUMMARY',JSON.stringify({candidates:12,terrainScenicCandidates:passed,actorVerified:false,forestVerified:false,visualHold:true,renderAuthorized:false}));assert.ok(passed>0,'No actual candidate terrain depth');
