import test from 'node:test';
import assert from 'node:assert/strict';
import {cameraPose,trace,dot,length} from './schwarzschild_ray.mjs';
test('normalized camera orthobasis, finite motion and deterministic frame replay',()=>{
 for(const seed of [718201,1249197,0xffffffff])for(const style of ['push','arc','pull']){
  let prev;
  for(let i=0;i<180;i++){
   const p=cameraPose(seed,i,style);
   assert.deepEqual(p,cameraPose(seed,i,style));assert.ok(Math.abs(length(p.pos)-p.r)<1e-12);
   for(const v of [p.fwd,p.right,p.up])assert.ok(Math.abs(length(v)-1)<1e-12);
   assert.ok(Math.abs(dot(p.fwd,p.right))<1e-12&&Math.abs(dot(p.up,p.right))<1e-12);
   assert.ok(p.r>=25&&p.r<=31&&p.time===i/30);
   if(prev)assert.ok(Math.hypot(...p.pos.map((x,j)=>x-prev.pos[j]))<.15);
   prev=p;
  }
 }
 assert.throws(()=>cameraPose(1,180));assert.throws(()=>cameraPose(1,1,'bad'));
});
test('capture below critical Schwarzschild impact parameter and escape above it',()=>{
 const bcrit=3*Math.sqrt(3)/2;
 for(const seed of [718201,1249197])for(const f of [0,90,179]){
  const p=cameraPose(seed,f),u=b=>Math.tan(Math.asin(b*Math.sqrt(1-1/p.r)/p.r))/p.focal;
  for(const [factor,status] of [[.9,'capture'],[1.1,'escape'],[1.5,'escape']]){
   const a=trace(p,[u(bcrit*factor),0],.01,3);assert.equal(a.status,status);
   assert.ok(a.invariantError<1e-7);
  }
  assert.equal(trace(p,[0,0]).status,'capture');
 }
});
