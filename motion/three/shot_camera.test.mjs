import test from 'node:test';
import assert from 'node:assert/strict';
import {compileShotCamera} from './shot_camera.mjs';
const target=[0,1,0],base={focus:target,start:{az:0,el:8,dist:6},end:{az:12,el:8,dist:4.8},frames:61};
const dist=p=>Math.hypot(...p.position.map((x,i)=>x-p.target[i]));
test('push follows eased distance, stable absolute-time replay and holds shot offset',()=>{
 const c=compileShotCamera({...base,clear:()=>true});
 assert.deepEqual(c.offset,{az:0,el:0});
 assert.equal(c.samples,13);
 assert.ok(Math.abs(dist(c.at(0))-6)<1e-9);
 assert.ok(Math.abs(dist(c.at(60))-4.8)<1e-9);
 assert.ok(Math.abs(dist(c.at(30))-5.4)<1e-9);
 const middle=c.at(30);c.at(60);assert.deepEqual(c.at(30),middle);
});
test('stable shot-wide offset avoids obstruction at any sample, not per-frame changes',()=>{
 const c=compileShotCamera({...base,clear:p=>p.position[0]>.25});
 assert.ok(c.offset.az>0);
 for(let i=0;i<61;i++)assert.ok(c.at(i).position[0]>.25);
});
test('fails closed when no complete safe shot or invalid frames',()=>{
 assert.throws(()=>compileShotCamera({...base,clear:()=>false}),/No clear camera/);
 assert.throws(()=>compileShotCamera({...base,frames:1,clear:()=>true}),/Invalid shot/);
});
