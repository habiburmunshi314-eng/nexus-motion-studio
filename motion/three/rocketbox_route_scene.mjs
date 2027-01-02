/** Native renderer setup/draw/seek adapter, immutable stationary gesture. */
import * as T from 'three';
import {createCameraVisibility} from './camera_visibility.mjs';
import {createRocketboxCast,validRocketboxPlan,identity,boneKey} from './rocketbox_cast.mjs';
import {createRocketboxClearing} from './rocketbox_environment.mjs';
import {textPhoneCameraProof} from './phone_text_hold.mjs';
import {createDoorContext,doorCalibration} from './door_contact.mjs';
const pins=await fetch('./rocketbox_pins.json').then(r=>{if(!r.ok)throw Error('Missing pinned cast manifest');return r.json();});
let renderer,scene,camera,world,actor,key,seed,shotQ,meta,doorContext,doorMode,backdropMode,deviceMode;
function disposeModel(model){
 if(!model)return;scene.remove(model);const done=new Set();model.traverse(o=>{for(const m of [o.geometry,...(Array.isArray(o.material)?o.material:[o.material])])if(m&&!done.has(m)){for(const v of Object.values(m))if(v?.isTexture&&!done.has(v)){v.dispose();done.add(v);}m.dispose?.();done.add(m);}});
}
function dispose(){
 actor=null;doorContext=null;const done=new Set();scene?.traverse(o=>{for(const m of [o.geometry,...(Array.isArray(o.material)?o.material:[o.material])])if(m&&!done.has(m)){for(const v of Object.values(m))if(v?.isTexture&&!done.has(v)){v.dispose();done.add(v);}m.dispose?.();done.add(m);}});
 renderer?.dispose();renderer?.domElement.remove();renderer=null;scene=null;world=null;key=null;
}
let visibilityProbe=null,lastVisibleDraw=null;
function resetVisibility(){visibilityProbe?.dispose();visibilityProbe=null;lastVisibleDraw=null;}
window.setup=async q=>{lastVisibleDraw=null;
 if(!validRocketboxPlan(q,pins))throw Error('Unsupported verified stationary Rocketbox scene');
 const wantedBackdrop=q.rocketbox_background_depth==='woodland-backdrop-v1';
 if(q.rocketbox_background_depth!=null&&(!wantedBackdrop||!['wave','phone_talk'].includes(q.rocketbox_clip)))throw Error('Unverified distant actor backdrop');
 const next=identity(q);
 if(key!==next||backdropMode!==wantedBackdrop){
  resetVisibility();
  if(!renderer||seed!==q.layout||doorMode!==(q.rocketbox_clip==='knock_door')||deviceMode!==(q.rocketbox_clip==='phone_text')||backdropMode!==wantedBackdrop){
   dispose();renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true,powerPreference:'high-performance'});renderer.setSize(innerWidth,innerHeight);renderer.setPixelRatio(1);renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.06;renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFShadowMap;document.body.appendChild(renderer.domElement);scene=new T.Scene();camera=new T.PerspectiveCamera(43,innerWidth/innerHeight,.04,260);
   seed=q.layout;doorMode=q.rocketbox_clip==='knock_door';deviceMode=q.rocketbox_clip==='phone_text';backdropMode=wantedBackdrop;world=await createRocketboxClearing({scene,renderer,seed,backgroundDepth:backdropMode,basisRoot:window.__rocketboxBasisRoot||'./vendor/node_modules/three/examples/jsm/libs/basis/'});
   // Knock camera faces the opposite direction from the wave/talk camera.
   // Rotate all actual terrain/vegetation meshes to keep the wooded backdrop,
   // while preserving the level trail and the same pinned CC0 geometry.
   if(doorMode||deviceMode){for(const o of scene.children)if(o.isMesh)o.rotation.y-=Math.PI/2;scene.updateMatrixWorld(true);}
  }else {disposeModel(actor?.model);disposeModel(doorContext?.door);doorContext=null;}
  if(doorMode)doorContext=createDoorContext(scene,doorCalibration[q.rocketbox_asset]);actor=await createRocketboxCast({scene,ground:world.ground,pins,q,doorMesh:doorContext?.front});key=next;
 }
 shotQ=q;
 meta={world:key,actor:actor.id,modelSha256:actor.modelSha256,animSha256:actor.animSha256,asset:q.rocketbox_asset,clip:q.rocketbox_clip,...actor.stats,...world.counts,...(actor.propMeta?{prop:actor.propMeta}:{})};
 return meta;
};
function cameraAt(q,i,row){
 if(actor.heldTextPhone)return textPhoneCameraProof(camera,actor.model,actor.heldTextPhone,row.propEvidence.sourceFrame);
 const u=q.frames<2?0:i/(q.frames-1),v=u*u*(3-2*u);
 const specs={push:[-8,7,5.15,4.25],arc:[-22,21,4.85,4.85],pull:[8,-8,4.25,5.15]},[a,b,c,d]=specs[q.camera],az=T.MathUtils.degToRad(a+(b-a)*v),dist=c+(d-c)*v;
 const phoneClose=!!actor.heldPhone;
 if(phoneClose){const a=-.68-(row.frame/70)*.12;camera.position.set(Math.sin(a)*2.45,1.63,Math.cos(a)*2.45);}
 else if(doorContext){
 const doorSpecs={push:[-126,-112,4.85,4.25],arc:[-135,-116,4.65,4.65],pull:[-112,-126,4.25,4.85]},[da,db,dc,dd]=doorSpecs[q.camera],faz=T.MathUtils.degToRad(da+(db-da)*v),fd=dc+(dd-dc)*v;
 camera.position.set(Math.sin(faz)*fd,1.58+.08*v,Math.cos(faz)*fd);
 }else camera.position.set(Math.sin(az)*dist,1.48+.10*v,Math.cos(az)*dist);const target=[0,phoneClose?1.25:1.075,0];camera.lookAt(...target);camera.updateMatrixWorld(true);
 let maxX=0,maxY=0,visible=0;
 actor.model.traverse(o=>{if(o.isBone&&(!phoneClose||!/^bip01 [lr] (?:toe0|foot|calf|thigh)$/.test(boneKey(o.name)))){const p=o.getWorldPosition(new T.Vector3()).project(camera);if(!Number.isFinite(p.x)||p.z< -1||p.z>1)throw Error('Actor bone outside camera depth');maxX=Math.max(maxX,Math.abs(p.x));maxY=Math.max(maxY,Math.abs(p.y));visible++;}});
 if(maxX>.90||maxY>.91||visible!==(phoneClose?72:80))throw Error('Gesture not fully framed '+JSON.stringify({maxX,maxY,visible}));
 let propProjection;
 if(actor.held){const box=new T.Box3().setFromObject(actor.held.prop,true),points=[];
 for(const x of [box.min.x,box.max.x])for(const y of [box.min.y,box.max.y])for(const z of [box.min.z,box.max.z])points.push(new T.Vector3(x,y,z).project(camera));
 const px=Math.max(...points.map(p=>Math.abs(p.x))),py=Math.max(...points.map(p=>Math.abs(p.y))),height=(Math.max(...points.map(p=>p.y))-Math.min(...points.map(p=>p.y)))/2;
 if(px>.98||py>.98||height<.012||points.some(p=>p.z< -1||p.z>1))throw Error('Held cup outside verified camera');
 propProjection={maxX:px,maxY:py,heightFraction:height};
 }
 if(phoneClose){
 const box=new T.Box3().setFromObject(actor.heldPhone.prop,true),points=[];
 for(const x of [box.min.x,box.max.x])for(const y of [box.min.y,box.max.y])for(const z of [box.min.z,box.max.z])points.push(new T.Vector3(x,y,z).project(camera));
 const px=Math.max(...points.map(p=>Math.abs(p.x))),py=Math.max(...points.map(p=>Math.abs(p.y))),height=(Math.max(...points.map(p=>p.y))-Math.min(...points.map(p=>p.y)))/2;
 const head=new T.Vector3(...row.head).project(camera),hand=new T.Vector3(...row.hands[1]).project(camera);
 if(px>.98||py>.98||height<.035||points.some(p=>p.z< -1||p.z>1)||Math.abs(head.x)>.85||Math.abs(head.y)>.85||Math.abs(hand.x)>.90||Math.abs(hand.y)>.90)throw Error('Held phone upper-body view invalid');
 propProjection={maxX:px,maxY:py,heightFraction:height,framing:'upper-body-phone-v1',headX:Math.abs(head.x),headY:Math.abs(head.y),handX:Math.abs(hand.x),handY:Math.abs(hand.y)};
 }
 if(doorContext){
 const cal=actor.doorCal,p=new T.Vector3(cal.x,1.53,cal.z),lo=new T.Vector3(cal.x,0,cal.z),hi=new T.Vector3(cal.x,2.06,cal.z),cp=p.project(camera),a=lo.project(camera),b=hi.project(camera),heightFraction=Math.abs(b.y-a.y)/2;
 if(Math.abs(cp.x)>.90||Math.abs(cp.y)>.90||cp.z< -1||cp.z>1||heightFraction<.35||heightFraction>.98||camera.position.z>=cal.z)throw Error('Door contact region outside verified view');
 const hp=new T.Vector3(...row.propEvidence.rightPoint).project(camera);
 if(Math.abs(hp.x)>.95||Math.abs(hp.y)>.95||hp.z< -1||hp.z>1)throw Error('Actual knocking hand outside camera');
 propProjection={maxX:Math.abs(cp.x),maxY:Math.abs(cp.y),heightFraction,contactDepth:cp.z,frontView:true,handX:Math.abs(hp.x),handY:Math.abs(hp.y),handDepth:hp.z};
 }
 return{position:camera.position.toArray(),target,maxBoneX:maxX,maxBoneY:maxY,visibleBones:visible,...(propProjection?{propProjection}:{})};
}
window.drawFrame=(q,i,offset)=>{
 if(!shotQ||identity(q)!==key||backdropMode!==(q.rocketbox_background_depth==='woodland-backdrop-v1')||!Number.isInteger(i)||i<0||i>=q.frames||!Number.isInteger(offset)||offset!==q.start-q.rocketbox_group)throw Error('Invalid immutable gesture frame or offset');
 const row=actor.at(offset+i),cam=cameraAt(q,i,row);renderer.render(scene,camera);lastVisibleDraw={world:key,frame:offset+i,actor:meta.actor};
 return{...(backdropMode?{backgroundDepth:'woodland-backdrop-v1'}:{}),actor:actor.id,modelSha256:actor.modelSha256,animSha256:actor.animSha256,pos:{x:0,y:row.correction,z:0},rocketbox:row,pose:row.pose,cameraProof:cam,triangles:renderer.info.render.triangles,jpeg:renderer.domElement.toDataURL('image/jpeg',.95).split(',')[1]};
};
window.previousRocketboxPose=n=>{lastVisibleDraw=null;return actor.at(n).pose;};
window.advanceRocketbox=n=>{lastVisibleDraw=null;return actor.at(n);};
// Explicit diagnostic; normal export never invokes the extra low-res depth masks.
window.measureRocketboxVisibility=()=>{
 if(!lastVisibleDraw||lastVisibleDraw.world!==key)throw Error('Visibility requires a current native raster before any seek/setup');
 visibilityProbe??=createCameraVisibility(T,renderer,scene,camera,actor.model);
 return {...lastVisibleDraw,...visibilityProbe.measure()};
};
window.ready=true;
