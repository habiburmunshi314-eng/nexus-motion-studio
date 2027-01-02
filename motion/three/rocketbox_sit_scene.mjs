import * as T from 'three';
import {createCameraVisibility} from './camera_visibility.mjs';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {exactBytes,boneKey} from './rocketbox_cast.mjs';
import {createRocketboxClearing} from './rocketbox_environment.mjs';
const pins=await fetch('./rocketbox_pins.json').then(r=>r.json());
let scene,renderer,camera,world,model,tracks,byKey,bones,sourceBones,groups,chair,modelID,spec,bindPelvis,srcPelvis,hipScale,restPose,seatFit,key,meta,currentSeed;
const v=new T.Vector3(),k=o=>boneKey(o.name);

const VERSION='rocketbox-sit-idle-v1';
function valid(q){const a=q?.actor_profile,r=pins.models[q?.rocketbox_asset];return q?.rocketbox_version===VERSION&&q.rocketbox_clip==='sit_idle'&&q.scene==='forest'&&q.location==='forest'&&q.light==='day'&&q.wet===false&&q.parked===true&&q.crowd_count===0&&q.action==='default'&&!q.rocketbox_prop&&!q.rocketbox_source_start&&!q.stationary_version&&!q.stationary_track&&!q.gait&&!q.gait_track&&!q.textured_lead&&!q.tevy_forest&&a&&/^[a-f0-9]{16}$/.test(a.id)&&Number.isInteger(a.age)&&a.age>=18&&a.age<=65&&typeof a.female==='boolean'&&(a.female?'female':'male')===r?.sex&&a.wardrobe==='modern_neutral'&&q.rocketbox_asset==='Male_Adult_01'&&Number.isInteger(q.layout)&&q.layout>=0&&q.layout<=0xffffffff&&Number.isInteger(q.rocketbox_frames)&&q.rocketbox_frames===118&&Number.isInteger(q.rocketbox_group)&&q.rocketbox_group>=0&&Number.isInteger(q.start)&&q.start>=q.rocketbox_group&&Number.isInteger(q.frames)&&q.frames>0&&q.start+q.frames<=q.rocketbox_group+q.rocketbox_frames&&['push','arc','pull'].includes(q.camera)}
const identity=q=>JSON.stringify([q.rocketbox_version,q.layout,q.rocketbox_group,q.rocketbox_frames,q.rocketbox_asset,q.rocketbox_clip,q.actor_profile]);
function dispose(root){const seen=new Set;root?.traverse(o=>{for(const x of [o.geometry,...(Array.isArray(o.material)?o.material:[o.material])])if(x&&!seen.has(x)){for(const v of Object.values(x))if(v?.isTexture&&!seen.has(v)){v.dispose();seen.add(v)}x.dispose?.();seen.add(x)}})}
async function loadActor(asset,seed){
 if(!renderer||currentSeed!==seed){dispose(scene);renderer?.dispose();renderer?.domElement.remove();model=null;chair=null;renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});renderer.setSize(innerWidth,innerHeight);renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.06;renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFShadowMap;document.body.appendChild(renderer.domElement);scene=new T.Scene();currentSeed=seed;camera=new T.PerspectiveCamera(42,innerWidth/innerHeight,.04,260);world=await createRocketboxClearing({scene,renderer,seed,basisRoot:window.__rocketboxBasisRoot||'./vendor/node_modules/three/examples/jsm/libs/basis/'});}
 if(model){scene.remove(model);dispose(model)}if(chair){scene.remove(chair);dispose(chair)}chair=null;
 const s=pins.models[asset],a=pins.animations[s.sex],loader=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);await MeshoptDecoder.ready;
 const [g,anims]=await Promise.all([exactBytes('./assets/rocketbox/',s).then(x=>loader.parseAsync(x,'./assets/rocketbox/')),exactBytes('./assets/rocketbox/',a).then(x=>loader.parseAsync(x,'./assets/rocketbox/'))]);
 model=g.scene;scene.add(model);model.updateMatrixWorld(true);modelID=asset;byKey=new Map();bones=[];sourceBones=new Map();groups={left:[],right:[],seat:[]};
 model.traverse(o=>{if(o.isBone){byKey.set(k(o),o);bones.push(o)}if(o.isMesh){o.castShadow=true;o.receiveShadow=true;o.frustumCulled=false;}});
 anims.scene.traverse(b=>{sourceBones.set(k(b),b)});
 restPose=bones.map(b=>[b.position.clone(),b.quaternion.clone()]);bindPelvis=byKey.get('bip01 pelvis').position.clone();srcPelvis=sourceBones.get('bip01 pelvis').position.clone();hipScale=bindPelvis.y/srcPelvis.y;
 for(const side of ['left','right']){
  const l=side[0],ankle=byKey.get('bip01 '+l+' foot').getWorldPosition(new T.Vector3());
  model.traverse(m=>{if(!m.isSkinnedMesh)return;const {position:p,skinIndex:ix,skinWeight:w}=m.geometry.attributes;let valid=[];for(let i=0;i<p.count;i++){let best=0;for(let j=1;j<4;j++)if(w.getComponent(i,j)>w.getComponent(i,best))best=j;const name=k(m.skeleton.bones[ix.getComponent(i,best)]);if(!['foot','calf','toe0'].map(n=>'bip01 '+l+' '+n).includes(name))continue;m.getVertexPosition(i,v).applyMatrix4(m.matrixWorld);if(v.y<=ankle.y+.008)valid.push(i);}if(valid.length)groups[side].push([m,valid]);});
 }
 model.traverse(m=>{if(!m.isSkinnedMesh)return;const {position:p,skinIndex:ix,skinWeight:w}=m.geometry.attributes;let selected=[];for(let i=0;i<p.count;i++){const ns=[];for(let j=0;j<4;j++)if(w.getComponent(i,j)>.25)ns.push(k(m.skeleton.bones[ix.getComponent(i,j)]));if(ns.some(n=>/bip01 (pelvis|[lr] thigh)/.test(n)))selected.push(i);}if(selected.length)groups.seat.push([m,selected]);});
 tracks={};spec={};
 for(const clip of anims.animations.filter(c=>['sit_down_chair','sit_chair_idle','stand_up_chair'].includes(c.name))){
  let maxRestAngle=0;tracks[clip.name]=clip.tracks.map(t=>{const n=t.name.lastIndexOf('.'),name=boneKey(t.name.slice(0,n)),target=byKey.get(name),rest=sourceBones.get(name),prop=t.name.slice(n+1);if(!target||!rest)throw Error('Missing mapped joint '+name);maxRestAngle=Math.max(maxRestAngle,target.quaternion.angleTo(rest.quaternion));return {target,prop,interpolant:t.createInterpolant()};});spec[clip.name]={duration:clip.duration,tracks:clip.tracks.length,maxRestAngle};
 }
 let triangles=0,skinned=0;model.traverse(o=>{if(o.isMesh)triangles+=(o.geometry.index?.count||o.geometry.attributes.position.count)/3;if(o.isSkinnedMesh)skinned++});const expected=s.sex==='male'?[2.9000000953674316,56,36.099998474121094,57]:[4.900000095367432,60,33.233333587646484,61];if(spec.sit_down_chair.tracks!==expected[1]||Math.abs(spec.sit_down_chair.duration-expected[0])>1e-6||spec.sit_chair_idle.tracks!==expected[3]||Math.abs(spec.sit_chair_idle.duration-expected[2])>1e-6||Math.max(...Object.values(spec).map(v=>v.maxRestAngle))>.025||bones.length!==s.bones||triangles!==s.triangles||skinned<2||hipScale<.9||hipScale>1.1)throw Error('Pinned actor mesh and rig mismatch');return {asset,modelSha256:s.sha256,animSha256:a.sha256,triangles,skinned,bones:bones.length,hipScale,spec,vertexCounts:Object.fromEntries(Object.entries(groups).map(([s,g])=>[s,g.reduce((t,a)=>t+a[1].length,0)]))};
};
function points(group){const r=[];for(const [m,ids] of group)for(const i of ids){m.getVertexPosition(i,v).applyMatrix4(m.matrixWorld);r.push(v.toArray());}return r;}
function minPoint(arr){return arr.reduce((a,b)=>b[1]<a[1]?b:a);}
function apply(name,t,dy=0,dz=0){for(let j=0;j<bones.length;j++){bones[j].position.copy(restPose[j][0]);bones[j].quaternion.copy(restPose[j][1])}for(const {target,prop,interpolant} of tracks[name]){const a=interpolant.evaluate(t);if(prop==='position')target.position.set(bindPelvis.x+(a[0]-srcPelvis.x)*hipScale,bindPelvis.y+(a[1]-srcPelvis.y)*hipScale,bindPelvis.z+(a[2]-srcPelvis.z)*hipScale);else target.quaternion.fromArray(a).normalize();}model.position.set(0,dy,dz);model.updateMatrixWorld(true);}
function measure(name,t,dy=0){
 apply(name,t,dy);const hip=byKey.get('bip01 pelvis').getWorldPosition(new T.Vector3()).toArray(),p=points(groups.seat),left=minPoint(points(groups.left)),right=minPoint(points(groups.right));
 const seatback=p.filter(a=>Math.abs(a[0]-hip[0])<.20&&Math.abs(a[2]-hip[2])<.20);return {name,t,hip,left,right,seatMin:minPoint(seatback),seatLowest:p.filter(a=>a[1]<minPoint(seatback)[1]+.018&&Math.abs(a[2]-hip[2])<.20),pose:bones.flatMap(b=>[...b.position.toArray(),...b.quaternion.toArray()].map(x=>Math.round(x*10000)))};
};
const ray=new T.Raycaster(new T.Vector3(),new T.Vector3(0,-1,0));
function rayY(mesh,x,y,z){ray.ray.origin.set(x,y+2,z);const hit=ray.intersectObject(mesh,false)[0];if(!hit)throw Error('Actual support ray did not intersect mesh');return hit.point.y}
function moveFor(name,t,dz){apply(name,t,0,dz);const low=[minPoint(points(groups.left)),minPoint(points(groups.right))];const gap=low.map(p=>p[1]-rayY(world.ground,...p));const dy=-Math.min(...gap);model.position.y=dy;model.updateMatrixWorld(true);return dy}
function allVertices(){const r=[];model.traverse(m=>{if(!m.isSkinnedMesh)return;for(let i=0;i<m.geometry.attributes.position.count;i++){m.getVertexPosition(i,v).applyMatrix4(m.matrixWorld);r.push(v.toArray())}});return r}
function fitChair(){
 const t=spec.sit_down_chair.duration;moveFor('sit_down_chair',t,0);const hip=byKey.get('bip01 pelvis').getWorldPosition(new T.Vector3()).toArray(),cx=hip[0],cz=hip[2]-.025,w=.50,d=.40;
 const inside=p=>Math.abs(p[0]-cx)<=w/2&&Math.abs(p[2]-cz)<=d/2;
 const patch=points(groups.seat).filter(inside);const floor=minPoint(patch)[1],top=floor+.002;
 chair=new T.Group();scene.add(chair);
 const mat=new T.MeshStandardMaterial({color:0x6b4b32,roughness:.78}),upholstery=new T.MeshStandardMaterial({color:0x56695b,roughness:.91});
 function box(w,h,d,x,y,z,material){const o=new T.Mesh(new T.BoxGeometry(w,h,d),material);o.position.set(x,y,z);o.castShadow=true;o.receiveShadow=true;chair.add(o);return o;}
 const pad=box(w,.055,d,cx,top-.0275,cz,upholstery);
 for(const sx of [-1,1])for(const sz of [-1,1])box(.045,top-.055,.045,cx+sx*(w/2-.035),(top-.055)/2,cz+sz*(d/2-.035),mat);
 const backZ=cz-d/2-.09;for(const sx of [-1,1])box(.042,.43,.045,cx+sx*(w/2-.035),top+.20,backZ,mat);
 box(w,.15,.045,cx,top+.31,backZ,mat);scene.updateMatrixWorld(true);
 seatFit={cx,cz,w,d,top,pad,backZ,hipZ:hip[2]};return {cx,cz,w,d,top,backZ,hipZ:hip[2],basis:'actual final pose underside'};
};
function sample(name,t){
 const f=seatFit,dz=name==='sit_down_chair'?0:f.hipZ,dy=moveFor(name,t,dz);
 const hip=byKey.get('bip01 pelvis').getWorldPosition(new T.Vector3()).toArray();
 const foot={};for(const s of ['left','right']){const p=minPoint(points(groups[s])),gy=rayY(world.ground,...p);foot[s]={point:p,groundY:gy,gap:p[1]-gy}}
 const inside=p=>Math.abs(p[0]-f.cx)<=f.w/2&&Math.abs(p[2]-f.cz)<=f.d/2;
 const patch=points(groups.seat).filter(inside),point=patch.length?minPoint(patch):null,compression=point?Math.max(0,Math.min(.020,f.top-point[1]-.002)):0;
 const padTop=f.top-compression,padBottom=f.top-.055;f.pad.scale.y=(padTop-padBottom)/.055;f.pad.position.y=(padTop+padBottom)*.5;f.pad.updateMatrixWorld(true);
 const seatY=point?rayY(f.pad,...point):null,gap=point?point[1]-seatY:null;
 const body=allVertices();const slab=body.filter(p=>inside(p)&&p[1]>padBottom&&p[1]<padTop-.002),penetration=slab.length?padTop-minPoint(slab)[1]:0;
 const hardHits=chair.children.filter(o=>o!==f.pad).map(o=>{const b=new T.Box3().setFromObject(o);b.expandByScalar(-.001);return body.filter(p=>b.containsPoint(new T.Vector3(...p))).length});
 const backHits=body.filter(p=>Math.abs(p[0]-f.cx)<f.w/2&&Math.abs(p[2]-f.backZ)<.025&&p[1]>f.top+.23&&p[1]<f.top+.39).length;
 const row={name,t,hip,dy,foot,seat:{point,seatY,gap,samples:patch.length,contact:point?patch.filter(p=>Math.abs(p[1]-seatY)<.015).length:0,compression,padTop,padBottom,penetration,backHits,hardHits},pose:bones.flatMap(b=>[...b.position.toArray(),...b.quaternion.toArray()].map(x=>Math.round(x*10000)))};
 
 return row;
};

