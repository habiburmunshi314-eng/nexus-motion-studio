import {test} from 'node:test';import assert from 'node:assert/strict';
import {crowdRoutes,minimumSpacing,createGroundedCrowd} from './grounded_crowd.mjs';
test('thirty-two lanes stay bounded and separate',()=>{const r=crowdRoutes(32);assert.equal(r.length,32);assert.ok(minimumSpacing(r.map(s=>({x:s.laneOffset,z:s.startZ})))>=1.4);assert.ok(r.every(s=>Math.abs(Math.abs(s.endZ-s.startZ)-8)<1e-9&&Math.abs(s.laneOffset)<3.2));assert.throws(()=>crowdRoutes(33));});
test('reject repeat identities and too-narrow route',async()=>{await assert.rejects(createGroundedCrowd({world:{walkMeshes:[{}]},records:[{id:'a',sha256:'a'},{id:'a',sha256:'b'}]}));await assert.rejects(createGroundedCrowd({world:{walkMeshes:[{}],trailHalfWidth:.8},records:[{id:'a',sha256:'a'}]}));});
test('lead is separate from all 32 background paths',()=>{
 const r=crowdRoutes(33,{lead:true,seed:44});assert.equal(r.length,33);assert.equal(r[0].laneOffset,0);
 assert.ok(r.slice(1).every(p=>Math.abs(p.laneOffset)>=1.49&&Math.abs(p.laneOffset)+.55<4.2));
 assert.ok(minimumSpacing(r.map(p=>({x:p.laneOffset,z:p.startZ})))>1.3);
});
test('pedestrian gait uses shorter reach and varied deterministic start phases',()=>{
 const a=crowdRoutes(33,{lead:true,seed:175021059}),b=crowdRoutes(33,{lead:true,seed:175021059});
 assert.deepEqual(a,b);assert.equal(a[0].startDelay,0);
 assert.ok(a.every(r=>r.stepLength===.50&&r.stepFrequency===1.85&&r.walkSpeed>=.83&&r.walkSpeed<=.99));
 assert.ok(new Set(a.slice(1).map(r=>r.startDelay)).size>=8);
});
