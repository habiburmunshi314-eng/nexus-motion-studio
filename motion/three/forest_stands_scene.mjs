import * as T from 'three';
import {createLandscape,landscapeField} from './landscape.mjs';
import {createGrove,growLevels,createMatureGrove} from './vendor/WeedsJS/src/grove.js';
import {growTree,growConifer} from './vendor/WeedsJS/src/trees.js';
import {makeDistantRelief} from './far_erosion.mjs';
import {applyDistantMaterial} from './far_material.mjs';
import {createDistantStands} from './forest_stands.mjs';
const params=new URLSearchParams(location.search),seed=Number(params.get('seed')||671492),variant=params.get('variant')||'clouds',light=params.get('light')||'day';
const renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true,powerPreference:'high-performance'});
renderer.setSize(innerWidth,innerHeight);renderer.setPixelRatio(1);renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.05;renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap;document.body.appendChild(renderer.domElement);
const scene=new T.Scene(),camera=new T.PerspectiveCamera(47,innerWidth/innerHeight,.1,1400),wrap=false,dep={createGrove,growLevels,createMatureGrove,growTree};
const world=await createLandscape({scene,THREE:T,dependency:dep,seed,biome:'mountain',light,quality:'preview',wrap,distantReliefFactory:makeDistantRelief,distantMaterialFactory:applyDistantMaterial,...(variant==='stands'?{distantStandFactory:o=>createDistantStands({...o,growConifer,growTree})}:{})});
const ref=landscapeField(seed,'mountain',wrap),ray=new T.Raycaster(new T.Vector3(),new T.Vector3(0,-1,0));scene.updateMatrixWorld(true);
let nearError=0,farDiff=0,meshSamples=0,meshError=0;
for(let x of [-40,-20,0,20,40])for(let z of [-60,-30,0,20]){nearError=Math.max(nearError,Math.abs(ref.heightAt(x,z)-world.heightAt(x,z)));ray.ray.origin.set(x,300,z);const hit=ray.intersectObjects(world.walkMeshes,false)[0];if(!hit)throw Error('No gameplay terrain');meshSamples++;}
for(const [x,z] of [[0,-150],[10,-210],[-30,-270],[40,-400],[70,-130],[175,-260],[-100,-450]]){farDiff=Math.max(farDiff,Math.abs(ref.heightAt(x,z)-world.heightAt(x,z)));ray.ray.origin.set(x,500,z);const hit=ray.intersectObjects(world.terrainMeshes,false)[0];if(!hit)throw Error('No far terrain');meshSamples++;meshError=Math.max(meshError,Math.abs(hit.point.y-world.heightAt(x,z)));}
if(nearError!==0||(variant!=='base'&&farDiff<.05))throw Error('Relief corridor changed or no change');
const views=[[0,2.1,9,0,17,-180],[0,4,3,-8,27,-200],[0,12,-20,12,34,-205],[18,24,7,-9,52,-315],[-21,26,-14,16,65,-350]];
window.frame=i=>{const v=views[i];camera.position.set(v[0],v[1],v[2]);camera.lookAt(v[3],v[4],v[5]);world.update(camera,i);renderer.render(scene,camera);return {jpeg:renderer.domElement.toDataURL('image/jpeg',.95).split(',')[1],variant,seed,light,view:i,nearError,farDiff,meshSamples,meshError,counts:world.counts,triangles:renderer.info.render.triangles};};window.ready=true;
