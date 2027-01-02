import * as T from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
import {createLandscape} from './landscape.mjs';
import {createTevyForest} from './carriage_forest_lab.mjs';
import {roadCorridor,routeCenter,createRoadExtension} from './road_extension.mjs';
import {weatherCart} from './carriage_weathered_cart.mjs';
import {applyDistantMaterial} from './far_material.mjs';
const seed=Number(new URLSearchParams(location.search).get('seed')||671492);
const renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});renderer.setSize(innerWidth,innerHeight);renderer.setPixelRatio(1);renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=.91;renderer.shadowMap.enabled=true;document.body.appendChild(renderer.domElement);
const scene=new T.Scene(), camera=new T.PerspectiveCamera(43,innerWidth/innerHeight,.05,1500);
let forestRoots=[],forestGroup=null;const world=await createLandscape({scene,THREE:T,dependency:{},seed,biome:'mountain',light:'day',assetRoot:'./assets/',quality:'preview',wrap:true,trailHalfWidth:4.7,site:{x:0,z:-25,hx:5.2,hz:49,margin:4,y:-.012,visualCorridor:roadCorridor},distantMaterialFactory:applyDistantMaterial,forestKit:async o=>{const g=await createTevyForest({...o,renderer,gaitCameraCorridor:true,historicRouteCenter:routeCenter});forestRoots=g.rootAnchors;forestGroup=g.group;return g;}});
const sun=scene.children.find(o=>o.isDirectionalLight);Object.assign(sun.shadow.camera,{left:-12,right:12,top:12,bottom:-12,near:1,far:85});sun.intensity=2.85;sun.shadow.mapSize.set(1024,1024);sun.shadow.normalBias=.008;
const pm=new T.PMREMGenerator(renderer);scene.environment=pm.fromScene(new RoomEnvironment(),.06).texture;scene.environmentIntensity=.43;
const vec=(x,y,z)=>new T.Vector3(x,y,z),X=vec(1,0,0);
const tx=new T.TextureLoader(),dirt=await tx.loadAsync('assets/rocky_trail_Diffuse.jpg').catch(()=>null);
if(dirt){dirt.colorSpace=T.SRGBColorSpace;dirt.wrapS=dirt.wrapT=T.RepeatWrapping;dirt.repeat.set(3,32);}
const road=new T.Mesh(new T.PlaneGeometry(8.8,98).rotateX(-Math.PI/2),new T.MeshStandardMaterial({color:dirt?0xb2a48b:0x8d7d62,map:dirt,roughness:.97}));road.position.set(0,0,-25);road.receiveShadow=true;scene.add(road);
// Real source-authored S-bend continuation on exact terrain triangle grade,
// using same physical-scale dirt texture UVs as the central collision plane.
const extensionProof=[];
if(world)for(const [end,dir]of [[24,1],[-74,-1]]){
 const ext=createRoadExtension(T,world.terrainMeshes,end,dir,road.material),p=ext.geometry.attributes.position,rc=ext.geometry.attributes.roadCoord,uv=[];
 for(let i=0;i<p.count;i++){if(i<9)p.setY(i,0);uv.push(rc.getX(i)/8.8+.5,(49-rc.getY(i))/98);}
 p.needsUpdate=true;ext.geometry.setAttribute('uv',new T.Float32BufferAttribute(uv,2));ext.geometry.computeVertexNormals();scene.add(ext);
 const j=(p.count-9)+4;extensionProof.push({end,direction:dir,joinY:p.getY(4),rows:p.count/9,final:[p.getX(j),p.getY(j),p.getZ(j)],triangles:ext.geometry.index.count/3});
}

