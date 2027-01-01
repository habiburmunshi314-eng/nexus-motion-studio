import {test} from 'node:test';
import assert from 'node:assert/strict';
import {createActor} from './actors.mjs';
function fixture(){
  const scene={add(){},remove(){}};
  class Mat{constructor(opts){this.opts=opts;}dispose(){}}
  const THREE={MeshStandardMaterial:Mat,DoubleSide:2};
  const calls=[];
  const group={position:{set(...args){this.xyz=args}},rotation:{},traverse(){}};
  const dependency={todaysGarments:()=>1,createPerson:(words,opts)=>{
    calls.push(words);return {group,move:(name)=>({travels:name==='walk'?1.2:0}),update(t){group.t=t},dispose(){}}
  }};
  return {scene,THREE,dependency,calls,group};
}
const profile={id:'stable',seed:413,height_m:1.8,female:false,age:28,build:1,skin:0xb88061,hair:0x34291a,wardrobe:'modern_neutral',shirt:0x334c60,trousers:0x35302b,hair_style:'short'};
test('same profile keeps identity, full clothes and footwear',()=>{
 const a=fixture(),b=fixture();createActor({...a,profile});createActor({...b,profile});assert.deepEqual(a.calls[0],b.calls[0]);assert.equal(a.calls[0].wears.at(-1).cut,'shoes');
 const c=fixture();createActor({...c,profile:{...profile,seed:414,id:'different',wardrobe:'historical'}});assert.equal(c.calls[0].wears.at(-1).cut,'boots');assert.notEqual(a.calls[0].seed,c.calls[0].seed);
});
test('fixed-step position and action reuse, refuses unverified actions',()=>{
 const f=fixture(),a=createActor({...f,profile});assert.equal(a.setAction('walk'),1.2);a.frame(2,null,{x:1,y:0,z:3,yaw:0});assert.deepEqual(f.group.position.xyz,[1,0,5.4]);a.frame(1,null,{x:1,y:0,z:3,yaw:0});assert.deepEqual(f.group.position.xyz,[1,0,4.2]);assert.throws(()=>a.setAction('unknown'));assert.throws(()=>a.frame(-1));
});
