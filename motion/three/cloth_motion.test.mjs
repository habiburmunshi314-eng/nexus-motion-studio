import assert from 'node:assert/strict';
import {createHangingCloth} from './cloth_motion.mjs';
const proof=[];
for(const seed of [3,8]){
 const opts={seed,sphere:{x:0,y:1.6,z:.48,radius:.36}},s=createHangingCloth(opts),frames=[],last=new Float64Array(s.positions);
 let stretch=0,pin=0,ground=Infinity,sphere=Infinity,maxFlap=0;
 for(let i=0;i<=600;i++){s.seek(i);const m=s.metric();assert.ok(m.finite);stretch=Math.max(stretch,m.maxStretch);pin=Math.max(pin,m.maxPin);ground=Math.min(ground,m.minGround);sphere=Math.min(sphere,m.minSphere);maxFlap=Math.max(maxFlap,m.zRange);if(i%150===0)frames.push(m)}
 assert.ok(stretch<.065,'stretch < 6.5%');assert.equal(pin,0);assert.ok(ground>=0);assert.ok(sphere>=.00799);assert.ok(maxFlap>.4);
 const same=createHangingCloth(opts);same.seek(211);same.seek(600);assert.deepEqual(s.positions,same.positions);
 proof.push({seed,ticks:601,maxStretch:stretch,maxPin:pin,minGround:ground,minSphere:sphere,maxFlap,exactSeek:true,frames});
}
const floor=createHangingCloth({seed:5,top:1.66,wind:1});let floorMin=Infinity;for(let i=0;i<=600;i++){floor.seek(i);floorMin=Math.min(floorMin,floor.metric().minGround)}assert.ok(floorMin>=.006-1e-8);assert.ok(floorMin<.007);
console.log(JSON.stringify({proof,floor:{ticks:601,minGround:floorMin}},null,2));
