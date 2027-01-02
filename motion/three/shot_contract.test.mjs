import {test} from 'node:test';
import assert from 'node:assert/strict';
import {eligibleShot,worldKey,actorPosition,cameraPosition,gaitCameraPosition} from './shot_contract.mjs';
import {landscapeField} from './landscape.mjs';
const base={scene:'walk',location:'forest',layout:12,light:'day',wet:false,crowd_count:0,frames:51,camera:'push',actor_profile:{id:'hero'}};
test('reject misleading or unverified scenes',()=>{assert.ok(eligibleShot(base));for(const changes of [{scene:'truck'},{scene:'plane'},{location:'city'},{wet:true},{crowd_count:5},{light:'night'},{actor_profile:null}])assert.ok(!eligibleShot({...base,...changes}));});
test('world key preserves identity at cuts, changes with story and setting',()=>{assert.equal(worldKey(base),worldKey({...base,camera:'arc',frames:180}));assert.notEqual(worldKey(base),worldKey({...base,actor_profile:{id:'other'}}));assert.notEqual(worldKey(base),worldKey({...base,location:'mountain'}));});
test('seeded terrain deterministic, planted positions match height',()=>{const a=landscapeField(8),b=landscapeField(8),c=landscapeField(9);for(const [x,z] of [[0,0],[1,-17],[20,-125],[40,-330]])assert.equal(a.heightAt(x,z),b.heightAt(x,z));assert.notEqual(a.heightAt(5,-130),c.heightAt(5,-130));let p=actorPosition(a,1,2);assert.equal(p.y,a.heightAt(p.x,p.z));assert.equal(p.z,5);for(const style of ['push','arc','pull']){const {eye,target}=cameraPosition(a,p,style,.5,true);assert.ok(eye.every(Number.isFinite));assert.ok(target.every(Number.isFinite));assert.ok(eye[1]-a.heightAt(eye[0],eye[2])>1.5);}});
test('grounded gait cameras stay in clear trail corridor, varied front and rear',()=>{
 const w=landscapeField(3325628955,'forest',true);
 for(const z of [12,7,1,-3,-15]){const p={x:w.trail(z),y:w.heightAt(w.trail(z),z),z};
  for(const s of ['push','arc','pull','run'])for(const f of [0,.5,1]){
   const a=gaitCameraPosition(w,p,s,f);assert.ok(Math.abs(a.eye[0]-w.trail(a.eye[2]))<=2.25);
   assert.ok(a.eye[1]-w.heightAt(a.eye[0],a.eye[2])>=1.6);
   assert.equal(a.target[0],p.x);
   assert.ok(s==='push'?a.eye[2]>p.z:a.eye[2]<p.z);
  }
 }
});
