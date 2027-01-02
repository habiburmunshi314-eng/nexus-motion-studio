import {test} from 'node:test';
import assert from 'node:assert/strict';
import {landscapeField} from './landscape.mjs';
test('site pad is flat, blended to original terrain and excludes vegetation',()=>{
 const original=landscapeField(321,'forest',true);
 const site={x:13,z:-20,hx:9,hz:8,margin:4,y:1.8};
 const world=landscapeField(321,'forest',true,site);
 for(const [x,z] of [[13,-20],[5,-13],[21,-27],[4,-28],[22,-12]]) assert.equal(world.heightAt(x,z),1.8);
 assert.equal(world.heightAt(26,-20),original.heightAt(26,-20));
 assert.equal(world.excluded(13,-20),true);
 assert.equal(world.excluded(1,-20),false);
 assert.ok(Math.abs(world.heightAt(22.001,-20)-1.8)<.001);
});
test('no pad preserves previous field values',()=>{
 const a=landscapeField(321,'forest',true),b=landscapeField(321,'forest',true,null);
 assert.equal(a.heightAt(12,-19),b.heightAt(12,-19));
 assert.equal(a.excluded(12,-19),false);
});
test('spur path joins the site and does not erase unrelated vegetation',()=>{
 const site={x:13,z:-20,hx:9,hz:8,margin:4,y:1.8,spur:{ax:0,az:10,bx:13,bz:-12,width:1.3}};
 const w=landscapeField(321,'forest',true,site);
 assert.ok(w.spurDistance(6.5,-1)<.0001);
 assert.ok(w.spurDistance(0,-20)>9);
 assert.equal(w.isSpur(6.5,-1),true);
 assert.equal(w.isSpur(0,-20),false);
 assert.equal(landscapeField(321,'forest',true).isSpur(6.5,-1),false);
});
