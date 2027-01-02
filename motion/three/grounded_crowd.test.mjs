import {test} from 'node:test';import assert from 'node:assert/strict';
import {crowdRoutes,minimumSpacing,createGroundedCrowd} from './grounded_crowd.mjs';
test('thirty-two lanes stay bounded and separate',()=>{const r=crowdRoutes(32);assert.equal(r.length,32);assert.ok(minimumSpacing(r.map(s=>({x:s.laneOffset,z:s.startZ})))>=1.4);assert.ok(r.every(s=>Math.abs(Math.abs(s.endZ-s.startZ)-8)<1e-9&&Math.abs(s.laneOffset)<3.2));assert.throws(()=>crowdRoutes(33));});
test('reject repeat identities and too-narrow route',async()=>{await assert.rejects(createGroundedCrowd({world:{walkMeshes:[{}]},records:[{id:'a',sha256:'a'},{id:'a',sha256:'b'}]}));await assert.rejects(createGroundedCrowd({world:{walkMeshes:[{}],trailHalfWidth:.8},records:[{id:'a',sha256:'a'}]}));});
test('lead is separate from all 32 background paths',()=>{
 const r=crowdRoutes(33,{lead:true,seed:44});assert.equal(r.length,33);assert.equal(r[0].laneOffset,0);
 assert.ok(r.slice(1).every(p=>Math.abs(p.laneOffset)>=1.49&&Math.abs(p.laneOffset)+.55<4.2));
 assert.ok(minimumSpacing(r.map(p=>({x:p.laneOffset,z:p.startZ})))>1.3);
});
