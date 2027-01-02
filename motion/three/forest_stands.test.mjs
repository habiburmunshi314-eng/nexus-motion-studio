import test from 'node:test';
import assert from 'node:assert/strict';
import {scatterStands,hashCell} from './forest_stands.mjs';
const h=(x,z)=>18+Math.sin(x*.02)*4+Math.cos(z*.035)*7,trail=z=>.6*Math.sin(z*.07);
test('hash is stable and seed-linked',()=>{assert.equal(hashCell(4,-6,92),hashCell(4,-6,92));assert.notEqual(hashCell(4,-6,92),hashCell(4,-6,93));});
test('stand scatter preserves corridor and budgets, deterministic for multiple seeds',()=>{
 const anchors=[{at:[21,h(21,-80),-80]},{at:[-33,h(-33,-114),-114]}];
 const a=scatterStands(671492,h,trail,anchors),b=scatterStands(1043709334,h,trail,anchors);
 assert.deepEqual(a,scatterStands(671492,h,trail,anchors));assert.notDeepEqual(a,b);
 for(const rows of [a,b]){assert.ok(rows.length>=250&&rows.length<=1150);assert.ok(new Set(rows.map(p=>p.species)).size===2);
  for(const p of rows){assert.ok(p.z<=-42&&Math.abs(p.x-trail(p.z))>=6.2);assert.ok(anchors.every(q=>Math.hypot(q.at[0]-p.x,q.at[2]-p.z)>=4.4));assert.ok(Math.abs(p.y+.08-h(p.x,p.z))<1e-6);assert.ok(p.scale>=.51&&p.scale<=.96);}}
 assert.equal(scatterStands(6,()=>220,trail).length,0);assert.equal(scatterStands(6,(x,z)=>x*1.1,trail).length,0);
});
