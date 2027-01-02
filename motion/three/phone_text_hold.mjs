/** Original unbranded fixed-grip phone and actual surface evidence, authored
 * Microsoft Rocketbox MIT Female_Adult_01 phone_text only. Source 90..190.
 * Proof-stage candidate: does not implement a literal pickup, call or lipsync. */
import * as T from 'three';
import {collectContactMesh,findBone,propTransformEvidence,boneKey} from './prop_attach.mjs';
export const TEXT_PHONE=Object.freeze({
 asset:'Female_Adult_01',sha256:'7babb8654de360c819570a4e0ebf81484e23e81b00811f5ecd22917986fa83e7',
 animationSha256:'325d452b39c233d428043fa6ba1b9a17338217e5a92532fdf411c66e390c2a76',clip:'phone_text',sourceStart:90,frames:101,
 position:[0.11037738110406942, 0.024032446334135364, 0.029959273279461997],
 quaternion:[-0.004046052852419135, 0.05598968550529197, 0.07677779601111104, 0.995466701910722],
 half:[.058,.0035,.027],outerHalf:[.058,.005,.027]});
export function createTextPhone(model){
 const hand=findBone(model,'bip01 r hand'),holder=new T.Group();holder.position.fromArray(TEXT_PHONE.position);holder.quaternion.fromArray(TEXT_PHONE.quaternion);hand.add(holder);holder.updateMatrix();
 const phone=new T.Group();holder.add(phone);
 const [l,t,w]=TEXT_PHONE.half.map(x=>2*x),shell=new T.Mesh(new T.BoxGeometry(l,t,w),new T.MeshStandardMaterial({color:0x24282c,metalness:.65,roughness:.31}));phone.add(shell);
 const screen=new T.Mesh(new T.PlaneGeometry(l-.008,w-.008),new T.MeshStandardMaterial({color:0x11171a,roughness:.18,metalness:.25,side:T.DoubleSide}));screen.rotation.x=-Math.PI/2;screen.position.y=t/2+.0002;phone.add(screen);
 const back=new T.Mesh(new T.BoxGeometry(.013,.0008,.013),new T.MeshStandardMaterial({color:0x34383b,metalness:.3,roughness:.42}));back.position.set(l/2-.011,-t/2-.0003,-w/2+.010);phone.add(back);
 const lens=new T.Mesh(new T.CylinderGeometry(.004,.004,.001,16),new T.MeshStandardMaterial({color:0x111616,roughness:.15,metalness:.4}));lens.position.copy(back.position);lens.position.y-=.0005;phone.add(lens);
 const bounds=new T.Box3();for(const child of phone.children){child.updateMatrix();child.geometry.computeBoundingBox();bounds.union(child.geometry.boundingBox.clone().applyMatrix4(child.matrix));}
 for(const v of [bounds.min,bounds.max])if([v.x,v.y,v.z].some((x,i)=>Math.abs(x)>TEXT_PHONE.outerHalf[i]+1e-7))throw Error('Actual phone exceeds conservative contact envelope');
 const thumb=[],other=[];let thumbCount=0,otherCount=0;
 model.traverse(mesh=>{if(!mesh.isSkinnedMesh)return;
  const {position,skinIndex:ix,skinWeight:w}=mesh.geometry.attributes,names=mesh.skeleton.bones.map(b=>boneKey(b.name)),ti=[],oi=[];
  for(let i=0;i<position.count;i++){let best=0;for(let j=1;j<4;j++)if(w.getComponent(i,j)>w.getComponent(i,best))best=j;const k=names[ix.getComponent(i,best)];
   if(/^bip01 r finger0[12]?$/.test(k))ti.push(i);
   if(k!=='bip01 r hand'&&!k.startsWith('bip01 r finger'))oi.push(i);}
  if(ti.length){thumb.push({mesh,indices:ti});thumbCount+=ti.length;}if(oi.length){other.push({mesh,indices:oi});otherCount+=oi.length;}
 });
 if(thumbCount!==85||otherCount<4000)throw Error('Exact phone-text thumb/body samples missing');
 return{hand,holder,local:holder.matrix.clone(),prop:phone,side:'right',contacts:collectContactMesh(model,'right'),bounds,thumb,other,thumbCount,otherCount,head:findBone(model,'bip01 head')};
}
function sdf(v){const a=Math.abs(v.x)-TEXT_PHONE.outerHalf[0],b=Math.abs(v.y)-TEXT_PHONE.outerHalf[1],c=Math.abs(v.z)-TEXT_PHONE.outerHalf[2];return Math.hypot(Math.max(0,a),Math.max(0,b),Math.max(0,c))+Math.min(Math.max(a,b,c),0);}
export function textPhoneEvidence(binding){
 binding.prop.updateWorldMatrix(true,true);const inv=binding.prop.matrixWorld.clone().invert(),v=new T.Vector3();let near=0,hPen=0,fPen=0,handGap=Infinity,faceGap=Infinity,handCount=0,faceCount=0;
 for(const {mesh,indices} of binding.contacts.hands)for(const k of indices){mesh.getVertexPosition(k,v).applyMatrix4(mesh.matrixWorld).applyMatrix4(inv);const s=sdf(v);near+=Number(Math.abs(s)<.009);hPen=Math.max(hPen,-s);handGap=Math.min(handGap,Math.abs(s));handCount++;}
 for(const {mesh,indices} of binding.contacts.face)for(const k of indices){mesh.getVertexPosition(k,v).applyMatrix4(mesh.matrixWorld).applyMatrix4(inv);const s=sdf(v);fPen=Math.max(fPen,-s);faceGap=Math.min(faceGap,Math.abs(s));faceCount++;}
 let thumbScreenGap=Infinity,thumbPoint=null,otherPen=0;
 for(const {mesh,indices} of binding.thumb)for(const k of indices){mesh.getVertexPosition(k,v).applyMatrix4(mesh.matrixWorld).applyMatrix4(inv);
  // Actual screen plane, not body volume; nearest above-screen thumb point.
  if(v.y<.0015)continue;
  const s=Math.hypot(Math.max(Math.abs(v.x)-.054,0),Math.max(Math.abs(v.z)-.023,0),v.y-.0037);
  if(s<thumbScreenGap){thumbScreenGap=s;thumbPoint=v.toArray();}
 }
 for(const {mesh,indices} of binding.other)for(const k of indices){mesh.getVertexPosition(k,v).applyMatrix4(mesh.matrixWorld).applyMatrix4(inv);otherPen=Math.max(otherPen,-sdf(v));}
 const headLocal=binding.head.getWorldPosition(new T.Vector3()).applyMatrix4(inv),screenTowardHead=headLocal.y/headLocal.length();
 const rigid=propTransformEvidence(binding);
 // Matrix-world grip witness remains exact. Three's rotation extraction
 // can carry tiny non-unit numerical drift from interpolated source rigs.
 // Emit canonical unit quaternion, and retain/reject raw magnitude drift.
 const rawQuaternionNormError=Math.abs(rigid.quaternion.reduce((n,x)=>n+x*x,0)-1);
 if(!Number.isFinite(rawQuaternionNormError)||rawQuaternionNormError>4e-6)throw Error('Unverified raw device orientation magnitude');
 rigid.quaternion=new T.Quaternion(...rigid.quaternion).normalize().toArray();
 if(handCount!==522||faceCount!==2097||near<40||hPen>.0045||fPen>.001||otherPen>.002||faceGap<.08||handGap>.004||thumbScreenGap>.015||!thumbPoint||screenTowardHead<.65||rigid.matrixError>1e-8)throw Error('Actual held-phone surface/rigid fit failed');
 return{near,hPen,fPen,otherPen,handGap,faceGap,thumbScreenGap,thumbPoint,screenTowardHead,thumbCount:binding.thumbCount,otherCount:binding.otherCount,handCount,faceCount,rawQuaternionNormError,...rigid};
}
/** Explicit upper-body device shot, not whole-body framing. Actual model head,
 * hands, and all non-leg bones plus the rendered phone geometry are checked. */
