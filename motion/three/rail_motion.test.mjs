import test from 'node:test';
import assert from 'node:assert/strict';
import {railState,railRadii,crank} from './rail_motion.mjs';
test('fixed 60Hz civilian train traction, positive acceleration, bounded speed and no forward slip',()=>{
 for(const seed of [671492,1732887418,1,2,3]){
  const rows=railState(seed);
  assert.equal(rows.length,301);
  for(let i=1;i<rows.length;i++){
   const now=rows[i],prev=rows[i-1];
   assert.ok(now.speed>prev.speed&&now.speed<7);
   assert.ok(now.pull<=140000&&now.pull<=65e3*9.81*.3&&now.pull*now.speed<=1200000);
   assert.ok(Math.abs(now.distance-prev.distance-now.speed/60)<1e-11);
   assert.ok(Math.abs((now.theta-prev.theta)*railRadii.driver-(now.distance-prev.distance))<1e-11);
  }
 }
});
test('both coupled driver crank and connecting rod have fixed throw and length',()=>{
 for(let i=0;i<601;i++){
  for(const side of ['L','R']){
   const v=crank(i*.1,side);
   assert.ok(Math.abs(Math.hypot(v.y,v.z)-Math.hypot(.233345,.233345))<1e-11);
   assert.ok(Math.abs(v.actual-v.length)<1e-11);
   assert.ok(v.crossZ>2.4&&v.crossZ<3.5);
  }
 }
});
