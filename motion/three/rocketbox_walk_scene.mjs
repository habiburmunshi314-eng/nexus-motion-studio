/** Native fixed-tick authored walk for exact existing textured Rocketbox
 * actor: real trail mesh, continuity, same immutable cast as other routes. */
import * as T from 'three';
import {createCameraVisibility} from './camera_visibility.mjs';
import {createRocketboxClearing} from './rocketbox_environment.mjs';
import {createRocketboxWalk,validWalkPlan} from './rocketbox_walk_cast.mjs';
const pins=await fetch('./rocketbox_pins.json').then(r=>{if(!r.ok)throw Error('Missing exact walking cast pins');return r.json();});
let renderer,scene,camera,world,actor,key,seed,meta;
const identity=q=>JSON.stringify([q.rocketbox_version,q.layout,q.rocketbox_group,q.rocketbox_frames,q.rocketbox_asset,q.rocketbox_clip,q.actor_profile]);
function disposeModel(model){if(!model)return;scene.remove(model);const seen=new Set();model.traverse(o=>{for(const x of [o.geometry,...(Array.isArray(o.material)?o.material:[o.material])])if(x&&!seen.has(x)){for(const v of Object.values(x))if(v?.isTexture&&!seen.has(v)){v.dispose();seen.add(v)}x.dispose?.();seen.add(x)}})}
function disposeAll(){actor=null;const seen=new Set();scene?.traverse(o=>{for(const x of [o.geometry,...(Array.isArray(o.material)?o.material:[o.material])])if(x&&!seen.has(x)){for(const v of Object.values(x))if(v?.isTexture&&!seen.has(v)){v.dispose();seen.add(v)}x.dispose?.();seen.add(x)}});renderer?.dispose();renderer?.domElement.remove();renderer=null;scene=null;world=null;key=null;}
let visibilityProbe=null,lastVisibleDraw=null;
function resetVisibility(){visibilityProbe?.dispose();visibilityProbe=null;lastVisibleDraw=null;}
window.setup=async q=>{lastVisibleDraw=null;
 if(!validWalkPlan(q,pins))throw Error('Unsupported exact walking route');const next=identity(q);
 if(key!==next){
  resetVisibility();
  if(!renderer||seed!==q.layout){
   disposeAll();renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true,powerPreference:'high-performance'});renderer.setSize(innerWidth,innerHeight);renderer.setPixelRatio(1);renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.06;renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFShadowMap;document.body.appendChild(renderer.domElement);scene=new T.Scene();camera=new T.PerspectiveCamera(43,innerWidth/innerHeight,.04,260);seed=q.layout;
   world=await createRocketboxClearing({scene,renderer,seed,basisRoot:window.__rocketboxBasisRoot||'./vendor/node_modules/three/examples/jsm/libs/basis/'});
  }else disposeModel(actor?.model);
  actor=await createRocketboxWalk({scene,ground:world.ground,pins,q,stabilize:true});key=next;
 }
 meta={world:key,actor:actor.id,modelSha256:actor.modelSha256,animSha256:actor.animSha256,asset:q.rocketbox_asset,clip:'walk',correctionMode:'contact-median-v1',...actor.stats,...world.counts};
 return meta;
};
function cameraAt(q,i,row){
 const u=q.frames<2?0:i/(q.frames-1),v=u*u*(3-2*u),h=row.hip;
 const specs={push:[-14,12,5.0,4.3],arc:[-50,35,4.65,4.65],pull:[12,-14,4.3,5.0]},[a,b,c,d]=specs[q.camera],az=T.MathUtils.degToRad(a+(b-a)*v),dist=c+(d-c)*v;
 camera.position.set(h[0]+Math.sin(az)*dist,1.52+.10*v,h[2]+Math.cos(az)*dist);camera.lookAt(h[0],1.075,h[2]);camera.updateMatrixWorld(true);
 let maxX=0,maxY=0,visible=0;
 actor.model.traverse(o=>{if(o.isBone){const p=o.getWorldPosition(new T.Vector3()).project(camera);if(!Number.isFinite(p.x)||p.z<-1||p.z>1)throw Error('Walking actor bone outside camera depth');maxX=Math.max(maxX,Math.abs(p.x));maxY=Math.max(maxY,Math.abs(p.y));visible++;}});
 if(maxX>.90||maxY>.91||visible!==80)throw Error('Walking subject not fully framed '+JSON.stringify({maxX,maxY,visible}));
 return{position:camera.position.toArray(),target:[h[0],1.075,h[2]],maxBoneX:maxX,maxBoneY:maxY,visibleBones:visible};
}
window.drawFrame=(q,i,offset)=>{
 if(identity(q)!==key||!Number.isInteger(i)||i<0||i>=q.frames||!Number.isInteger(offset)||offset!==q.start-q.rocketbox_group)throw Error('Invalid walking frame/offset');
 const row=actor.at(offset+i),cam=cameraAt(q,i,row);renderer.render(scene,camera);lastVisibleDraw={world:key,frame:offset+i,actor:meta.actor};
 return{actor:actor.id,modelSha256:actor.modelSha256,animSha256:actor.animSha256,pos:{x:row.hip[0],y:row.correction,z:row.hip[2]},walk:row,pose:row.pose,cameraProof:cam,triangles:renderer.info.render.triangles,jpeg:renderer.domElement.toDataURL('image/jpeg',.95).split(',')[1]};
};
window.previousRocketboxWalkPose=n=>{lastVisibleDraw=null;return actor.at(n).pose;};
window.advanceRocketboxWalk=n=>{lastVisibleDraw=null;return actor.at(n);};
window.rocketboxWalkAudit=()=>actor.audit();
// Explicit diagnostic; normal export never invokes the extra low-res depth masks.
window.measureRocketboxVisibility=()=>{
 if(!lastVisibleDraw||lastVisibleDraw.world!==key)throw Error('Visibility requires a current native raster before any seek/setup');
 visibilityProbe??=createCameraVisibility(T,renderer,scene,camera,actor.model);
 return {...lastVisibleDraw,...visibilityProbe.measure()};
};
window.ready=true;
