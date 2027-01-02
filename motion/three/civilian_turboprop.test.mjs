import assert from 'node:assert/strict';
import {test} from 'node:test';
import {flightSamples,AIRCRAFT_PIN,AIRCRAFT_BYTES} from './civilian_turboprop.mjs';
test('exact repeatable 60 Hz path, 151 shot frames, separate script seeds',()=>{
 const a=flightSamples(671492),b=flightSamples(671492),c=flightSamples(1732887418);
 assert.deepEqual(a,b);assert.notDeepEqual(a,c);assert.equal(a.length,301);
 assert.equal(AIRCRAFT_PIN.length,64);assert.equal(AIRCRAFT_BYTES,1325728);
 for(let i=1;i<a.length;i++){
  const p=a[i-1],r=a[i],d=Math.hypot(r.x-p.x,r.z-p.z);
  assert.equal(r.tick,p.tick+1);assert.ok(Math.abs(r.t-r.tick/60)<1e-8);
  assert.ok(Math.abs(d-r.speed/60)<1e-8);
  assert.ok(Math.abs(r.bank)<.07 && Math.abs(r.pitch)<.018);
  assert.ok(Math.abs(r.controls.propeller_L+r.controls.propeller_R)<1e-8);
  for(const k of ['aileron_L','aileron_R','elevator_L','elevator_R','rudder'])assert.ok(Math.abs(r.controls[k])<.04);
 }
 assert.throws(()=>flightSamples(-1));assert.throws(()=>flightSamples(1,500));
});
