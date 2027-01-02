/** Native renderer setup/draw/seek adapter, immutable stationary gesture. */
import * as T from 'three';
import {createRocketboxCast,validRocketboxPlan,identity} from './rocketbox_cast.mjs';
import {createRocketboxClearing} from './rocketbox_environment.mjs';
const pins=await fetch('./rocketbox_pins.json').then(r=>{if(!r.ok)throw Error('Missing pinned cast manifest');return r.json();});
let renderer,scene,camera,world,actor,key,seed,shotQ,meta;
function disposeModel(model){
 if(!model)return;scene.remove(model);const done=new Set();model.traverse(o=>{for(const m of [o.geometry,...(Array.isArray(o.material)?o.material:[o.material])])if(m&&!done.has(m)){for(const v of Object.values(m))if(v?.isTexture&&!done.has(v)){v.dispose();done.add(v);}m.dispose?.();done.add(m);}});
}
function dispose(){
 actor=null;const done=new Set();scene?.traverse(o=>{for(const m of [o.geometry,...(Array.isArray(o.material)?o.material:[o.material])])if(m&&!done.has(m)){for(const v of Object.values(m))if(v?.isTexture&&!done.has(v)){v.dispose();done.add(v);}m.dispose?.();done.add(m);}});
 renderer?.dispose();renderer?.domElement.remove();renderer=null;scene=null;world=null;key=null;
}
window.setup=async q=>{
 if(!validRocketboxPlan(q,pins))throw Error('Unsupported verified stationary Rocketbox scene');
 const next=identity(q);
 if(key!==next){
  if(!renderer||seed!==q.layout){
   dispose();renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true,powerPreference:'high-performance'});renderer.setSize(innerWidth,innerHeight);renderer.setPixelRatio(1);renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.06;renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFShadowMap;document.body.appendChild(renderer.domElement);scene=new T.Scene();camera=new T.PerspectiveCamera(43,innerWidth/innerHeight,.04,260);
   seed=q.layout;world=await createRocketboxClearing({scene,renderer,seed,basisRoot:window.__rocketboxBasisRoot||'./vendor/node_modules/three/examples/jsm/libs/basis/'});
  }else disposeModel(actor?.model);
  actor=await createRocketboxCast({scene,ground:world.ground,pins,q});key=next;
 }
 shotQ=q;
 meta={world:key,actor:actor.id,modelSha256:actor.modelSha256,animSha256:actor.animSha256,asset:q.rocketbox_asset,clip:q.rocketbox_clip,...actor.stats,...world.counts,...(actor.propMeta?{prop:actor.propMeta}:{})};
 return meta;
};
function cameraAt(q,i){
 const u=q.frames<2?0:i/(q.frames-1),v=u*u*(3-2*u);
 const specs={push:[-8,7,5.15,4.25],arc:[-22,21,4.85,4.85],pull:[8,-8,4.25,5.15]},[a,b,c,d]=specs[q.camera],az=T.MathUtils.degToRad(a+(b-a)*v),dist=c+(d-c)*v;
 camera.position.set(Math.sin(az)*dist,1.48+.10*v,Math.cos(az)*dist);camera.lookAt(0,1.075,0);camera.updateMatrixWorld(true);
 let maxX=0,maxY=0,visible=0;
 actor.model.traverse(o=>{if(o.isBone){const p=o.getWorldPosition(new T.Vector3()).project(camera);if(!Number.isFinite(p.x)||p.z< -1||p.z>1)throw Error('Actor bone outside camera depth');maxX=Math.max(maxX,Math.abs(p.x));maxY=Math.max(maxY,Math.abs(p.y));visible++;}});
 if(maxX>.90||maxY>.91||visible!==80)throw Error('Gesture not fully framed '+JSON.stringify({maxX,maxY,visible}));
 let propProjection;
 if(actor.held){const box=new T.Box3().setFromObject(actor.held.prop,true),points=[];
 for(const x of [box.min.x,box.max.x])for(const y of [box.min.y,box.max.y])for(const z of [box.min.z,box.max.z])points.push(new T.Vector3(x,y,z).project(camera));
 const px=Math.max(...points.map(p=>Math.abs(p.x))),py=Math.max(...points.map(p=>Math.abs(p.y))),height=(Math.max(...points.map(p=>p.y))-Math.min(...points.map(p=>p.y)))/2;
 if(px>.98||py>.98||height<.012||points.some(p=>p.z< -1||p.z>1))throw Error('Held cup outside verified camera');
 propProjection={maxX:px,maxY:py,heightFraction:height};
 }
 return{position:camera.position.toArray(),target:[0,1.075,0],maxBoneX:maxX,maxBoneY:maxY,visibleBones:visible,...(propProjection?{propProjection}:{})};
}
window.drawFrame=(q,i,offset)=>{
 if(!shotQ||identity(q)!==key||!Number.isInteger(i)||i<0||i>=q.frames||!Number.isInteger(offset)||offset!==q.start-q.rocketbox_group)throw Error('Invalid immutable gesture frame or offset');
 const row=actor.at(offset+i),cam=cameraAt(q,i);renderer.render(scene,camera);
 return{actor:actor.id,modelSha256:actor.modelSha256,animSha256:actor.animSha256,pos:{x:0,y:row.correction,z:0},rocketbox:row,pose:row.pose,cameraProof:cam,triangles:renderer.info.render.triangles,jpeg:renderer.domElement.toDataURL('image/jpeg',.95).split(',')[1]};
};
window.previousRocketboxPose=n=>actor.at(n).pose;
window.advanceRocketbox=n=>actor.at(n);
window.ready=true;