const loader=new GLTFLoader(),pins={'horse':'0e2bed6698adcad5aebb4da7bd2d6193317b85714b11f2c2ac817c6082275617','modular-cart':'f2c7d09ff7bade067395eb58e007998bc2e758ed431e5d64a62a12433c8983e6'};
async function asset(name){const b=await fetch('./assets/carriage/'+name+'.glb').then(r=>r.arrayBuffer()),sha=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),x=>x.toString(16).padStart(2,'0')).join('');if(sha!==pins[name])throw Error('Wrong pin '+name);return loader.parseAsync(b,'./assets/carriage/');}
const derivedPins={"carriage_gait.json":"cd44d2b506a7d02b982f090505787b4c727b9b55ec27ec384ecfa73b2614a961","carriage_hoof_samples.json":"9c6da26596ca9133a8fc968b4d93e085d329beabcef55690f228d804d0a09021","carriage_removed_stand.json":"75f7efe131961fd197b7e87488fd9dfd8841161e992c53cf9fc125d9c678b9fd","carriage_harness.json":"504086cf487560c7b9e627d981c3e41f70c7b7ed50b9c3de5aa5563899b409f5","carriage_wood_faces.json":"a5884beeef75f9629cf5aabb16036b8bd146692045af90ed9eba725ebdb4c5d5"};
async function loadDerived(f){const b=await fetch(f).then(r=>r.arrayBuffer()),sha=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),x=>x.toString(16).padStart(2,'0')).join('');if(sha!==derivedPins[f])throw Error('Changed exact original geometry/pose table');return JSON.parse(new TextDecoder().decode(b));}
const [{scene:horse},{scene:cart},data,samples,remove,profiles,faceMap]=await Promise.all([asset('horse'),asset('modular-cart'),loadDerived('carriage_gait.json'),loadDerived('carriage_hoof_samples.json'),loadDerived('carriage_removed_stand.json'),loadDerived('carriage_harness.json'),loadDerived('carriage_wood_faces.json')]);
const travel=new T.Group();scene.add(travel);travel.add(horse,cart);cart.position.z=-1.8;
let skinned;horse.traverse(o=>{if(o.isSkinnedMesh)skinned=o;if(o.isMesh){o.castShadow=true;o.receiveShadow=true;}});cart.traverse(o=>{if(o.isMesh){o.castShadow=true;o.receiveShadow=true;}});
const B=n=>horse.getObjectByName(n),rest=new Map();horse.traverse(o=>{if(o.isBone)rest.set(o,{p:o.position.clone(),q:o.quaternion.clone()});});
const indexNames=['rearToe.L','rearFoot.L','rearLeg.L_05','rearLeg.L_04','rearHorselink.L','rearLwr.L','rearUpr.L','rearToe.R','rearFoot.R','rearLeg.R_05','rearLeg.R_04','rearHorselink.R','rearLwr.R','rearUpr.R','frontToe.L','frontFoot.L','frontLeg.L_06','frontHorselink.L','frontLeg.L_04','frontLwr.L','frontUpr.L','clavicle.L','frontToe.R','frontFoot.R','frontLeg.R_06','frontHorselink.R','frontLeg.R_04','frontLwr.R','frontUpr.R','clavicle.R'];
const cartAudit=await weatherCart(cart,remove,faceMap,'./assets/carriage/');
const wheels=['horse-cart_wheel_left','horse-cart_wheel_right'].map(n=>cart.getObjectByName(n)),wheelQ=wheels.map(o=>o.quaternion.clone());
const leather=new T.MeshStandardMaterial({color:0x3c281e,roughness:.88}),brass=new T.MeshStandardMaterial({color:0x5c5549,roughness:.68,metalness:.58});
function tube(points,r,material=leather){const c=new T.CatmullRomCurve3(points.map(p=>Array.isArray(p)?vec(...p):p)),m=new T.Mesh(new T.TubeGeometry(c,Math.max(24,points.length*2),r,8,false),material);m.castShadow=true;travel.add(m);return m;}
// Original rectangular leather ribbon cross-section, not thick round rope.
// widthAxis selects initial perpendicular, parallel-transport projection keeps band smooth.
function ribbon(points,width,thickness,widthAxis,lower=false){
 const pp=points.map(p=>vec(p[0],p[1]-(lower?.055:0),p[2])),c=new T.CatmullRomCurve3(pp),N=Math.max(24,points.length*3),coords=[],idx=[];
 for(let i=0;i<=N;i++){const t=i/N,p=c.getPoint(t),dir=c.getTangent(t),w=widthAxis.clone().addScaledVector(dir,-dir.dot(widthAxis)).normalize(),n=dir.clone().cross(w).normalize();for(const [x,y]of [[-1,-1],[1,-1],[1,1],[-1,1]])coords.push(...p.clone().addScaledVector(w,x*width/2).addScaledVector(n,y*thickness/2).toArray());}
 for(let i=0;i<N;i++)for(let k=0;k<4;k++){const a=4*i+k,b=4*i+(k+1)%4,d=a+4,e=b+4;idx.push(a,b,e,a,e,d);}
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(coords,3));g.setIndex(idx);g.computeVertexNormals();const m=new T.Mesh(g,leather);m.castShadow=true;travel.add(m);return m;
}
ribbon(profiles.barrel,.062,.012,vec(0,0,1),true);
ribbon(profiles.chest,.056,.018,vec(0,1,0),true);
const tugLoops=[];
for(const sign of [-1,1]){
 const s=sign;
 ribbon([[s*.292,1.08,.57],[s*.355,1.0,.30],[s*.43,.86,.15],[s*.457,.74,-.83],[s*.47,.62,-1.62]],.032,.010,vec(0,1,0));
 ribbon([[s*.16,1.31,-.06],[s*.26,1.21,-.06],[s*.37,.98,-.06],[s*.43,.88,-.06]],.043,.009,vec(0,0,1));
 const loop=new T.Mesh(new T.TorusGeometry(.055,.008,8,24),brass);loop.position.set(s*.432,.8505,-.06);travel.add(loop);tugLoops.push(loop);
 // A retained chest strap supported from the training neck/head halter.
 ribbon([[s*.15,1.26,.66],[s*.17,1.41,.47],[s*.10,1.50,.27],[s*.05,1.38,-.06]],.026,.008,vec(1,0,0));
 const buckle=new T.Mesh(new T.BoxGeometry(.046,.060,.014),brass);buckle.position.set(s*.27,1.08,.64);buckle.rotation.y=s*.45;travel.add(buckle);
}
const head=B('head');travel.updateMatrixWorld(true);const headset=[ribbon(profiles.muzzle,.028,.009,vec(0,0,1))];
for(const sign of [-1,1]){headset.push(ribbon(profiles.cheek[String(sign)],.022,.008,vec(0,1,0)));headset.push(ribbon(profiles.headstall[String(sign)],.024,.008,vec(0,0,1)));}
travel.updateMatrixWorld(true);for(const m of headset)head.attach(m); // follows source jaw/head orientation, no reins operator.
// Actual retained mesh section in assembled world coordinates, not a claimed anchor.
travel.updateMatrixWorld(true);
function inspectHitch(){
 const body=cart.getObjectByName('horse-cart_body'),a=body.geometry.attributes.position,sections=[];
 for(const [i,loop]of tugLoops.entries()){
  const center=loop.getWorldPosition(vec(0,0,0)),inner=loop.geometry.parameters.radius-loop.geometry.parameters.tube,sign=i===0?-1:1,points=[];
  for(let j=0;j<a.count;j+=3){
   const xyz=[0,1,2].map(k=>vec(0,0,0).fromBufferAttribute(a,j+k).applyMatrix4(body.matrixWorld));
   if(xyz.some(v=>(v.x-center.x)*sign<-.1)||xyz.every(v=>v.z>=center.z)||xyz.every(v=>v.z<=center.z))continue;
   for(let k=0;k<3;k++){const a=xyz[k],b=xyz[(k+1)%3];if((a.z-center.z)*(b.z-center.z)<0){const p=a.clone().lerp(b,(center.z-a.z)/(b.z-a.z));if(Math.abs(p.x-center.x)<.12&&Math.abs(p.y-center.y)<.12)points.push(p);}}
  }
  const radius=Math.max(...points.map(p=>Math.hypot(p.x-center.x,p.y-center.y))),clearance=inner-radius;
  if(points.length<20||clearance<.0008||clearance>.004)throw Error('Actual shaft/tug cross-section not aligned');
  sections.push({center:center.clone().sub(travel.position).toArray(),points:points.length,radius,inner,clearance});
 }
 return sections;
}
const hitchProof=inspectHitch();
const roadRay=new T.Raycaster(vec(0,4,0),vec(0,-1,0));function roadY(x,z){roadRay.ray.origin.set(x,4,z);return roadRay.intersectObject(road,false)[0]?.point.y;}
const meshWheels=wheels.map(o=>{const a=[];o.traverse(m=>{if(m.isMesh)a.push(m);});return a;});
const ticks=[],nCycle=84;function apply(n){const t=n/60;travel.position.z=t*data.speed-8;for(const [o,r]of rest){o.position.copy(r.p);o.quaternion.copy(r.q);}B('root').position.y+=data.bodyY;
 const row=data.rows[n%nCycle],jointIndices=[52,51,6,5,4,3,2,1,0,13,12,11,10,9,8,7,41,40,39,38,37,21,20,19,18,17,16,15,14,29,28,27,26,25,24,23,22,36,35,34,33,32,31,30,50,49,48,47,46,45,44,43,42];for(const [i,a]of Object.entries(row.angles))skinned.skeleton.bones[jointIndices.indexOf(Number(i))].quaternion.multiply(new T.Quaternion().setFromAxisAngle(X,a));
 // Small upper neck / tail motion; not a rider or named story character.
 B('neck_01').quaternion.multiply(new T.Quaternion().setFromAxisAngle(X,.025*Math.sin(2*Math.PI*t/data.cycle)));
 B('tail_01').quaternion.multiply(new T.Quaternion().setFromAxisAngle(vec(0,1,0),.05*Math.sin(2*Math.PI*t/2)));
 wheels.forEach((o,i)=>o.quaternion.copy(wheelQ[i]).multiply(new T.Quaternion().setFromAxisAngle(X,t*data.speed/.62)));
 travel.updateMatrixWorld(true);skinned.skeleton.update();
 const feet={};for(const [k,ii]of Object.entries(samples)){const vv=ii.map(i=>skinned.getVertexPosition(i,new T.Vector3()).applyMatrix4(skinned.matrixWorld)),y=Math.min(...vv.map(v=>v.y)),orig=skinned.geometry.attributes.position,minY=Math.min(...ii.map(i=>orig.getY(i))),low=vv.filter((v,j)=>orig.getY(ii[j])<minY+.012);feet[k]={minY:y,lowZ:low.reduce((a,v)=>a+v.z,0)/low.length,lowX:low.reduce((a,v)=>a+v.x,0)/low.length,stance:row.legs[k].stance,phase:row.legs[k].phase};}
 const wheelGap=meshWheels.map((mm,i)=>{let min=Infinity;for(const o of mm){const a=o.geometry.attributes.position;for(let j=0;j<a.count;j++)min=Math.min(min,vec(0,0,0).fromBufferAttribute(a,j).applyMatrix4(o.matrixWorld).y);}const p=wheels[i].getWorldPosition(vec(0,0,0));return min-roadY(p.x,p.z);});
 const r={tick:n,t,feet,wheelGap,wheelAngles:wheels.map(o=>o.quaternion.toArray()),shaftTip:[.43,.86,.144],shaftTug:[.432,.8505,-.06],removedTriangles:remove.length,cartAudit,hitchProof,tugActual:tugLoops.map(o=>o.getWorldPosition(vec(0,0,0)).sub(travel.position).toArray()),extensionProof};ticks[n]=r;return r;
}
let last=-1;window.advance=(n)=>{for(let i=last+1;i<=n;i++){apply(i);last=i;}return ticks[n];};window.metrics=()=>ticks;
const offsets=[[3.6,1.1,6.8],[5.8,1.45,3.0],[-5.3,1.6,-4.3],[4.8,1.15,-5.6],[-3.5,1.8,6.3]];
// Build exact world-space per-instance source mesh bounds, not trunk proxies.
// Inflated for the audited tree wind shader displacement (.24 + flutter).
scene.updateMatrixWorld(true);const occluders=[],stats={meshes:0,instances:0,relevant:0,windExpansionM:.35};const tmp=new T.Matrix4();
forestGroup?.traverse(o=>{if(!o.isInstancedMesh)return;stats.meshes++;stats.instances+=o.count;o.geometry.computeBoundingBox();
 for(let i=0;i<o.count;i++){
  o.getMatrixAt(i,tmp);const m=o.matrixWorld.clone().multiply(tmp),b=o.geometry.boundingBox.clone().applyMatrix4(m).expandByScalar(.35);
  if(b.max.x< -25||b.min.x>25||b.max.z< -35||b.min.z>22||b.min.y>7.5||b.max.y<.05)continue;
  occluders.push({box:b,name:o.material.name||o.name||'source-forest-mesh',instance:i});stats.relevant++;
 }
});
function cornersOf(b){const a=[];for(const x of [b.min.x,b.max.x])for(const y of [b.min.y,b.max.y])for(const z of [b.min.z,b.max.z])a.push(vec(x,y,z));return a;}
// Exact conservative swept projected bounds: camera+subject translate along
// Z together. Expanding each static instance's Z interval by the *continuous*
// inverse translation range encloses every intermediate view. This catches
// a leaf patch between sparse center/corner rays, and near-lens foliage.
function sweptOcclusion(pos,dir,right,up,corners,subjectZ){
 const forward=dir.clone().negate(),sx=[],sy=[],sd=[];
 for(const p of corners){const a=p.clone().sub(pos),d=a.dot(forward);if(d<=0)return {blocked:1,why:'subject behind camera'};sx.push(a.dot(right)/d);sy.push(a.dot(up)/d);sd.push(d);}
 const limits=[Math.min(...sx),Math.max(...sx),Math.min(...sy),Math.max(...sy)],maxDepth=Math.max(...sd),minDelta=-8-subjectZ,maxDelta=-4.9-subjectZ;
 let blocked=0,examples=[];
 for(const o of occluders){
  const b=o.box.clone();b.min.z-=maxDelta;b.max.z-=minDelta;
  if(b.containsPoint(pos)){blocked++;if(examples.length<5)examples.push(o.name+':lens-inside');continue;}
  const c=cornersOf(b),depth=c.map(p=>p.clone().sub(pos).dot(forward)),near=Math.min(...depth),far=Math.max(...depth);
  if(far<=.03||near>=maxDepth)continue;
  // Clip box edges at near plane if bounding box intersects it, so projected
  // bounds remain conservative without rejecting unrelated behind-camera boxes.
  const projected=[];for(let i=0;i<c.length;i++)if(depth[i]>.03){const a=c[i].clone().sub(pos);projected.push([a.dot(right)/depth[i],a.dot(up)/depth[i]]);}
  if(near<.03&&far>.03){for(let i=0;i<8;i++)for(let j=i+1;j<8;j++){const a=c[i],b=c[j];let differs=0;if(a.x!==b.x)differs++;if(a.y!==b.y)differs++;if(a.z!==b.z)differs++;if(differs!==1||(depth[i]-.03)*(depth[j]-.03)>=0)continue;const p=a.clone().lerp(b,(.03-depth[i])/(depth[j]-depth[i])).sub(pos);projected.push([p.dot(right)/.03,p.dot(up)/.03]);}}
  if(!projected.length)continue;const x=projected.map(p=>p[0]),y=projected.map(p=>p[1]);
  if(Math.max(...x)<limits[0]||Math.min(...x)>limits[1]||Math.max(...y)<limits[2]||Math.min(...y)>limits[3])continue;
  blocked++;if(examples.length<5)examples.push(o.name+':projected-swept-source-bound');
 }
 return {blocked,examples,subjectDepth:[Math.min(...sd),maxDepth],limits};
}
function rootClearance(cameraPos,corners,subjectZ){
 if(!world)return 99;let min=Infinity;const shifts=Array.from({length:11},(_,i)=>-8+.31*i-subjectZ);shifts.push(0);
 for(const dz of shifts){const cz=cameraPos.z+dz,cx=cameraPos.x;if(cameraPos.y-world.heightAt(cx,cz)<.75)return -1;
  for(const p of forestRoots){const [rx,ry,rz]=p.at;if(Math.abs(rx)>Math.abs(cx)+3||rz<Math.min(cz,...corners.map(v=>v.z+dz))-2||rz>Math.max(cz,...corners.map(v=>v.z+dz))+2)continue;
   for(const q of corners){const tx=q.x,tz=q.z+dz,dx=tx-cx,dzz=tz-cz,den=dx*dx+dzz*dzz,u=Math.max(0,Math.min(1,((rx-cx)*dx+(rz-cz)*dzz)/den)),y=cameraPos.y+u*(q.y-cameraPos.y);if(y<ry-.1||y>ry+22)continue;min=Math.min(min,Math.hypot(rx-cx-u*dx,rz-cz-u*dzz));}
  }
 }
 return Number.isFinite(min)?min:99;
}
function fitCamera(view){
 const bounds=new T.Box3().setFromObject(travel,true),target=bounds.getCenter(vec(0,0,0)),f=Math.tan(camera.fov*Math.PI/360),corners=cornersOf(bounds),safeCorners=cornersOf(bounds.clone().expandByScalar(.04));
 const off=offsets[view%offsets.length],base=Math.atan2(off[0],off[2]),el=Math.atan2(off[1],Math.hypot(off[0],off[2])),margin=.86;
 let fit=null;const rejected=[];
 const deltas=[0,12,-12,24,-24,36,-36,50,-50,65,-65,80,-80,95,-95,(-base)*180/Math.PI,(Math.PI-base)*180/Math.PI];
 for(const delta of deltas){
  const yaw=base+delta*Math.PI/180,dir=vec(Math.sin(yaw)*Math.cos(el),Math.sin(el),Math.cos(yaw)*Math.cos(el)),right=vec(0,1,0).cross(dir).normalize(),up=dir.clone().cross(right).normalize();let distance=0;
  for(const p of corners){const a=p.clone().sub(target);distance=Math.max(distance,a.dot(dir)+Math.abs(a.dot(right))/(f*camera.aspect*margin),a.dot(dir)+Math.abs(a.dot(up))/(f*margin));}
  const pos=target.clone().addScaledVector(dir,distance),c=rootClearance(pos,safeCorners,travel.position.z);if(c<1.2){rejected.push({delta,rootClearance:c});continue;}
  const occ=sweptOcclusion(pos,dir,right,up,safeCorners,travel.position.z);
  if(occ.blocked){rejected.push({delta,rootClearance:c,blocked:occ.blocked,examples:occ.examples});continue;}
  fit={pos,dir,distance,c,delta,occ};break;
 }
 if(!fit)throw Error('No camera clear of actual swept source leaf/trunk mesh bounds: '+JSON.stringify({view,rejected,stats}));
 camera.position.copy(fit.pos);camera.lookAt(target);camera.updateMatrixWorld(true);
 const proj=corners.map(p=>p.clone().project(camera)),maxX=Math.max(...proj.map(v=>Math.abs(v.x))),maxY=Math.max(...proj.map(v=>Math.abs(v.y)));
 if(maxX>.861||maxY>.861)throw Error('Exact combined subject is cropped');
 return {target,ndc:[maxX,maxY],distance:fit.distance,treeClearance:fit.c,azimuthAdjustment:fit.delta,occluderStats:stats,blocked:fit.occ.blocked,rejected,bbox:[bounds.min.toArray(),bounds.max.toArray()],camera:fit.pos.toArray()};
}
// No-render camera probe for this batch. No image, no WebGL renderer.render.
window.cameraProof=(n,v=0)=>{window.advance(n);const r=fitCamera(v);return {...r,target:r.target.toArray(),tick:n,view:v};};
window.frame=(n,v=0)=>{const r=window.advance(n),fit=fitCamera(v),target=fit.target;world?.update(camera,n/60);sun.position.copy(target).add(vec(-9,18,12));sun.target.position.copy(target);sun.target.updateMatrixWorld(true);renderer.render(scene,camera);return {...r,fit:{...fit,target:target.toArray()},triangles:renderer.info.render.triangles,landscape:world?.counts,extensionProof,image:renderer.domElement.toDataURL('image/jpeg',.92).split(',')[1]};};
const FOREST_SHA='9efe74b541dc68232b029e750013d83c7160960683712d536103670c41c89525';
window.setup=q=>{if(q.carriage_route!=='generic-wooden-horse-cart-v1'||q.scene!=='road'||q.location!=='mountain'||q.light!=='day'||q.action!=='default'||q.actor_profile||q.crowd_count!==0||q.wet||q.parked||q.layout!==seed||!Number.isInteger(q.carriage_group)||q.carriage_group<0||!Number.isInteger(q.frames)||q.frames<1||q.frames>151||!['push','arc','pull'].includes(q.camera))throw Error('Unsupported standalone generic historic horse cart');return {actor:null,horse_source:'grab3d-arabian-horse-rigged',world:'generic-wooden-horse-cart-v1-'+seed+'-'+q.carriage_group,seed,sourceShas:pins,sourceTriangles:{horse:300000,'modular-cart':15232},derivedPins,cartAudit,hitchProof,extensionProof,cameraVersion:'full-fit-swept-source-bounds-v2',forestManifestSHA:FOREST_SHA,landscape:world.counts};};
window.previousCarriageState=n=>{if(!Number.isInteger(n)||n<0||n>150||n*2<last)throw Error('Invalid previous horse cart state');return window.advance(n*2);};
window.drawFrame=(q,i,offset)=>{const meta=window.setup(q),f=i+offset,r=window.frame(f*2,({push:0,arc:1,pull:3})[q.camera]);const {image,...row}=r;return {...row,jpeg:image,world:meta.world,actor:null,horse_source:meta.horse_source,sourceShas:pins,derivedPins,forestManifestSHA:FOREST_SHA,seed,frame:f,pos:{x:0,y:0,z:r.t*.62-8},stepEvidence:ticks.slice(f===0?0:2*f-1,2*f+1)};};window.ready=true;

