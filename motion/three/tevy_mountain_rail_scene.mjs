import * as T from 'three';
import {createLandscape,landscapeField} from './landscape.mjs';
import {createGrove,growLevels,createMatureGrove} from './vendor/WeedsJS/src/grove.js';
import {growTree,growConifer} from './vendor/WeedsJS/src/trees.js';
import {makeDistantRelief} from './far_erosion.mjs';
import {applyDistantMaterial} from './far_material.mjs';
import {createDistantStands} from './forest_stands.mjs';
import {createMountainRail} from './mountain_rail.mjs';
import {createTevyForest} from './tevy_tree_kit.mjs';
const params=new URLSearchParams(location.search),seed=Number(params.get('seed')||671492),variant=params.get('variant')||'clouds',light=params.get('light')||'day';
const renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true,powerPreference:'high-performance'});
renderer.setSize(innerWidth,innerHeight);renderer.setPixelRatio(1);renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.05;renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap;document.body.appendChild(renderer.domElement);
const scene=new T.Scene(),camera=new T.PerspectiveCamera(47,innerWidth/innerHeight,.1,1400),wrap=false,dep={createGrove,growLevels,createMatureGrove,growTree};
const world=await createLandscape({scene,THREE:T,dependency:dep,seed,biome:'mountain',light,quality:'preview',wrap,distantReliefFactory:makeDistantRelief,distantMaterialFactory:applyDistantMaterial,...(variant==='stands'?{forestKit:o=>createTevyForest({...o,renderer}),distantStandFactory:o=>createDistantStands({...o,growConifer,growTree,minDepth:-120})}:{})});
const ref=landscapeField(seed,'mountain',wrap),ray=new T.Raycaster(new T.Vector3(),new T.Vector3(0,-1,0));scene.updateMatrixWorld(true);
let nearError=0,farDiff=0,meshSamples=0,meshError=0;
for(let x of [-40,-20,0,20,40])for(let z of [-60,-30,0,20]){nearError=Math.max(nearError,Math.abs(ref.heightAt(x,z)-world.heightAt(x,z)));ray.ray.origin.set(x,300,z);const hit=ray.intersectObjects(world.walkMeshes,false)[0];if(!hit)throw Error('No gameplay terrain');meshSamples++;}
for(const [x,z] of [[0,-150],[10,-210],[-30,-270],[40,-400],[70,-130],[175,-260],[-100,-450]]){farDiff=Math.max(farDiff,Math.abs(ref.heightAt(x,z)-world.heightAt(x,z)));ray.ray.origin.set(x,500,z);const hit=ray.intersectObjects(world.terrainMeshes,false)[0];if(!hit)throw Error('No far terrain');meshSamples++;meshError=Math.max(meshError,Math.abs(hit.point.y-world.heightAt(x,z)));}
if(nearError!==0||(variant!=='base'&&farDiff<.05))throw Error('Relief corridor changed or no change');
const style=params.get('style')||'push',rail=createMountainRail(world,{style,seed,frames:108});
const ray2=new T.Raycaster(new T.Vector3(),new T.Vector3(0,-1,0));let proofError=0;
for(let n=0;n<rail.rows.length;n+=9){const r=rail.rows[n];ray2.ray.origin.set(r.eye[0],500,r.eye[2]);const hit=ray2.intersectObjects(world.terrainMeshes,false)[0];if(!hit)throw Error('Missing camera ground');proofError=Math.max(proofError,Math.abs(r.eye[1]-hit.point.y-r.clearance));}
if(proofError>.0001)throw Error('Camera ray ground mismatch');
window.frame=i=>{const r=rail.rows[i];camera.position.set(...r.eye);camera.lookAt(...r.target);world.update(camera,i/30);renderer.render(scene,camera);return {jpeg:renderer.domElement.toDataURL('image/jpeg',.95).split(',')[1],seed,style,frame:i,eye:r.eye,target:r.target,clearance:r.clearance,proofError,counts:world.counts,rail:rail.stats,triangles:renderer.info.render.triangles};};window.railEvidence=()=>rail.rows;window.ready=true;
