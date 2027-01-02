import assert from 'node:assert/strict';
import {test} from 'node:test';
import {busSamples,roadConfig,roadLateral,BUS_RADIUS,BUS_WHEELBASE} from './bus_motion.mjs';
test('deterministic dry circular bus path, actual separate wheel arc target and Ackermann',()=>{
 const a=busSamples(671492),b=busSamples(671492),c=busSamples(1732887418);
 assert.deepEqual(a,b);assert.notDeepEqual(a,c);assert.equal(a.length,301);
 const cfg=roadConfig(671492);
 for(let i=0;i<a.length;i++){
  let row=a[i];
  assert.equal(row.tick,i);assert.ok(Math.abs(row.theta-row.s/row.turnR)<1e-12);assert.ok(Math.abs(roadLateral(row.position[0],row.position[2],cfg)-cfg.laneOffset)<1e-8);
  const [fl,fr,rl,rr]=row.targets;
  assert.ok(fl.steer>fr.steer&&rl.steer===0&&rr.steer===0);
  for(const w of row.targets){assert.ok(Math.abs(Math.abs(w.spin)*BUS_RADIUS-w.travel)<1e-10);if(w.front)assert.ok(Math.abs(Math.tan(w.steer)-BUS_WHEELBASE/(row.turnR-w.lateral))<1e-12);assert.ok(Math.abs(roadLateral(w.x,w.z,cfg))<3.4);}
  if(i){assert.ok(Math.abs(row.s-a[i-1].s-row.speed/60)<1e-10);assert.ok(Math.abs(row.heave-a[i-1].heave)<.002);}
 }
 assert.throws(()=>busSamples(1,152));
});
