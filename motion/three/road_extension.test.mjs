import {test} from 'node:test';
import assert from 'node:assert/strict';
import * as T from './vendor/node_modules/three/build/three.module.js';
import {roadLimits,routeCenter,roadCorridor,extensionRows,terrainGridHeight,createRoadExtension} from './road_extension.mjs';
test('continuation meets the exact 98m central surface and markings phase',()=>{
 for(const [end,dir] of [[roadLimits.near,1],[roadLimits.far,-1]]){
  const rows=extensionRows(end,dir);assert.equal(rows.length,141);assert.equal(rows[0][0].x,-4.4);assert.equal(rows[0][8].x,4.4);assert.equal(rows[0][0].z,end);assert.equal(rows[0][4].along,end+25);assert.equal(routeCenter(end).y,0);assert.equal(routeCenter(end).dx,0);assert.ok(Math.abs(rows[140][4].x)>60);assert.ok(roadCorridor(rows[70][4].x,rows[70][4].z).distance<.001);
 }
});
test('exact terrain interpolation agrees with real triangle raycast both grid orientations',()=>{
 for(const reverse of [false,true]){
  const positions=[],g=new T.BufferGeometry();for(const z of [2,0,-2])for(const x of reverse?[2,0,-2]:[-2,0,2])positions.push(x+.1*z,Math.sin(x*.7+z*.4),z);
  const ids=[];for(let j=0;j<2;j++)for(let i=0;i<2;i++){let k=j*3+i;ids.push(k,k+1,k+3,k+1,k+4,k+3);}
  g.setAttribute('position',new T.Float32BufferAttribute(positions,3));g.setIndex(ids);
  const mesh=new T.Mesh(g,new T.MeshBasicMaterial({side:T.DoubleSide}));mesh.userData.nexusGrid={rows:3,cols:3};mesh.updateMatrixWorld(true);
  for(let x=-1.5;x<=1.5;x+=.45)for(let z=-1.5;z<=1.5;z+=.45){const ray=new T.Raycaster(new T.Vector3(x,10,z),new T.Vector3(0,-1,0));assert.ok(Math.abs(terrainGridHeight([mesh],x,z)-ray.intersectObject(mesh)[0].point.y)<1e-6);}
 }
});
