import test from 'node:test';import assert from 'node:assert/strict';import * as T from './vendor/node_modules/three/build/three.module.js';
import {bindProp,handMatrix,createCup,propTransformEvidence,reparentPreservingWorld} from './prop_attach.mjs';
function rig(){
 const model=new T.Group(),bone=new T.Bone(),finger=new T.Bone();bone.name='Bip01 R Hand';finger.name='Bip01 R Finger2';finger.position.x=.0956;bone.add(finger);model.add(bone);
 return {model,bone};
}
test('rigid authored grip follows moving hand without changing local contact',()=>{
 const {model,bone}=rig(),prop=createCup(),b=bindProp(model,prop);let max=0;
 for(let i=0;i<12;i++){
  model.position.set(.03*i,.02*i,.014*i);bone.rotation.set(.12*i,-.07*i,.02*i);model.updateMatrixWorld(true);
  const v=propTransformEvidence(b);max=Math.max(max,v.matrixError);assert.ok(v.position.every(Number.isFinite));assert.ok(Math.abs(new T.Quaternion(...v.quaternion).length()-1)<1e-10);
 } assert.ok(max<1e-10);assert.throws(()=>handMatrix(bone,'invalid'));
});
test('world preserving prop pickup attachment and release',()=>{
 const scene=new T.Scene(),parent=new T.Group(),hand=new T.Group(),prop=new T.Mesh(new T.BoxGeometry(.2,.1,.15));scene.add(parent,hand);parent.add(prop);parent.position.set(1,2,3);prop.position.set(.1,.5,.1);parent.rotation.y=.52;hand.position.set(-2,1,2);hand.rotation.z=.8;
 scene.updateMatrixWorld(true);const old=prop.matrixWorld.clone();assert.ok(reparentPreservingWorld(prop,hand)<1e-9);assert.ok(prop.parent===hand);assert.ok(old.elements.every((v,i)=>Math.abs(v-prop.matrixWorld.elements[i])<1e-9));
 hand.rotation.x=.4;hand.updateMatrixWorld(true);const held=prop.matrixWorld.clone();assert.ok(reparentPreservingWorld(prop,scene)<1e-9);assert.ok(held.elements.every((v,i)=>Math.abs(v-prop.matrixWorld.elements[i])<1e-9));assert.throws(()=>reparentPreservingWorld(scene,prop));
});
