import {test} from 'node:test';
import assert from 'node:assert/strict';
import {createGroundedActor} from './locomotion.mjs';
function fixture(warnings=[]){
 const steps=[];let handler,position=0;
 class Ground{constructor(t){this.terrain=t;}}
 const human={warnings,on:(name,fn)=>handler=fn,moveTo(p){this.goal=p;},update(dt){steps.push(dt);position+=dt;if(steps.length===15)handler({side:'left',position:{toArray:()=>[1,0,2]}});},get position(){return {toArray:()=>[0,0,position]}},speed:1};
 return {steps,human,args:{model:{},mapping:{hips:'hip'},terrain:[{}],dependency:{StaticGroundDetector:Ground,createProceduralHuman:()=>human}}};
}
test('deterministic fixed-step frame advancement and contact event collection',()=>{
 const f=fixture();const a=createGroundedActor(f.args);a.moveTo([1,0,2]);const r=a.renderFrame(30);assert.equal(f.steps.length,30);assert.ok(Math.abs(r.position[2]-1)<1e-10);assert.equal(r.contactCount,1);assert.equal(a.contacts[0].frame,15);assert.equal(a.renderFrame(30).frame,30);assert.throws(()=>a.renderFrame(29));
});
test('reject missing terrain or unvalidated rig',()=>{
 const f=fixture(['leg mapping warning']);assert.throws(()=>createGroundedActor(f.args),/unvalidated/);assert.throws(()=>createGroundedActor({...f.args,terrain:[]}));
});
test('reuse static ground detector for every actor in an unchanged scene',()=>{
 const f=fixture();const detector={castDown(){return true}};let received;
 const dep={...f.args.dependency,StaticGroundDetector:class{constructor(){throw Error('Duplicate ground index');}},createProceduralHuman(args){received=args.ground;return f.human;}};
 const a=createGroundedActor({...f.args,dependency:dep,groundDetector:detector});assert.equal(received,detector);a.renderFrame(3);assert.equal(f.steps.length,3);
});
