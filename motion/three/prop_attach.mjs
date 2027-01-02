/** Original deterministic civilian prop adapter. Palm calibration and grip
 * conventions adapted from ch-bas/rocketbox-threejs src/lib/hands.ts,
 * f0203b991d1ec3267fd05284efdf3f16c5f256f5 (MIT, included notice).
 * No source prop mesh, texture, audio or external services. */
import * as T from './vendor/node_modules/three/build/three.module.js';
export const version='rocketbox-held-cup-v1';
export const boneKey=n=>n.replace(/^.*[|:]/,'').trim().toLowerCase().replace(/[\s_-]+/g,' ');
const M={male:{length:.0956,palm:[.0526,.029,-.0087]},female:{length:.0939,palm:[.0516,.025,-.0123]}};
const BASIS={right:new T.Matrix4().makeBasis(new T.Vector3(-1,0,0),new T.Vector3(0,0,1),new T.Vector3(0,1,0)),left:new T.Matrix4().makeBasis(new T.Vector3(1,0,0),new T.Vector3(0,0,-1),new T.Vector3(0,1,0))};
export const cupSize={radius:.035,height:.10};
// Actual authored drink clip + vertex contact fit for precisely these models only.
export const calibratedCups=Object.freeze({
 Female_Adult_01:Object.freeze({sha256:'7babb8654de360c819570a4e0ebf81484e23e81b00811f5ecd22917986fa83e7',delta:[-.026,-.014,-.010],radius:.027,height:.10,frames:151}),
 Male_Adult_01:Object.freeze({sha256:'3573078d5b3dbb76eb9f3ea17f702324b0df018bacf182680bde04884ea1c183',delta:[-.028,.032,-.022],radius:.032,height:.10,frames:181})
});

export const grip={position:[-.03,.051,.036],rotation:[.2,0,0]};
const vec=v=>Array.isArray(v)&&v.length===3&&v.every(Number.isFinite);
export function findBone(root,key){let out;root.traverse(o=>{if(o.isBone&&boneKey(o.name)===key){if(out)throw Error('Duplicate rig joint');out=o;}});if(!out)throw Error('Missing rig joint '+key);return out;}
export function handMatrix(hand,side='right',pose=grip){
 if(!side||!Object.hasOwn(BASIS,side)||!vec(pose?.position)||!vec(pose?.rotation))throw Error('Invalid grip');
 const sign=side==='left'?-1:1,l=side==='left'?'l':'r',f=hand.children.find(o=>boneKey(o.name)===`bip01 ${l} finger2`),L=f?.position.length();
 if(!Number.isFinite(L)||L<.06||L>.13)throw Error('Unapproved palm size');
 const rig=Math.abs(L-M.male.length)<Math.abs(L-M.female.length)?M.male:M.female,k=L/rig.length;
 const p=new T.Vector3(...pose.position);p.x*=sign;
 const rot=new T.Quaternion().setFromEuler(new T.Euler(...pose.rotation));
 if(sign<0)rot.set(rot.x,-rot.y,-rot.z,rot.w);
 return new T.Matrix4().makeTranslation(rig.palm[0]*k,rig.palm[1]*k,rig.palm[2]*k*sign).multiply(BASIS[side]).multiply(new T.Matrix4().compose(p,rot,new T.Vector3(1,1,1)));
}
export function bindProp(model,prop,side='right',pose=grip,delta=[0,0,0]){
 if(!prop?.isObject3D)throw Error('Missing original prop');
 const hand=findBone(model,`bip01 ${side==='right'?'r':'l'} hand`),holder=new T.Group();holder.name='nexus_held_prop';
 if(!vec(delta)||Math.hypot(...delta)>.064)throw Error('Invalid calibrated grip correction');
 const local=handMatrix(hand,side,pose).multiply(new T.Matrix4().makeTranslation(...delta));local.decompose(holder.position,holder.quaternion,holder.scale);hand.add(holder);holder.add(prop);prop.position.set(0,0,0);prop.quaternion.identity();prop.scale.setScalar(1);
 return {hand,holder,local,prop,side};
}
/** A hollow ceramic/steel mug-like drinking vessel, 10cm tall / 3.5cm radius.
 * Original revolved cross-section, no protected geometry, no liquid claim. */
