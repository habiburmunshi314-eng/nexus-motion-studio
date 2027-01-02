import test from 'node:test';
import assert from 'node:assert/strict';
import {opticalDepth,fogFactor} from './valley_fog.mjs';
test('zero length and crisp near geometry',()=>{assert.equal(fogFactor(2,2,0),0);assert.ok(fogFactor(2,2,6)<.006);});
test('low valley haze, high peaks separate, distant aerial haze',()=>{assert.ok(fogFactor(2,4,200)>.35);assert.ok(fogFactor(2,150,200)<fogFactor(2,4,200));assert.ok(fogFactor(2,150,600)>fogFactor(2,150,200));});
test('analytic symmetric endpoint integral and stable equal-height case',()=>{assert.equal(opticalDepth(4,120,240),opticalDepth(120,4,240));assert.ok(Math.abs(opticalDepth(7,7,90)-opticalDepth(7,7.00001,90))<1e-6);});
test('finite and guarded invalid inputs',()=>{for(const a of [-1000,0,1000])for(const b of [-1000,0,1000])assert.ok(fogFactor(a,b,500)>=0&&fogFactor(a,b,500)<=1);assert.throws(()=>opticalDepth(0,0,-1));});