function cameraAt(q,i,hip){const u=q.frames<2?0:i/(q.frames-1),v=u*u*(3-2*u),specs={push:[14,6,4.3,3.7],arc:[-16,14,4.05,4.05],pull:[6,-12,3.7,4.3]},[a,b,c,d]=specs[q.camera],az=T.MathUtils.degToRad(a+(b-a)*v),dist=c+(d-c)*v;camera.position.set(Math.sin(az)*dist,1.34+.08*v,hip[2]+Math.cos(az)*dist);camera.lookAt(0,.92,hip[2]+.17);camera.updateMatrixWorld(true);let maxX=0,maxY=0;for(const b of bones){const p=b.getWorldPosition(new T.Vector3()).project(camera);if(!Number.isFinite(p.x)||p.z<-1||p.z>1)throw Error('Seated subject outside camera depth');maxX=Math.max(maxX,Math.abs(p.x));maxY=Math.max(maxY,Math.abs(p.y));}if(maxX>.83||maxY>.9)throw Error('Seated subject outside safe framing');return{position:camera.position.toArray(),target:[0,.92,hip[2]+.17],maxBoneX:maxX,maxBoneY:maxY,visibleBones:bones.length};}
let visibilityProbe=null,lastVisibleDraw=null;
function resetVisibility(){visibilityProbe?.dispose();visibilityProbe=null;lastVisibleDraw=null;}
window.setup=async q=>{lastVisibleDraw=null;if(!valid(q))throw Error('Unsupported qualified seated script route');const next=identity(q);if(key!==next){resetVisibility();const stats=await loadActor(q.rocketbox_asset,q.layout),chair=fitChair();key=next;meta={...stats,...world.counts,chair,world:key,actor:q.actor_profile.id,clip:'sit_down_chair+sit_chair_idle',maxFrames:118,transitionFrame:87};
 const a=sample('sit_down_chair',meta.spec.sit_down_chair.duration),b=sample('sit_chair_idle',0);let maxAngle=0;for(let j=0;j<80;j++){const x=a.pose.slice(j*7+3,j*7+7),y=b.pose.slice(j*7+3,j*7+7),dot=x.reduce((n,v,i)=>n+v*y[i],0)/(Math.hypot(...x)*Math.hypot(...y));maxAngle=Math.max(maxAngle,2*Math.acos(Math.min(1,Math.abs(dot))))}
 const hipDelta=Math.hypot(...a.hip.map((x,i)=>x-b.hip[i]));if(!Number.isFinite(maxAngle)||maxAngle>.01||hipDelta>.00001)throw Error('Authored sit-to-idle source seam changed');meta.seam={hipDelta,maxAngle,end:a.pose.map(x=>x||0),idle:b.pose.map(x=>x||0)};}return meta;};