export function createCup({color=0x345971,radius=cupSize.radius,height=cupSize.height}={}){
 if(radius<.02||radius>.05||height<.07||height>.13)throw Error('Invalid cup dimensions');
 const R=radius,H=height/2,t=.0033;
 const profile=[[0,-H],[R*.82,-H],[R*.96,-H+.003],[R,-H+.009],[R,H-.003],[R-.001,H],[R-t,H],[R-t,H-.006],[R-t,-H+.014],[R*.78,-H+.008],[0,-H+.008]].map(([x,y])=>new T.Vector2(x,y));
 const mesh=new T.Mesh(new T.LatheGeometry(profile,48),new T.MeshStandardMaterial({color,roughness:.32,metalness:.11,side:T.DoubleSide}));mesh.castShadow=mesh.receiveShadow=true;
 return mesh;
}
/** Fixed-clock and hierarchy guarantee, independent of animated hand pose. */
export function propTransformEvidence(binding){
 binding.holder.updateWorldMatrix(true,true);const actual=new T.Matrix4().multiplyMatrices(binding.hand.matrixWorld,binding.local);
 const error=Math.max(...actual.elements.map((x,i)=>Math.abs(x-binding.prop.matrixWorld.elements[i])));
 if(error>1e-8)throw Error('Prop rigid grip changed');
 return {matrixError:error,position:binding.prop.getWorldPosition(new T.Vector3()).toArray(),quaternion:binding.prop.getWorldQuaternion(new T.Quaternion()).toArray()};
}
/** Preserve the world transform exactly when switching parent (e.g. pickup).
 * A caller still needs a separately verified approach/grasp animation. */
export function reparentPreservingWorld(object,newParent){
 if(!object?.isObject3D||!newParent?.isObject3D||object===newParent)throw Error('Invalid parent switch');
 for(let p=newParent;p;p=p.parent)if(p===object)throw Error('Parent cycle');
 object.updateWorldMatrix(true,false);newParent.updateWorldMatrix(true,false);
 const old=object.matrixWorld.clone(),relative=new T.Matrix4().copy(newParent.matrixWorld).invert().multiply(old);
 newParent.add(object);relative.decompose(object.position,object.quaternion,object.scale);object.updateWorldMatrix(true,false);
 const max=Math.max(...old.elements.map((x,i)=>Math.abs(x-object.matrixWorld.elements[i])));
 if(max>1e-6)throw Error('Non-rigid or sheared reparenting');
 return max;
}
/** Independent actual deformed mesh samples belonging primarily to the hand,
 * fingers or jaw/head. The witness uses source vertices, not bone centres. */
export function collectContactMesh(model,side='right'){
 const l=side==='right'?'r':'l',hands=[],face=[],v=new T.Vector3();
 model.traverse(mesh=>{
  if(!mesh.isSkinnedMesh)return;const {position,skinWeight:w,skinIndex:ix}=mesh.geometry.attributes;if(!w||!ix)return;
  const names=mesh.skeleton.bones.map(b=>boneKey(b.name)),hi=[],fi=[];
  for(let i=0;i<position.count;i++){
   let strongest=0;for(let j=1;j<4;j++)if(w.getComponent(i,j)>w.getComponent(i,strongest))strongest=j;
   const name=names[ix.getComponent(i,strongest)];
   if(name===`bip01 ${l} hand`||name.startsWith(`bip01 ${l} finger`))hi.push(i);
   if(name==='bip01 head'||name.includes('jaw'))fi.push(i);
  }
  if(hi.length)hands.push({mesh,indices:hi});if(fi.length)face.push({mesh,indices:fi});
 });
 if(hands.reduce((s,r)=>s+r.indices.length,0)<50||face.reduce((s,r)=>s+r.indices.length,0)<50)throw Error('Insufficient hand/head mesh samples');
 return {hands,face};
}
function sdfCylinder(x,y,z,r,h){
 const a=Math.hypot(x,z)-r,b=Math.abs(y)-h/2;
 return Math.min(Math.max(a,b),0)+Math.hypot(Math.max(a,0),Math.max(b,0));
}
export function cupContactEvidence(binding,m,sizing=cupSize){
 binding.prop.updateWorldMatrix(true,true);const inv=binding.prop.matrixWorld.clone().invert(),v=new T.Vector3();
 let handSamples=0,nearHand=0,minHand=Infinity,maxPen=0,inside=0;
 for(const {mesh,indices} of m.hands)for(const i of indices){
  mesh.getVertexPosition(i,v).applyMatrix4(mesh.matrixWorld).applyMatrix4(inv);const d=sdfCylinder(v.x,v.y,v.z,sizing.radius,sizing.height);
  handSamples++;minHand=Math.min(minHand,Math.abs(d));if(Math.abs(d)<=.009)nearHand++;if(d<0){inside++;maxPen=Math.max(maxPen,-d);}
 }
 let minRim=Infinity,faceSamples=0;
 for(const {mesh,indices} of m.face)for(const i of indices){
  mesh.getVertexPosition(i,v).applyMatrix4(mesh.matrixWorld).applyMatrix4(inv);faceSamples++;
  minRim=Math.min(minRim,Math.hypot(Math.hypot(v.x,v.z)-sizing.radius,v.y-sizing.height/2));
 }
 return {handSamples,nearHand,minHand,maxPen,inside,faceSamples,minRim,...propTransformEvidence(binding)};
}
