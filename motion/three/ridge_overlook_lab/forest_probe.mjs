import fs from 'node:fs';import assert from 'node:assert/strict';import * as T from '../vendor/node_modules/three/build/three.module.js';
import {makeRidgeTerrain} from './ridge_terrain.mjs';import {makeScriptTriangleSampler} from '../script_world_triangle_sampler.mjs';import {buildRidgeForest} from './ridge_forest.mjs';
import {createHash} from 'node:crypto';
const plan=JSON.parse(fs.readFileSync(new URL('./ridge_fixture.json',import.meta.url),'utf8')),c=plan.compiled,r=makeRidgeTerrain(T,plan,{labOnly:true});
assert.ok(r.stats.geometryPass);
const world=r.world,forest=buildRidgeForest({THREE:T,compiled:c,world,geology:r,mode:'script-world-ridge-forest-geometry-lab'});
console.log('FOREST',JSON.stringify(forest.stats));assert.ok(forest.stats.geometryPass);
const immutable=()=>createHash('sha256').update(JSON.stringify({near:forest.nearRows,lobes:forest.lobes,matrices:forest.group.children.map(m=>Array.from(m.instanceMatrix.array))})).digest('hex'),before=immutable();
const ground=makeScriptTriangleSampler(T,world,r.terrain).at,cam=new T.PerspectiveCamera(48,1080/1920,.05,6500),ray=new T.Raycaster(),scene=[...r.terrain.meshes,...forest.group.children],bounds=[],im=new T.Matrix4();
for(const source of forest.group.children){source.geometry.computeBoundingSphere();for(let i=0;i<source.count;i++){source.getMatrixAt(i,im);const mesh=new T.Mesh(source.geometry,source.material);mesh.matrixAutoUpdate=false;mesh.matrixWorld.multiplyMatrices(source.matrixWorld,im);bounds.push({source,mesh,sphere:source.geometry.boundingSphere.clone().applyMatrix4(mesh.matrixWorld)})}}
let rays=0,triangleCandidates=0,parity=0;
function intersectActual(){let hit=ray.intersectObjects(r.terrain.meshes,false)[0]??null,best=hit?.distance??ray.far;const oldFar=ray.far,candidates=[];rays++;
 for(const a of bounds){const s=a.sphere,dx=s.center.x-ray.ray.origin.x,dy=s.center.y-ray.ray.origin.y,dz=s.center.z-ray.ray.origin.z,projection=dx*ray.ray.direction.x+dy*ray.ray.direction.y+dz*ray.ray.direction.z;if(projection+s.radius<ray.near||projection-s.radius>best)continue;const perp=dx*dx+dy*dy+dz*dz-projection*projection;if(perp>s.radius*s.radius+1e-7)continue;candidates.push({a,lower:projection-s.radius})}
 candidates.sort((a,b)=>a.lower-b.lower);for(const c of candidates){if(c.lower>best)break;ray.far=best;triangleCandidates++;const d=ray.intersectObject(c.a.mesh,false)[0];if(d&&d.distance<best){best=d.distance;hit={...d,object:c.a.source}}}ray.far=oldFar;
 if(parity<5){const orig=ray.intersectObjects(scene,false)[0];assert.equal(!!hit,!!orig);if(orig)assert.ok(Math.abs(orig.distance-hit.distance)<1e-5);parity++;}
 return hit;
}
let passed=0,maxFar=0,bestDepth=0;
for(const x of [-4,0,4])for(const off of [5,8])for(const h of [1.9,2.8]){
 const eye=[x,ground(x,-off)+h,-off],target=[0,ground(0,1)+1.4,1];
 cam.position.set(...eye);cam.lookAt(...target);cam.setFocalLength(36);cam.updateMatrixWorld(true);cam.updateProjectionMatrix();
 let bins=[0,0,0,0,0],max=0,trees=0,farTrees=0;
 for(let i=0;i<5;i++)for(let j=0;j<5;j++){ray.setFromCamera(new T.Vector2(-.8+.4*j,.02+.2*i),cam);ray.near=.05;ray.far=6500;const hit=intersectActual();if(hit){const d=hit.distance;bins[d<100?0:d<350?1:d<800?2:3]++;max=Math.max(max,d);if(forest.group.children.includes(hit.object)){trees++;if(d>=100)farTrees++;}}else bins[4]++;}
 const far=(bins[1]+bins[2]+bins[3])/25,far350=(bins[2]+bins[3])/25,pass=far>=.15&&far350>=.05;if(pass)passed++;maxFar=Math.max(maxFar,far);bestDepth=Math.max(bestDepth,max);
 console.log('SCENIC_FOREST',JSON.stringify({eye,target,bins,far,far350,max,trees,farTrees,pass}));
}
const after=immutable();assert.equal(before,after);
const f=forest.stats,coverPass=f.localProjectedCircularEnvelope>=world.vegetation_cover&&f.localHabitableEnvelope>=world.vegetation_cover;
console.log('SUMMARY',JSON.stringify({candidates:12,forestScenicCandidates:passed,maxFar,bestDepth,rays,triangleCandidates,parity,immutableForestSha256:before,coverPass,requestedCover:world.vegetation_cover,wholeCover:f.localProjectedCircularEnvelope,habitableCover:f.localHabitableEnvelope,actorVerified:false,qualityHold:true,renderAuthorized:false}));
forest.dispose();
