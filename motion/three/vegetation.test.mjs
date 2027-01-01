import test from 'node:test';
import assert from 'node:assert/strict';
import { createVegetationLayer } from './vegetation.mjs';
const stub=()=>{
 const state={added:[],contacts:[],frames:[]};
 const scene={add:x=>state.added.push(x),remove:x=>{state.removed=x}};
 const dependency={createGrass(options){state.options=options;return {group:{name:'field'},update(...a){state.frames.push(a)},dispose(){state.disposed=true}}},createPlantContacts({capacity}){state.capacity=capacity;return {advance(dt,a){state.contacts.push([dt,a])}}}};
 return {state,scene,dependency};
};
test('grass placement uses host ground and excludes paths',()=>{
 const {state,scene,dependency}=stub();const terrain={heightAt:(x,z)=>x+z,isBare:(x,z)=>Math.abs(x)<.75,coverageAt:()=>.7};
 const layer=createVegetationLayer({scene,dependency,terrain,biome:'forest',seed:12});
 assert.equal(layer.enabled,true);assert.equal(state.options.heightAt(1,2),3);assert.equal(state.options.densityAt(.1,2),0);assert.equal(state.options.densityAt(1,2),.7);assert.equal(state.options.seed,12);layer.dispose();assert.equal(state.disposed,true);
});
test('nearest valid actors contact; no grass for unsuitable biome',()=>{
 const {state,scene,dependency}=stub(),terrain={heightAt:()=>0};
 assert.equal(createVegetationLayer({scene,dependency,terrain,biome:'ice',seed:9}).enabled,false);
 assert.equal(state.added.length,0);
 const layer=createVegetationLayer({scene,dependency,terrain,biome:'grassland',seed:9});
 const camera={position:{x:0,z:0}},actors=[10,2,1,3,4,5].map(x=>({id:String(x),x,y:0,z:0,radius:.3,height:1.7}));
 actors.push({id:'invalid',x:0,y:0,z:0,radius:-1,height:1});
 layer.update(camera,1/30,.5,actors);assert.deepEqual(state.contacts[0][1].map(x=>x.id),['1','2','3','4']);
 assert.equal(state.frames.length,1);assert.throws(()=>layer.update(camera,0,.5,actors),RangeError);
});
