import test from 'node:test';import assert from 'node:assert/strict';
import {generateEdgeHabitat,overlapsEdgeHabitat} from './forest_edge_microhabitat.mjs';
const input={seed:248671,bounds:{xmin:-90,xmax:90,zmin:-120,zmax:25},trail:z=>Math.sin(z*.04),surface:(x,z)=>.035*x+.02*z,
 footRatios:[.16,.15,.09],safe:(x,z,r)=>Math.abs(x-Math.sin(z*.04))>r+1.8,seat:r=>({sink:.035}),mode:'edge-habitat-lab-preview'};
test('deterministic stable path candidates and measured envelope spacing',()=>{
 const a=generateEdgeHabitat(input),b=generateEdgeHabitat(input);assert.deepEqual(a,b);assert.notDeepEqual(a,generateEdgeHabitat({...input,seed:248672}));assert.ok(a.rows.length>12&&a.qualityHold&&!a.productionEligible);
 for(const [i,p] of a.rows.entries()){assert.ok(input.safe(p.x,p.z,p.foot));assert.ok(Math.abs(p.x-input.trail(p.z))-p.foot>=2.8-1e-8);for(const q of a.rows.slice(i+1))assert.ok(Math.hypot(p.x-q.x,p.z-q.z)>=Math.max(7.4,p.foot+q.foot+.65)-1e-8);}
 const p=a.rows[0];assert.ok(overlapsEdgeHabitat(p.x,p.z,.8,10.6,a.rows));assert.ok(!overlapsEdgeHabitat(900,900,.8,10.6,a.rows));
});
test('no route, terrain or actual physical root callback bypass',()=>{
 assert.equal(generateEdgeHabitat({...input,safe:()=>false}).rows.length,0);
 assert.equal(generateEdgeHabitat({...input,seat:()=>null}).rows.length,0);
 assert.equal(generateEdgeHabitat({...input,surface:()=>NaN}).rows.length,0);
 const a=generateEdgeHabitat({...input,seat:()=>({sink:-1})});assert.equal(a.rows.length,0);assert.ok(a.rejected.root>0);
 assert.throws(()=>generateEdgeHabitat({...input,mode:'production'}),/Dormant/);
});
