import test from 'node:test';
import assert from 'node:assert/strict';
import {pathToFileURL} from 'node:url';
import {resolve} from 'node:path';
import {measureScenicFraming,requireScenicSequence} from './scenic_camera_gate.mjs';
const T=await import(process.env.NEXUS_THREE_MODULE?pathToFileURL(resolve(process.env.NEXUS_THREE_MODULE)).href:'./vendor/node_modules/three/build/three.module.js');
function fixture(){
 const scene=new T.Scene(),camera=new T.PerspectiveCamera(55,9/16,.1,200);
 camera.position.set(0,3,0);camera.lookAt(0,3,-90);
 const far=new T.Mesh(new T.PlaneGeometry(140,140),new T.MeshBasicMaterial({side:T.DoubleSide}));
 far.position.set(0,3,-90);scene.add(far);
 return {scene,camera,physicalRoots:[far],distantTargets:[far],far};
}
function block(f,x,y,z,w,h){const b=new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({side:T.DoubleSide}));b.position.set(x,y,z);f.scene.add(b);f.physicalRoots.push(b);return b;}
test('actual far mesh visible across screen and center',()=>{
 const f=fixture(),m=measureScenicFraming(T,f);
 assert.equal(m.status,'geometry_preflight_pass');assert.equal(m.metrics.farFraction,1);assert.equal(m.metrics.nearFraction,0);assert.equal(m.renderAuthorized,false);
});
test('foreground catches occlusion even camera has no near physical contact',()=>{
 const f=fixture();block(f,0,3,-3,9,9);
 const m=measureScenicFraming(T,f);
 assert.equal(m.status,'hold');assert.ok(m.reasons.includes('center_foreground_occluded'));assert.equal(m.metrics.farFraction,0);
 // Three geometry plane 3m away would not collide with 0.5m camera capsule.
 assert.ok(m.rays.every(r=>r.distanceM>2.9));
});
test('side accent may frame shot without hiding central distant target',()=>{
 const f=fixture();block(f,-1.7,3,-4,.5,2);
 const m=measureScenicFraming(T,f);
 assert.equal(m.status,'geometry_preflight_pass');assert.ok(m.metrics.farFraction>.7);
});
test('open sky alone does not count as distant scenic target',()=>{
 const f=fixture();f.far.position.set(200,3,-90);
 const m=measureScenicFraming(T,f);
 assert.equal(m.status,'hold');assert.equal(m.metrics.distantTargetHits,0);assert.equal(m.metrics.unhit,m.metrics.samples);
});
test('occluding instanced mesh and camera change are actually evaluated',()=>{
 const f=fixture(),b=new T.InstancedMesh(new T.BoxGeometry(5,5,.2),new T.MeshBasicMaterial(),1);
 const matrix=new T.Matrix4().makeTranslation(0,3,-4);
 b.setMatrixAt(0,matrix);b.instanceMatrix.needsUpdate=true;f.scene.add(b);f.physicalRoots.push(b);
 let r=measureScenicFraming(T,f);assert.equal(r.status,'hold');
 b.setMatrixAt(0,new T.Matrix4().makeTranslation(30,3,-4));b.instanceMatrix.needsUpdate=true;
 b.computeBoundingSphere();
 r=measureScenicFraming(T,f);assert.equal(r.status,'geometry_preflight_pass');
});
test('sampled sequence holds if any representative camera fails',()=>{
 const a=fixture(),b=fixture();block(b,0,3,-3,9,9);
 const r=requireScenicSequence(T,[a,b]);assert.equal(r.status,'hold');assert.equal(r.results.length,2);assert.equal(r.renderAuthorized,false);
 assert.throws(()=>requireScenicSequence(T,[]));
});
test('invalid policy and missing actual target fail closed',()=>{
 const f=fixture();assert.throws(()=>measureScenicFraming(T,{...f,thresholds:{grid:6}}));
 f.far.visible=false;assert.throws(()=>measureScenicFraming(T,f));
});
