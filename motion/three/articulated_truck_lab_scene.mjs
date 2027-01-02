import * as T from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {KTX2Loader} from 'three/addons/loaders/KTX2Loader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
import {states,RADIUS,TRACK,SPEED} from './articulated_motion.mjs';
import {createLandscape} from './landscape.mjs';
import {createTevyForest} from './truck_forest_lab.mjs';
import {roadCorridor,routeCenter,createRoadExtension} from './road_extension.mjs';
import {applyDistantMaterial} from './far_material.mjs';
const seed=Number(new URLSearchParams(location.search).get('seed')||671492);
const renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});renderer.setSize(innerWidth,innerHeight);renderer.setPixelRatio(1);renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=.92;renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFShadowMap;document.body.appendChild(renderer.domElement);
const scene=new T.Scene(),camera=new T.PerspectiveCamera(43,innerWidth/innerHeight,.06,1500),vec=(x,y,z)=>new T.Vector3(x,y,z),X=vec(1,0,0),Z=vec(0,0,1);
let forestGroup=null;const world=await createLandscape({scene,THREE:T,dependency:{},seed,biome:'mountain',light:'day',assetRoot:'./assets/',quality:'preview',wrap:true,trailHalfWidth:4.7,site:{x:0,z:-25,hx:8.8,hz:49,margin:5,y:-.012,visualCorridor:roadCorridor},distantMaterialFactory:applyDistantMaterial,forestKit:async o=>{const g=await createTevyForest({...o,renderer,gaitCameraCorridor:true,historicRouteCenter:routeCenter});forestGroup=g.group;return g;}});
const sun=scene.children.find(o=>o.isDirectionalLight);sun.intensity=2.9;Object.assign(sun.shadow.camera,{left:-15,right:15,top:15,bottom:-15,near:1,far:90});sun.shadow.mapSize.set(1024,1024);sun.shadow.normalBias=.008;
const pm=new T.PMREMGenerator(renderer);scene.environment=pm.fromScene(new RoomEnvironment(),.06).texture;scene.environmentIntensity=.48;
const tx=new T.TextureLoader(),dirt=await tx.loadAsync('./assets/rocky_trail_Diffuse.jpg'),normal=await tx.loadAsync('./assets/rocky_trail_nor_gl.jpg'),rough=await tx.loadAsync('./assets/rocky_trail_Rough.jpg');
for(const t of [dirt,normal,rough]){t.wrapS=t.wrapT=T.RepeatWrapping;t.repeat.set(3,32);}dirt.colorSpace=T.SRGBColorSpace;
const roadMat=new T.MeshStandardMaterial({map:dirt,normalMap:normal,normalScale:new T.Vector2(.4,.4),roughnessMap:rough,roughness:1,color:0xbab0a0});
const road=new T.Mesh(new T.PlaneGeometry(8.8,98).rotateX(-Math.PI/2),roadMat);road.position.set(0,0,-25);road.receiveShadow=true;scene.add(road);
const extensionProof=[];
if(world)for(const [end,dir]of [[24,1],[-74,-1]]){const ext=createRoadExtension(T,world.terrainMeshes,end,dir,roadMat),p=ext.geometry.attributes.position,rc=ext.geometry.attributes.roadCoord,uv=[];for(let i=0;i<p.count;i++){if(i<9)p.setY(i,0);uv.push(rc.getX(i)/8.8+.5,(49-rc.getY(i))/98);}p.needsUpdate=true;ext.geometry.setAttribute('uv',new T.Float32BufferAttribute(uv,2));ext.geometry.computeVertexNormals();scene.add(ext);extensionProof.push({joinY:p.getY(4),rows:p.count/9,triangles:ext.geometry.index.count/3});}
const ktx=new KTX2Loader().setTranscoderPath('./vendor/node_modules/three/examples/jsm/libs/basis/').detectSupport(renderer),loader=new GLTFLoader().setKTX2Loader(ktx).setMeshoptDecoder(MeshoptDecoder);await MeshoptDecoder.ready;
const bytes=await fetch('./assets/articulated_truck/dump-truck.glb').then(r=>r.arrayBuffer()),sha=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),x=>x.toString(16).padStart(2,'0')).join('');if(sha!=='6c9e14cda21fdc76bb42deda7d929736a814ec89bfb5cc2d07d2ea3edf8787d1')throw Error('Wrong pinned truck');const {scene:truck}=await loader.parseAsync(bytes,'./assets/articulated_truck/');ktx.dispose();scene.add(truck);
truck.traverse(o=>{if(o.isMesh){o.castShadow=true;o.receiveShadow=true;}});const B=n=>truck.getObjectByName(n),front=B('front_frame'),wheels=Object.fromEntries(['FL','FR','ML','MR','RL','RR'].map(s=>[s,B('wheel_'+s)])),wheelMeshes={};for(const [k,o]of Object.entries(wheels)){wheelMeshes[k]=[];o.traverse(m=>{if(m.isMesh)wheelMeshes[k].push(m);});}
const barrel={},rod={},rams={};for(const s of ['L','R']){barrel[s]=B('steer_ram_'+s+'_barrel');rod[s]=B('steer_ram_'+s+'_rod');}
scene.updateMatrixWorld(true);
function localBounds(o){const bb=new T.Box3(),inv=o.matrixWorld.clone().invert();o.traverse(m=>{if(m.isMesh){const a=m.geometry.attributes.position;for(let i=0;i<a.count;i++)bb.expandByPoint(vec(0,0,0).fromBufferAttribute(a,i).applyMatrix4(m.matrixWorld).applyMatrix4(inv));}});return bb;}
const ramBounds={};for(const s of ['L','R']){const b=localBounds(barrel[s]),r=localBounds(rod[s]);ramBounds[s]={barrelForward:b.max.z,rodBack:-r.min.z,barrelMin:b.min.z,rodMax:r.max.z};}
const wheelRadii={};for(const [s,o]of Object.entries(wheels)){const b=localBounds(o);wheelRadii[s]=[b.min.y,b.max.y,b.min.z,b.max.z];}
const position=o=>o.getWorldPosition(vec(0,0,0)),rotation=o=>o.getWorldQuaternion(new T.Quaternion()),ray=new T.Raycaster(vec(0,4,0),vec(0,-1,0));
function aim(o,d){const q=new T.Quaternion().setFromUnitVectors(Z,d.clone().normalize()),parent=rotation(o.parent).invert();o.quaternion.copy(parent.multiply(q));o.updateMatrixWorld(true);}
const all=states(),actual=[];let last=-1;
function apply(n){
 const s=all[n];truck.position.set(...s.root);truck.rotation.set(0,s.theta,0);front.rotation.set(0,s.gamma,0);
 for(const [k,o]of Object.entries(wheels))o.rotation.set(s.wheelDist[k]/RADIUS,0,0);
 truck.updateMatrixWorld(true);
 for(const side of ['L','R']){const a=position(barrel[side]),b=position(rod[side]),dir=b.clone().sub(a),len=dir.length();aim(barrel[side],dir);aim(rod[side],dir);const d=dir.normalize(),axisB=Z.clone().applyQuaternion(rotation(barrel[side])),axisR=Z.clone().applyQuaternion(rotation(rod[side]));rams[side]={base:a.toArray(),tip:b.toArray(),len,axisError:Math.max(axisB.distanceTo(d),axisR.distanceTo(d)),overlap:ramBounds[side].barrelForward+ramBounds[side].rodBack-len};}
 truck.updateMatrixWorld(true);const wheelsActual={};
 for(const [k,o]of Object.entries(wheels)){
  let min=Infinity,contact=null;for(const m of wheelMeshes[k]){const p=m.geometry.attributes.position;for(let i=0;i<p.count;i++){const a=vec(0,0,0).fromBufferAttribute(p,i).applyMatrix4(m.matrixWorld);if(a.y<min){min=a.y;contact=a;}}}
  ray.ray.origin.set(contact.x,4,contact.z);const hit=ray.intersectObject(road,false)[0];if(!hit)throw Error('Wheel outside physical road '+k+' '+contact.toArray());
  wheelsActual[k]={hub:position(o).toArray(),tread:contact.toArray(),ground:hit.point.y,gap:min-hit.point.y,localQ:o.quaternion.toArray(),worldQ:rotation(o).toArray()};
 }
 const r={...s,wheelsActual,rams:JSON.parse(JSON.stringify(rams)),frontQ:front.quaternion.toArray(),hinge:position(front).toArray(),extensionProof,wheelRadii,ramBounds};actual[n]=r;return r;
}
window.advance=n=>{for(let i=last+1;i<=n;i++){apply(i);last=i;}return actual[n];};window.metrics=()=>actual;
// Exact source instanced bounds broadphase; conservative per-view actual
// current subject fit. Camera candidates prefer road corridor, avoiding trees.
scene.updateMatrixWorld(true);const occ=[];const M=new T.Matrix4();forestGroup?.traverse(o=>{if(!o.isInstancedMesh)return;o.geometry.computeBoundingBox();for(let i=0;i<o.count;i++){o.getMatrixAt(i,M);const b=o.geometry.boundingBox.clone().applyMatrix4(o.matrixWorld.clone().multiply(M)).expandByScalar(.35);if(b.min.x<35&&b.max.x>-35&&b.min.z<28&&b.max.z>-50&&b.min.y<9)occ.push(b);}});
function boxCorners(b){const a=[];for(const x of [b.min.x,b.max.x])for(const y of [b.min.y,b.max.y])for(const z of [b.min.z,b.max.z])a.push(vec(x,y,z));return a;}
function blocked(pos,dir,right,up,corners){
 const fw=dir.clone().negate(),v=corners.map(p=>p.clone().sub(pos)),depth=v.map(p=>p.dot(fw)),maxD=Math.max(...depth),xs=v.map((p,i)=>p.dot(right)/depth[i]),ys=v.map((p,i)=>p.dot(up)/depth[i]),lim=[Math.min(...xs),Math.max(...xs),Math.min(...ys),Math.max(...ys)];
 let n=0;for(const b of occ){if(b.containsPoint(pos)){n++;continue;}const pts=boxCorners(b).map(p=>p.sub(pos)),ds=pts.map(p=>p.dot(fw));if(Math.max(...ds)<=.03||Math.min(...ds)>=maxD)continue;
  if(Math.min(...ds)<.03){const ri=new T.Ray(pos,fw);if(ri.intersectBox(b,new T.Vector3()))n++;continue;}
  const x=pts.map((p,i)=>p.dot(right)/ds[i]),y=pts.map((p,i)=>p.dot(up)/ds[i]);if(!(Math.max(...x)<lim[0]||Math.min(...x)>lim[1]||Math.max(...y)<lim[2]||Math.min(...y)>lim[3]))n++;
 }return n;
}
const offsets=[[3,1.3,8],[7,1.7,7],[-6,2,-8],[4,1.5,-9],[-4,2,8]];
function fit(view){const b=new T.Box3().setFromObject(truck,true),target=b.getCenter(vec(0,0,0)),corners=boxCorners(b),f=Math.tan(camera.fov*Math.PI/360),off=offsets[view%5],base=Math.atan2(off[0],off[2]),el=Math.atan2(off[1],Math.hypot(off[0],off[2]));
 for(const delta of [0,12,-12,24,-24,36,-36,50,-50,70,-70,(-base)*180/Math.PI,(Math.PI-base)*180/Math.PI]){const yaw=base+delta*Math.PI/180,dir=vec(Math.sin(yaw)*Math.cos(el),Math.sin(el),Math.cos(yaw)*Math.cos(el)),right=vec(0,1,0).cross(dir).normalize(),up=dir.clone().cross(right).normalize();let d=0;for(const p of corners){const a=p.clone().sub(target);d=Math.max(d,a.dot(dir)+Math.abs(a.dot(right))/(f*camera.aspect*.86),a.dot(dir)+Math.abs(a.dot(up))/(f*.86));}const pos=target.clone().addScaledVector(dir,d);if(world&&pos.y-world.heightAt(pos.x,pos.z)<.9)continue;const o=blocked(pos,dir,right,up,corners);if(o)continue;camera.position.copy(pos);camera.lookAt(target);camera.updateMatrixWorld(true);const q=corners.map(p=>p.clone().project(camera));return {target,ndc:[Math.max(...q.map(p=>Math.abs(p.x))),Math.max(...q.map(p=>Math.abs(p.y)))],delta,occluders:o,boxes:occ.length,camera:pos.toArray()};}
 throw Error('No unoccluded full truck camera');
}
window.frame=(n,view=0)=>{const r=window.advance(n),f=fit(view);world?.update(camera,n/60);sun.position.copy(f.target).add(vec(-10,22,14));sun.target.position.copy(f.target);sun.target.updateMatrixWorld(true);renderer.render(scene,camera);return {...r,seed,view,fit:{...f,target:f.target.toArray()},landscape:world?.counts,triangles:renderer.info.render.triangles,image:renderer.domElement.toDataURL('image/jpeg',.92).split(',')[1]};};
window.noImage=()=>({wheelRadii,ramBounds,source:sha,poses:[window.advance(0),window.advance(99),window.advance(201),window.advance(300)]});const FOREST_SHA='9efe74b541dc68232b029e750013d83c7160960683712d536103670c41c89525';
window.setup=q=>{if(q.articulated_truck_route!=='generic-articulated-hauler-v1'||q.scene!=='truck'||q.location!=='mountain'||q.light!=='day'||q.action!=='default'||q.actor_profile||q.crowd_count!==0||q.wet||q.parked||q.layout!==seed||!Number.isInteger(q.articulated_truck_group)||q.articulated_truck_group<0||!Number.isInteger(q.frames)||q.frames<1||q.frames>151||!['push','arc','pull'].includes(q.camera))throw Error('Unsupported standalone civilian articulated truck route');return {actor:null,world:'generic-articulated-hauler-v1-'+seed+'-'+q.articulated_truck_group,seed,sourceShas:{'dump-truck':sha},sourceTriangles:{'dump-truck':47410},forestManifestSHA:FOREST_SHA,wheelRadii,ramBounds,extensionProof,landscape:world.counts};};
window.previousArticulatedTruckState=n=>{if(!Number.isInteger(n)||n<0||n>150||n*2<last)throw Error('Invalid previous articulated truck state');return window.advance(n*2);};
window.drawFrame=(q,i,offset)=>{const meta=window.setup(q),f=i+offset,r=window.frame(f*2,({push:0,arc:1,pull:3})[q.camera]);const {image,...row}=r;return {...row,jpeg:image,world:meta.world,actor:null,sourceShas:meta.sourceShas,forestManifestSHA:FOREST_SHA,frame:f,pos:{x:r.root[0],y:r.root[1],z:r.root[2]},stepEvidence:actual.slice(f===0?0:2*f-1,2*f+1)};};window.ready=true;

