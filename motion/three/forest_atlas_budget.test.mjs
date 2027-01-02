import test from 'node:test';import assert from 'node:assert/strict';
import * as T from './vendor/node_modules/three/build/three.module.js';
import {landscapeField} from './landscape.mjs';import {buildCanopyPlan} from './view_forest_plan.mjs';
import {measureSourceBounds,atlasBytes,adviseForestAtlas} from './forest_atlas_budget.mjs';
function fixture(w,h,d){const g=new T.BoxGeometry(w,h,d);g.translate(0,h/2,0);g.computeBoundingBox();return {bounds:g.boundingBox,children:[{geometry:g}]};}
// Geometry fixtures exercise real source vertex measurement. They are NOT native tree model evidence.
const bounds=measureSourceBounds([fixture(14,24,12),fixture(18,24,15),fixture(8,13,8)]);
const view={eye:[0,3,0],target:[0,12,-50],fov:52,aspect:9/16};
const row=(z,model=0)=>({id:'r'+z+':'+model,geometry:'impostor',model,x:0,y:0,z,height:bounds[model].height,yaw:.35,sink:.035});
const run=(rows,views=[view],extra={})=>adviseForestAtlas({mode:'atlas-data-lab-preview',rows,sourceBounds:bounds,views,...extra});
test('measure actual indexed source vertices and exact fixed three-species atlas bytes',()=>{
 assert.equal(bounds[0].height,24);assert.equal(bounds[0].base,0);assert.ok(Math.abs(bounds[0].radius-Math.hypot(7,12,6))<1e-9);assert.equal(atlasBytes([128,128,128]),9830400);assert.equal(atlasBytes([256,256,256]),39321600);assert.throws(()=>atlasBytes([128,256]),/Invalid/);
});
test('dormant guard, deterministic budget and exact memory including scratch',()=>{
 assert.throws(()=>run([row(-80)],undefined,{mode:'production'}),/Dormant/);
 const a=run([row(-160),row(-250,1),row(-400,2)]),b=run([row(-160),row(-250,1),row(-400,2)]);
 assert.deepEqual(a,b);assert.ok(a.best.peakBytes<=72*1024**2);assert.equal(a.best.persistentBytes,atlasBytes(a.best.tiles));assert.equal(a.best.peakBytes,a.best.persistentBytes+12*Math.max(...a.best.tiles)**2);assert.ok(a.qualityHold&&!a.productionEligible);
 assert.equal(run([row(-160)],undefined,{maxMiB:1}).status,'HOLD_MEMORY_BUDGET');
});
test('near plane and excessive pixel footprint remain HOLD even with maximum budget',()=>{
 const c=run([row(-8)],undefined,{maxMiB:256});assert.equal(c.status,'HOLD_UNDERSAMPLED');assert.equal(c.best.under,1);assert.equal(c.best.species[0].maxPx,Infinity);assert.equal(c.best.species[0].unbounded,1);assert.equal(run([]).status,'HOLD_NO_VISIBLE_IMPOSTORS');
 assert.equal(run([row(-500)],undefined,{maxMiB:72,maxTextureSize:640}).best.tiles[0],128);
});
test('fresh real seeded planner data, measured indexed geometry fixture bound per species, not native render',()=>{
 const seed=392867,{trail,heightAt:h}=landscapeField(seed,'forest');
 const views=[{eye:[trail(9)+.3,h(trail(9),9)+1.8,9],target:[trail(-45),h(trail(-45),-45)+3.2,-45],fov:52,aspect:9/16},{eye:[11,h(11,15)+45,15],target:[0,h(0,-245)+16,-245],fov:40,aspect:9/16}];
 const p=buildCanopyPlan({THREE:T,seed,surface:h,trail,views,protectedAreas:views.map(v=>({center:[v.eye[0],v.eye[2]],radius:1.6})),protectedRoutes:[{points:Array.from({length:12},(_,i)=>{let z=17-i*3.4;return [trail(z),z]}),clearance:1.8}]});
 const a=run(p.rows,views),b=run([...p.rows].reverse(),[...views].reverse());assert.deepEqual(a,b);assert.ok(a.best.under<=a.baseline.reduce((n,s)=>n+s.under,0));assert.ok(a.best.peakBytes<=72*1024**2);assert.ok(a.qualityHold&&!a.productionEligible);
 console.log(JSON.stringify({seed,planner:p.counts,baseline:a.baseline,best:a.best,status:a.status,scope:'geometry fixtures; native tree models not provisioned; native scenic quality HOLD'}));
});
