/** Original unbranded fixed-grip phone and actual surface evidence, authored
 * Microsoft Rocketbox MIT Female_Adult_01 phone_talk only. Source 140..210.
 * Proof-stage candidate: does not implement a literal pickup, call or lipsync. */
import * as T from 'three';
import {collectContactMesh,findBone,propTransformEvidence} from './prop_attach.mjs';
export const PHONE=Object.freeze({
 asset:'Female_Adult_01',sha256:'7babb8654de360c819570a4e0ebf81484e23e81b00811f5ecd22917986fa83e7',
 animationSha256:'325d452b39c233d428043fa6ba1b9a17338217e5a92532fdf411c66e390c2a76',clip:'phone_talk',sourceStart:140,frames:71,
 position:[.1161240574503008,.03588864589689617,.014800475134802114],
 quaternion:[-.000011944028234360277,.0068861897137807255,-.0584107989574016,.9982688810204013],
 half:[.058,.0035,.027],outerHalf:[.058,.005,.027]});
export function createHeldPhone(model){
 const hand=findBone(model,'bip01 r hand'),holder=new T.Group();holder.position.fromArray(PHONE.position);holder.quaternion.fromArray(PHONE.quaternion);hand.add(holder);holder.updateMatrix();
 const phone=new T.Group();holder.add(phone);
 const [l,t,w]=PHONE.half.map(x=>2*x),shell=new T.Mesh(new T.BoxGeometry(l,t,w),new T.MeshStandardMaterial({color:0x24282c,metalness:.65,roughness:.31}));phone.add(shell);
 const screen=new T.Mesh(new T.PlaneGeometry(l-.008,w-.008),new T.MeshStandardMaterial({color:0x11171a,roughness:.18,metalness:.25,side:T.DoubleSide}));screen.rotation.x=-Math.PI/2;screen.position.y=t/2+.0002;phone.add(screen);
 const back=new T.Mesh(new T.BoxGeometry(.013,.0008,.013),new T.MeshStandardMaterial({color:0x34383b,metalness:.3,roughness:.42}));back.position.set(l/2-.011,-t/2-.0003,-w/2+.010);phone.add(back);
 const lens=new T.Mesh(new T.CylinderGeometry(.004,.004,.001,16),new T.MeshStandardMaterial({color:0x111616,roughness:.15,metalness:.4}));lens.position.copy(back.position);lens.position.y-=.0005;phone.add(lens);
 const bounds=new T.Box3();for(const child of phone.children){child.updateMatrix();child.geometry.computeBoundingBox();bounds.union(child.geometry.boundingBox.clone().applyMatrix4(child.matrix));}
 for(const v of [bounds.min,bounds.max])if([v.x,v.y,v.z].some((x,i)=>Math.abs(x)>PHONE.outerHalf[i]+1e-7))throw Error('Actual phone exceeds conservative contact envelope');
 return{hand,holder,local:holder.matrix.clone(),prop:phone,side:'right',contacts:collectContactMesh(model,'right'),bounds};
}
function sdf(v){const a=Math.abs(v.x)-PHONE.outerHalf[0],b=Math.abs(v.y)-PHONE.outerHalf[1],c=Math.abs(v.z)-PHONE.outerHalf[2];return Math.hypot(Math.max(0,a),Math.max(0,b),Math.max(0,c))+Math.min(Math.max(a,b,c),0);}
export function heldPhoneEvidence(binding){
 binding.prop.updateWorldMatrix(true,true);const inv=binding.prop.matrixWorld.clone().invert(),v=new T.Vector3();let near=0,hPen=0,fPen=0,handGap=Infinity,faceGap=Infinity,handCount=0,faceCount=0;
 for(const {mesh,indices} of binding.contacts.hands)for(const k of indices){mesh.getVertexPosition(k,v).applyMatrix4(mesh.matrixWorld).applyMatrix4(inv);const s=sdf(v);near+=Number(Math.abs(s)<.009);hPen=Math.max(hPen,-s);handGap=Math.min(handGap,Math.abs(s));handCount++;}
 for(const {mesh,indices} of binding.contacts.face)for(const k of indices){mesh.getVertexPosition(k,v).applyMatrix4(mesh.matrixWorld).applyMatrix4(inv);const s=sdf(v);fPen=Math.max(fPen,-s);faceGap=Math.min(faceGap,Math.abs(s));faceCount++;}
 const rigid=propTransformEvidence(binding);
 if(handCount!==522||faceCount!==2097||near<20||hPen>.004||fPen>.002||faceGap>.025||handGap>.004||rigid.matrixError>1e-8)throw Error('Actual held-phone surface/rigid fit failed');
 return{near,hPen,fPen,handGap,faceGap,handCount,faceCount,...rigid};
}