export function textPhoneCameraProof(camera,model,binding,sourceFrame){
 if(!Number.isInteger(sourceFrame)||sourceFrame<TEXT_PHONE.sourceStart||sourceFrame>=TEXT_PHONE.sourceStart+TEXT_PHONE.frames)throw Error('Unverified phone-text source frame');
 const u=(sourceFrame-TEXT_PHONE.sourceStart)/(TEXT_PHONE.frames-1),az=-1.0-u*.28;
 camera.position.set(Math.sin(az)*2.25,1.75,Math.cos(az)*2.25);camera.lookAt(0,1.28,0);camera.updateMatrixWorld(true);
 let count=0,maxBoneX=0,maxBoneY=0;
 model.traverse(o=>{if(!o.isBone||/^bip01 [lr] (?:toe0|foot|calf|thigh)$/.test(boneKey(o.name)))return;const p=o.getWorldPosition(new T.Vector3()).project(camera);if(!Number.isFinite(p.x)||p.z< -1||p.z>1)throw Error('Upper-body depth failed');count++;maxBoneX=Math.max(maxBoneX,Math.abs(p.x));maxBoneY=Math.max(maxBoneY,Math.abs(p.y));});
 const box=new T.Box3().setFromObject(binding.prop,true),points=[];
 for(const x of [box.min.x,box.max.x])for(const y of [box.min.y,box.max.y])for(const z of [box.min.z,box.max.z])points.push(new T.Vector3(x,y,z).project(camera));
 const maxX=Math.max(...points.map(p=>Math.abs(p.x))),maxY=Math.max(...points.map(p=>Math.abs(p.y))),widthFraction=(Math.max(...points.map(p=>p.x))-Math.min(...points.map(p=>p.x)))/2,heightFraction=(Math.max(...points.map(p=>p.y))-Math.min(...points.map(p=>p.y)))/2;
 const head=binding.head.getWorldPosition(new T.Vector3()).project(camera),hand=binding.hand.getWorldPosition(new T.Vector3()).project(camera);
 if(count!==72||maxBoneX>.94||maxBoneY>.94||maxX>.98||maxY>.98||Math.max(widthFraction,heightFraction)<.04||head.z< -1||head.z>1||hand.z< -1||hand.z>1||Math.abs(head.x)>.9||Math.abs(head.y)>.9||Math.abs(hand.x)>.94||Math.abs(hand.y)>.94||points.some(p=>p.z< -1||p.z>1))throw Error('Phone-text camera proof failed '+JSON.stringify({count,maxBoneX,maxBoneY,maxX,maxY,widthFraction,heightFraction}));
 return{position:camera.position.toArray(),target:[0,1.28,0],visibleBones:count,maxBoneX,maxBoneY,propProjection:{framing:'upper-body-device-v1',maxX,maxY,widthFraction,heightFraction,headX:Math.abs(head.x),headY:Math.abs(head.y),handX:Math.abs(hand.x),handY:Math.abs(hand.y)}};
}
