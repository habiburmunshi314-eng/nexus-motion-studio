import {test} from 'node:test';
import assert from 'node:assert/strict';
import * as T from './vendor/node_modules/three/build/three.module.js';
import {spectrum,restSample,surfaceSample,makeWaveMesh} from './ocean_spectrum.mjs';
test('JONSWAP amplitude variance and deterministic same seed',()=>{
 const a=spectrum(671492),b=spectrum(671492);assert.deepEqual(a,b);assert.notDeepEqual(a,spectrum(3084314759));assert.ok(Math.abs(4*Math.sqrt(a.variance)-1.3)<1e-12);
});
test('world-space surface inversion and exact analytic normal',()=>{
 const s=spectrum(9);
 for(let t=0;t<8;t+=.5)for(let z=-12;z<12;z+=3)for(let x=-6;x<6;x+=3){
  const w=surfaceSample(s,x,z,t);assert.ok(w.residual<.001);assert.ok(w.jacobian>.45);assert.ok(w.ny>.75);assert.ok(Math.abs(Math.hypot(w.nx,w.ny,w.nz)-1)<1e-12);
 }
});
test('actual displaced triangulated ocean support agrees with same physical wave field',()=>{
 const s=spectrum(8),m=makeWaveMesh(T,s,new T.MeshBasicMaterial({side:T.DoubleSide}));m.update(2);m.mesh.updateMatrixWorld(true);
 for(let x=-4;x<=4;x+=2)for(let z=-12;z<=12;z+=3){const q=new T.Raycaster(new T.Vector3(x,20,z),new T.Vector3(0,-1,0)).intersectObject(m.mesh)[0];assert.ok(q);assert.ok(Math.abs(q.point.y-surfaceSample(s,x,z,2).h)<.10);}
});