function rowAt(n){if(!Number.isInteger(n)||n<0||n>=meta.maxFrames)throw Error('Outside certified sitting sequence');const phase=n<=87?'sit_down_chair':'sit_chair_idle',t=n<=87?Math.min(n/30,meta.spec.sit_down_chair.duration):(n-87)/30,row=sample(phase,t),s=row.seat,gap=Math.min(row.foot.left.gap,row.foot.right.gap);
 if(Math.abs(row.dy)>.026||Math.abs(gap)>.001||Math.max(row.foot.left.gap,row.foot.right.gap)>.035||s.compression>.020||s.penetration>.006||s.backHits!==0||s.hardHits.length!==7||s.hardHits.some(v=>v!==0)||n>=38&&(s.gap===null||Math.abs(s.gap)>.006||s.contact<3))throw Error('Sitting transition chair/sole support failed: '+JSON.stringify({n,seat:s,foot:row.foot,correction:row.dy}));row.frame=n;row.pose.push(...[...model.position.toArray(),...model.quaternion.toArray()].map(x=>Math.round(x*10000)||0));return row;}
window.sittingSeam=()=>{lastVisibleDraw=null;return {end:sample('sit_down_chair',meta.spec.sit_down_chair.duration),idle:sample('sit_chair_idle',0)};};
window.drawFrame=(q,i,offset)=>{if(identity(q)!==key||!Number.isInteger(i)||i<0||i>=q.frames||offset!==q.start-q.rocketbox_group)throw Error('Seated frame/clock mismatch');const row=rowAt(offset+i),cam=cameraAt(q,i,row.hip);renderer.render(scene,camera);lastVisibleDraw={world:key,frame:offset+i,actor:meta.actor};return {actor:meta.actor,modelSha256:meta.modelSha256,animSha256:meta.animSha256,pos:{x:row.hip[0],y:row.hip[1],z:row.hip[2]},sit:row,pose:row.pose,cameraProof:cam,triangles:renderer.info.render.triangles,jpeg:renderer.domElement.toDataURL('image/jpeg',.95).split(',')[1]};};
window.advanceRocketboxSit=n=>{lastVisibleDraw=null;return rowAt(n);};
// Explicit diagnostic; normal export never invokes the extra low-res depth masks.
window.measureRocketboxVisibility=()=>{
 if(!lastVisibleDraw||lastVisibleDraw.world!==key)throw Error('Visibility requires a current native raster before any seek/setup');
 visibilityProbe??=createCameraVisibility(T,renderer,scene,camera,model);
 return {...lastVisibleDraw,...visibilityProbe.measure()};
};
window.ready=true;
