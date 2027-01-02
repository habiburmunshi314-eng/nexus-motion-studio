import test from 'node:test';import assert from 'node:assert/strict';import * as T from './vendor/node_modules/three/build/three.module.js';
import {landscapeField} from './landscape.mjs';import {terrainGridHeight} from './road_extension.mjs';
import {terrainSurfaceWeights,attachTerrainSurface,SURFACE_LAYERS} from './terrain_surface_splat.mjs';
const seed=527641,{trail,heightAt:h,pathPhase,noise}=landscapeField(seed,'forest');
test('normalized path/slope/grass weights and exact trail centre',()=>{
 for(const up of [0,.3,.55,.8,1])for(const patch of [0,.2,.6,1])for(const x of [0,.7,1.1,1.5,7]){const w=terrainSurfaceWeights({x,z:0,up,trailX:0,patch,edgeNoise:.5});assert.ok(w.every(v=>v>=-1e-10&&v<=1));assert.ok(Math.abs(w.reduce((a,b)=>a+b,0)-1)<1e-10)}
 assert.equal(terrainSurfaceWeights({x:0,z:0,up:.3,trailX:0,patch:.2,edgeNoise:.5})[2],1);assert.equal(terrainSurfaceWeights({x:9,z:0,up:.3,trailX:0,patch:.2,edgeNoise:.5})[3],1);
 assert.throws(()=>terrainSurfaceWeights({x:NaN,z:0,up:.3,trailX:0,patch:.2,edgeNoise:.5}));
});
test('actual indexed terrain unchanged after attach; shader hooks and identity guard',()=>{
 const n=229,m=282,verts=[],ids=[];for(let j=0;j<m;j++)for(let i=0;i<n;i++){let x=-228+i*2,z=34-j*2;verts.push(x,h(x,z),z);if(i<n-1&&j<m-1){let k=j*n+i;ids.push(k,k+1,k+n,k+1,k+n+1,k+n)}}
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(verts,3));g.setIndex(ids);g.computeVertexNormals();
 const mesh=new T.Mesh(g,new T.MeshStandardMaterial());mesh.userData.nexusGrid={rows:m,cols:n};mesh.updateMatrixWorld(true);
 const points=Array.from({length:36},(_,i)=>[-35+(i%9)*8,19-Math.floor(i/9)*42]),ray=new T.Raycaster(new T.Vector3(),new T.Vector3(0,-1,0));
 const sample=()=>points.map(([x,z])=>{ray.ray.origin.set(x,1000,z);const hit=ray.intersectObject(mesh,false)[0];assert.ok(hit);return hit.point.y});
 const before=sample(),pos=new Float32Array(g.attributes.position.array),ind=new Uint32Array(g.index.array),old=mesh.material;
 const textures=Object.fromEntries(SURFACE_LAYERS.map(l=>[l,Object.fromEntries(['diff','normal','rough'].map(k=>[k,new T.DataTexture(new Uint8Array([127,127,255,255]),1,1)]))]));
 const a=attachTerrainSurface(T,{meshes:[mesh],textures,pathPhase,mode:'terrain-surface-lab-preview'});assert.ok(a.qualityHold&&!a.productionEligible);assert.deepEqual(g.attributes.position.array,pos);assert.deepEqual(new Uint32Array(g.index.array),ind);assert.deepEqual(sample(),before);
 const shader={vertexShader:'#include <common>\n#include <begin_vertex>',fragmentShader:'#include <common>\n#include <map_fragment>\n#include <roughnessmap_fragment>\n#include <normal_fragment_maps>',uniforms:{}};
 a.material.onBeforeCompile(shader);assert.equal(Object.keys(shader.uniforms).length,14);assert.ok(shader.fragmentShader.includes('textureGrad')&&shader.fragmentShader.includes('nxRockColor')&&shader.fragmentShader.includes('nxfar<.999'));
 const maxError=Math.max(...points.map(([x,z],i)=>Math.abs(terrainGridHeight([mesh],x,z)-before[i])));assert.ok(maxError<.002);
 const counts=[0,0,0,0],sum=[0,0,0,0],attrs=g.attributes.normal;let samples=0;
 for(let i=0;i<g.attributes.position.count;i+=5){const x=g.attributes.position.getX(i),z=g.attributes.position.getZ(i),up=Math.max(0,Math.min(1,attrs.getY(i))),w=terrainSurfaceWeights({x,z,up,trailX:trail(z),patch:.65*noise(x*.12,z*.12)+.35*noise(x*.43+17,z*.43+17),edgeNoise:.5});const k=w.indexOf(Math.max(...w));counts[k]++;w.forEach((v,j)=>sum[j]+=v);samples++}
 assert.ok(counts.every(n=>n>0));
 console.log(JSON.stringify({seed,vertices:pos.length/3,triangles:ind.length/3,rays:points.length,maxError,unchangedGeometry:true,dominantLayerCounts:counts,meanWeights:sum.map(v=>v/samples),samples,shaderSamplerCount:12,scope:'actual indexed terrain CPU/material contract; browser shader/raster not verified'}));
 a.dispose();assert.equal(mesh.material,old);mesh.position.x=1;assert.throws(()=>attachTerrainSurface(T,{meshes:[mesh],textures,pathPhase,mode:'terrain-surface-lab-preview'}),/transform/);
});
