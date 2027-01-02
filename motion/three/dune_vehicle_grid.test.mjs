import {test} from 'node:test';
import assert from 'node:assert/strict';
import * as T from './vendor/node_modules/three/build/three.module.js';
import {createTriangleGrid} from './dune_vehicle_grid.mjs';

test('nonuniform float32 heightfield matches actual indexed triangle raycasts',()=>{
 const axes=[-9,-3,-1,0,.5,2,7,15],grid=createTriangleGrid(T,(x,z)=>Math.sin(x*.3)+Math.cos(z*.24)+.02*x*z,axes);
 const mesh=new T.Mesh(grid.geometry,new T.MeshBasicMaterial()),ray=new T.Raycaster(new T.Vector3(),new T.Vector3(0,-1,0));
 mesh.updateMatrixWorld(true);
 for(const x of [-8.99,-4,-1,0,.31,.5,5,14.9])for(const z of [-8.6,-1.7,0,.21,1.99,9.8]){
  ray.ray.origin.set(x,50,z);const hit=ray.intersectObject(mesh)[0];assert.ok(hit);
  assert.ok(Math.abs(grid.height(x,z)-hit.point.y)<1e-10);
  assert.ok(Math.abs(grid.normal(x,z,new T.Vector3()).length()-1)<1e-12);
 }
 assert.throws(()=>grid.sample(-10,0),/left terrain bounds/);
 assert.throws(()=>createTriangleGrid(T,()=>0,[0,1,1]),/Invalid grid axis/);
 grid.geometry.dispose();mesh.material.dispose();
});
test('heightfield is continuous at internal triangle diagonal and grid edges',()=>{
 const grid=createTriangleGrid(T,(x,z)=>x*x+z*z,[0,1,2,4]),e=1e-8;
 for(const [x,z] of [[.4,.6],[1,1.4],[2,3],[.5,2]])assert.ok(Math.abs(grid.height(x-e,z)-grid.height(x+e,z))<2e-7);
 grid.geometry.dispose();
});
