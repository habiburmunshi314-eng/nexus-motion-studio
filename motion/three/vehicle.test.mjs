import {test} from 'node:test';import assert from 'node:assert/strict';
import * as C from './vendor/node_modules/cannon-es/dist/cannon-es.js';
import {createVehicleSimulation} from './vehicle.mjs';
const h=(x,z)=>.05*Math.sin(x*.2)+.04*Math.cos(z*.29)+.13*Math.exp(-(((x-5)/2)**2));
const drive=(sim)=>{let s;for(let i=0;i<=150;i++)s=sim.renderFrame(i,{throttle:i<100?.53:0,steer:i>40&&i<85?.08:0,brake:i>110?.6:0});return s};
test('grounded suspension/steering/rolling and braking on actual heightfield',()=>{const sim=createVehicleSimulation({CANNON:C,heightAt:h});let a=sim.renderFrame(0);assert.equal(a.contacts,4);assert.deepEqual(sim.renderFrame(0),a);let maxGap=0,travel;for(let i=1;i<=150;i++){a=sim.renderFrame(i,{throttle:i<100?.53:0,steer:i>40&&i<85?.08:0,brake:i>110?.6:0});if(i===90){travel=a.position[0];assert.ok(a.speed>2);assert.ok(Math.abs(a.wheels[0].rotation)>8);}for(const w of a.wheels)if(w.contact)maxGap=Math.max(maxGap,Math.abs(w.terrainGap));}assert.ok(travel>4);assert.ok(a.position[0]>7);assert.ok(a.speed<.25);assert.equal(a.contacts,4);assert.ok(maxGap<.025,String(maxGap));assert.throws(()=>sim.renderFrame(100),/monotonic/);sim.dispose()});
test('deterministic fixed-step output',()=>{let a=createVehicleSimulation({CANNON:C,heightAt:h}),b=createVehicleSimulation({CANNON:C,heightAt:h});assert.deepEqual(drive(a),drive(b));a.dispose();b.dispose()});
