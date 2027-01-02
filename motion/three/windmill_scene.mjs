/** Original scenic historical tower windmill route, generic dry daylight
 * mountain meadow, no people or machinery reconstruction. Exact CC0 Tevy v2
 * artwork; original reduced-order 120Hz rotor torque/energy implementation.
 */
import * as T from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {KTX2Loader} from 'three/addons/loaders/KTX2Loader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
import {createLandscape,random} from 'nexus-landscape';
import {createTevyForest} from 'nexus-tevy';
import {makeDistantRelief} from 'nexus-far-erosion';
import {applyDistantMaterial} from 'nexus-far-material';
import {createDistantStands} from 'nexus-far-stands';
import {growConifer,growTree} from 'nexus-weeds-trees';
import {terrainGridHeight} from 'nexus-terrain-grid';
import {createWindmillMotion,WINDMILL_R} from './windmill_motion.mjs';
const seed=Number(new URLSearchParams(location.search).get('seed')||3891141201);
if(!Number.isInteger(seed)||seed<0||seed>0xffffffff)throw Error('Invalid windmill seed');
const renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true,powerPreference:'high-performance'});
renderer.setSize(innerWidth,innerHeight);renderer.setPixelRatio(1);renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.12;renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFShadowMap;document.body.appendChild(renderer.domElement);
const scene=new T.Scene(),camera=new T.PerspectiveCamera(51,innerWidth/innerHeight,.1,1400);
const centerZ=-15,terrainY=.68;
const site={x:0,z:centerZ,hx:14.4,hz:12.0,margin:5.6,y:terrainY};
const world=await createLandscape({scene,THREE:T,dependency:{},seed,biome:'mountain',light:'day',quality:'preview',wrap:true,trailHalfWidth:1.18,site,
 distantReliefFactory:makeDistantRelief,distantMaterialFactory:applyDistantMaterial,
 forestKit:o=>{
  const outside=(x,z,pad=0)=>o.excluded(x,z,pad)||(Math.abs(x)<24+pad&&Math.abs(z-(centerZ+5.9))<15+pad)||(x>-1-pad&&x<39+pad&&z>centerZ-1-pad&&z<56+pad);
  const places=o.places.filter(p=>!outside(p.at[0],p.at[2],2));
  return createTevyForest({...o,renderer,places,excluded:outside});
 },
 distantStandFactory:o=>createDistantStands({...o,growConifer,growTree,minDepth:-120})});
const pmrem=new T.PMREMGenerator(renderer);scene.environment=pmrem.fromScene(new RoomEnvironment(),.08).texture;scene.environmentIntensity=.36;
const sun=scene.children.find(o=>o.isDirectionalLight),hemi=scene.children.find(o=>o.isHemisphereLight);
hemi.intensity=1.76;sun.intensity=3.65;sun.position.set(-30,43,25);sun.target.position.set(0,8,centerZ);sun.shadow.mapSize.set(1024,1024);Object.assign(sun.shadow.camera,{left:-32,right:32,top:32,bottom:-32,near:1,far:130});sun.shadow.normalBias=.023;sun.shadow.camera.updateProjectionMatrix();sun.target.updateMatrixWorld();
const modelUri=new URL('./assets/windmill/windmill-v2-lod0.glb',import.meta.url).href,raw=await fetch(modelUri).then(r=>{if(!r.ok)throw Error('Missing exact CC0 windmill model');return r.arrayBuffer()});
const modelSHA=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',raw)),v=>v.toString(16).padStart(2,'0')).join('');
if(raw.byteLength!==2537764||modelSHA!=='8a2346b7069b2e5af21b057d5f571befe36c6e814e67c1daab6a9a209c47308f')throw Error('Windmill GLB bytes/license pin differs');
const ktx=new KTX2Loader().setTranscoderPath('./vendor/node_modules/three/examples/jsm/libs/basis/').detectSupport(renderer),loader=new GLTFLoader().setKTX2Loader(ktx).setMeshoptDecoder(MeshoptDecoder);await MeshoptDecoder.ready;
const gltf=await loader.parseAsync(raw,new URL('./assets/windmill/',import.meta.url).href);ktx.dispose();
const model=gltf.scene;model.traverse(o=>{if(o.isMesh){o.castShadow=true;o.receiveShadow=true;}});
model.updateMatrixWorld(true);
const initialBox=new T.Box3().setFromObject(model,true),rotor=model.getObjectByName('sails'),cap=model.getObjectByName('cap');
if(!rotor||!cap||rotor.parent!==cap||gltf.animations.length)throw Error('Unverified windmill hierarchy');
const ray=new T.Raycaster(new T.Vector3(),new T.Vector3(0,-1,0));
scene.updateMatrixWorld(true);
function surface(x,z){ray.ray.origin.set(x,500,z);const hit=ray.intersectObjects(world.terrainMeshes,false)[0];if(!hit)throw Error('Windmill site outside actual terrain');return hit.point.y;}
const rootY=surface(0,centerZ)-initialBox.min.y;model.position.set(0,rootY,centerZ);scene.add(model);model.updateMatrixWorld(true);
const pivot=rotor.getWorldPosition(new T.Vector3()),rotorInv=rotor.matrixWorld.clone().invert(),capSignature=cap.matrixWorld.elements.slice();
const points=[],outerAxial=[],staticAxial=[],rotorMeta=[],staticMeta=[];
const localTmp=new T.Vector3();let triangles=0;
model.traverse(o=>{
 if(!o.isMesh)return;const a=o.geometry.attributes.position;
 let ancestor=o;while(ancestor&&ancestor!==rotor)ancestor=ancestor.parent;
 const moving=ancestor===rotor,part={name:o.name,vertices:a.count,triangles:(o.geometry.index?.count??a.count)/3,minR:Infinity,maxR:0,minZ:Infinity,maxZ:-Infinity};triangles+=part.triangles;
 for(let i=0;i<a.count;i++){
  localTmp.fromBufferAttribute(a,i).applyMatrix4(o.matrixWorld).applyMatrix4(rotorInv);
  const p=localTmp.clone(),r=Math.hypot(p.x,p.y);
  part.minR=Math.min(part.minR,r);part.maxR=Math.max(part.maxR,r);part.minZ=Math.min(part.minZ,p.z);part.maxZ=Math.max(part.maxZ,p.z);
  if(moving)points.push(p);
  if(moving&&o.name!=='sails_iron')outerAxial.push(p.z);
  if(!moving)staticAxial.push(p.z);
 }
 (moving?rotorMeta:staticMeta).push(part);
});
const maxR=Math.max(...points.map(p=>Math.hypot(p.x,p.y))),minRotorZ=Math.min(...points.map(p=>p.z)),maxRotorZ=Math.max(...points.map(p=>p.z)),outerAxialGap=Math.min(...outerAxial)-Math.max(...staticAxial);
const rotorIron=rotorMeta.find(p=>p.name==='sails_iron'),capIron=staticMeta.find(p=>p.name==='cap_iron');
const intentionalHubOverlap=Math.max(0,Math.min(rotorIron.maxZ,capIron.maxZ)-Math.max(rotorIron.minZ,capIron.minZ));
if(triangles!==10310||points.length!==5088||Math.abs(maxR-WINDMILL_R)>.001||Math.abs(pivot.y-rootY-15.30000019)>.00001||Math.abs(pivot.z-centerZ-5.900000095)>.00001||outerAxialGap<.20||rotorIron.maxR>.57||intentionalHubOverlap>.056)throw Error('Exact windmill mesh/pivot/separation failed '+JSON.stringify({triangles,n:points.length,maxR,pivot,outerAxialGap,rotorIron,intentionalHubOverlap}));
const swept=new T.Box3(new T.Vector3(pivot.x-maxR,pivot.y-maxR,pivot.z+minRotorZ),new T.Vector3(pivot.x+maxR,pivot.y+maxR,pivot.z+maxRotorZ));
const terrainProbes=[];let maxGround=-Infinity,minGround=Infinity;
for(let ix=0;ix<=24;ix++)for(let iz=0;iz<=6;iz++){
 const x=T.MathUtils.lerp(swept.min.x,swept.max.x,ix/24),z=T.MathUtils.lerp(swept.min.z,swept.max.z,iz/6),h=surface(x,z);
 terrainProbes.push([x,z,h]);maxGround=Math.max(maxGround,h);minGround=Math.min(minGround,h);
}
const foundationProbes=[];for(const x of [-3.4,-2,0,2,3.4])for(const z of [-3.4,-2,0,2,3.4]){
 const h=surface(x,centerZ+z);foundationProbes.push({x,z:centerZ+z,ground:h,error:Math.abs(h-(rootY+initialBox.min.y))});
}
const minSweptGround=swept.min.y-maxGround,groundPlaneError=maxGround-minGround;
if(minSweptGround<3||groundPlaneError>.001||foundationProbes.some(p=>p.error>.001))throw Error('Rotor swept disc crosses terrain or foundation floats');
const forestInstances=[],sphereMargin=1.1;let forestClearance=Infinity,totalForestInstances=0;
for(const name of ['nexus-tevy-cc0-forest','nexus-distant-stands-v1']){
 const g=scene.getObjectByName(name);if(!g)throw Error('Missing actual background forest '+name);
 g.traverse(o=>{
  if(!o.isInstancedMesh)return;o.castShadow=false;o.geometry.computeBoundingSphere();
  const source=[];for(let i=0;i<o.count;i++){
   const m=new T.Matrix4();o.getMatrixAt(i,m);
   const sp=o.geometry.boundingSphere.clone().applyMatrix4(m).applyMatrix4(o.matrixWorld);sp.radius+=sphereMargin;
   forestClearance=Math.min(forestClearance,swept.distanceToPoint(sp.center)-sp.radius);source.push({m,sphere:sp});
  }
  totalForestInstances+=source.length;forestInstances.push({mesh:o,source});
 });
}
if(forestClearance<.30)throw Error('Rendered forest crown intersects rotor swept disc '+forestClearance);
// Local seeded meadow tufts over the level site; existing rich terrain remains
// visible. Their root locations are checked against actual terrain, and max
// plant height is far below any rotor blade.
const grassR=random(seed^0xb2984a),grassPos=[],grassCol=[],grassIndices=[];
for(let j=0;j<7;j++){
 const phase=j*2.399,dx=Math.cos(phase),dz=Math.sin(phase),h=.13+grassR()*.18,w=.006+grassR()*.010,start=grassPos.length/3;
 grassPos.push(-dz*w,0,dx*w,dz*w,0,-dx*w,dx*.035-dz*w*.64,h*.63,dz*.035+dx*w*.64,dx*.035+dz*w*.64,h*.63,dz*.035-dx*w*.64,dx*.09,h,dz*.09);
 grassCol.push(.065,.13,.024,.065,.13,.024,.116,.224,.049,.116,.224,.049,.15,.32,.066);
 grassIndices.push(start,start+1,start+2,start+1,start+3,start+2,start+2,start+3,start+4);
}
const gg=new T.BufferGeometry();gg.setAttribute('position',new T.Float32BufferAttribute(grassPos,3));gg.setAttribute('color',new T.Float32BufferAttribute(grassCol,3));gg.setIndex(grassIndices);gg.computeVertexNormals();
const gt={value:0},gm=new T.MeshStandardMaterial({vertexColors:true,side:T.DoubleSide,roughness:.9});gm.onBeforeCompile=sh=>{sh.uniforms.uNexusGrassTime=gt;sh.vertexShader='uniform float uNexusGrassTime;\n'+sh.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nvec3 bend=instanceMatrix[3].xyz;transformed.x += transformed.y*transformed.y*(sin(uNexusGrassTime*2.9+.5*bend.x+.21*bend.z)*.65);');};gm.customProgramCacheKey=()=> 'nexus-windmill-meadow-v1';
const grasses=new T.InstancedMesh(gg,gm,7000),obj=new T.Object3D();let grassCount=0,grassError=0,grassProbes=0;
for(let a=0;a<38000&&grassCount<7000;a++){
 const x=(grassR()-.5)*30.0,z=centerZ+(grassR()-.5)*25.1;
 const edge=Math.max(Math.abs(x)-13.7,Math.abs(z-centerZ)-11.3);
 if(x*x+(z-centerZ)**2<4.8**2||Math.abs(x-world.trail(z))<1.24&&z>centerZ+3.4||world.noise(x*.62,z*.62)<.14||edge>0&&grassR()>(1-edge/1.6))continue;
 const y=terrainGridHeight(world.terrainMeshes,x,z);if(grassCount%111===0){const g=surface(x,z);grassError=Math.max(grassError,Math.abs(g-y));grassProbes++;}
 obj.position.set(x,y-.006,z);obj.rotation.y=grassR()*Math.PI*2;obj.scale.setScalar(.8+grassR()*.55);obj.updateMatrix();grasses.setMatrixAt(grassCount,obj.matrix);grasses.setColorAt(grassCount++,new T.Color().setScalar(.67+grassR()*.61));
}
grasses.count=grassCount;grasses.instanceMatrix.needsUpdate=true;grasses.instanceColor.needsUpdate=true;grasses.computeBoundingSphere();grasses.boundingSphere.radius+=.4;grasses.castShadow=false;grasses.receiveShadow=true;scene.add(grasses);
if(grassCount<6500||grassError>.001||grassProbes<30)throw Error('Meadow root proof failed');
const frustum=new T.Frustum(),viewProj=new T.Matrix4();
function cullForest(){camera.updateMatrixWorld(true);frustum.setFromProjectionMatrix(viewProj.multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse));let visible=0;for(const {mesh,source} of forestInstances){let n=0;for(const q of source)if(frustum.intersectsSphere(q.sphere))mesh.setMatrixAt(n++,q.m);mesh.count=n;mesh.instanceMatrix.needsUpdate=true;mesh.computeBoundingSphere();visible+=n;}return visible;}
const modelBox=new T.Box3().setFromObject(model,true);modelBox.union(swept);
const motion=createWindmillMotion(seed),metrics={ticks:0,minRPM:Infinity,maxRPM:0,maxCp:0,maxEnergyError:0,maxAngularStep:0,pivotError:0,capError:0,minGroundClearance:Infinity,maxRadiusError:0,maxTransformError:0,actualVertices:points.length,motionRadians:0};
let initialTheta=motion.state().theta,lastTick=-1,lastFrame=-1,state=motion.state();
function tickPose(tick){
 state=motion.seek(tick);rotor.rotation.z=-state.theta;model.updateMatrixWorld(true);
 const h=rotor.getWorldPosition(new T.Vector3()),pivotErr=h.distanceTo(pivot),capErr=Math.max(...cap.matrixWorld.elements.map((v,i)=>Math.abs(v-capSignature[i])));
 const a=rotor.matrixWorld.elements;let minY=Infinity,radiusErr=0;
 for(const p of points){
  const x=a[0]*p.x+a[4]*p.y+a[8]*p.z+a[12],y=a[1]*p.x+a[5]*p.y+a[9]*p.z+a[13],z=a[2]*p.x+a[6]*p.y+a[10]*p.z+a[14];
  minY=Math.min(minY,y);
  radiusErr=Math.max(radiusErr,Math.abs(Math.hypot(x-pivot.x,y-pivot.y)-Math.hypot(p.x,p.y)),Math.abs(z-pivot.z-p.z));
 }
 const minGap=minY-maxGround;
 if(pivotErr>1e-8||capErr>1e-8||radiusErr>1e-8||minGap<3.0||state.energyError>1e-7||state.cp>.15||state.powerRotor>state.powerWind*.593||state.rpm<2||state.rpm>13)throw Error('Real rotor geometry/energy invariant failed '+JSON.stringify({tick,pivotErr,capErr,radiusErr,minGap,state}));
 metrics.ticks++;metrics.minRPM=Math.min(metrics.minRPM,state.rpm);metrics.maxRPM=Math.max(metrics.maxRPM,state.rpm);metrics.maxCp=Math.max(metrics.maxCp,state.cp);metrics.maxEnergyError=Math.max(metrics.maxEnergyError,state.energyError);metrics.maxAngularStep=Math.max(metrics.maxAngularStep,state.angularStep);metrics.pivotError=Math.max(metrics.pivotError,pivotErr);metrics.capError=Math.max(metrics.capError,capErr);metrics.maxRadiusError=Math.max(metrics.maxRadiusError,radiusErr);metrics.minGroundClearance=Math.min(metrics.minGroundClearance,minGap);metrics.motionRadians=state.theta-initialTheta;
}
function advance(n){
 if(!Number.isInteger(n)||n<0||n>150||n<lastFrame)throw Error('Invalid bounded windmill source seek');
 for(let tick=lastTick+1;tick<=n*4;tick++)tickPose(tick);lastTick=n*4;lastFrame=n;
 // Independent actual child-mesh matrixWorld check against cached vertices
 // in the rotating source node. This detects animation of a dummy object.
 let i=0,maxError=0;
 rotor.traverse(o=>{if(!o.isMesh)return;const a=o.geometry.attributes.position;
 for(let k=0;k<a.count;k++){
  const actual=new T.Vector3().fromBufferAttribute(a,k).applyMatrix4(o.matrixWorld),expected=points[i++].clone().applyMatrix4(rotor.matrixWorld);
  maxError=Math.max(maxError,actual.distanceTo(expected));
 }
 });
 if(i!==points.length||maxError>1e-7)throw Error('Rendered sails child geometry did not follow actual rotor joint '+maxError);
 metrics.maxTransformError=Math.max(metrics.maxTransformError,maxError);
}
const routeMeta={world:JSON.stringify(['mountain-historic-windmill-v1',seed]),seed,actor:null,modelSha:modelSHA,modelBytes:raw.byteLength,modelTriangles:triangles,modelBox:{min:modelBox.min.toArray(),max:modelBox.max.toArray()},rotorPivot:pivot.toArray(),rotorRadius:maxR,rotorVertices:points.length,rotorAxialGap:outerAxialGap,intentionalHubOverlap,rotorMeshes:rotorMeta,staticMeshes:staticMeta,foundationProbes:foundationProbes.length,foundationMaxError:Math.max(...foundationProbes.map(p=>p.error)),terrainProbes:terrainProbes.length,minSweptGround,groundPlaneError,forestClearance,forestInstances:totalForestInstances,meadowGrass:grassCount,grassProbes,grassError,worldCounts:world.counts};
window.windmillMeta=routeMeta;
window.setup=q=>{
 if(q.windmill_route!=='mountain-historic-windmill-v1'||q.scene!=='windmill'||q.location!=='mountain'||q.light!=='day'||q.wet||q.parked||q.actor_profile||q.crowd_count!==0||q.layout!==seed||!Number.isInteger(q.frames)||q.frames<1||q.frames>151||q.action!=='default'||!['push','arc','pull'].includes(q.camera))throw Error('Unsupported verified historic windmill shot');
 return routeMeta;
};
async function digest(){
 const pointsQ=[];for(let i=0;i<points.length;i+=Math.max(1,Math.floor(points.length/109))){const v=points[i].clone().applyMatrix4(rotor.matrixWorld);pointsQ.push(...v.toArray().map(n=>Math.round(n*1e6)));}
 pointsQ.push(...rotor.matrixWorld.elements.map(n=>Math.round(n*1e6)),Math.round(state.theta*1e6),Math.round(state.omega*1e6),state.tick);
 const buf=new Int32Array(pointsQ),raw=await crypto.subtle.digest('SHA-256',buf.buffer);
 return Array.from(new Uint8Array(raw),n=>n.toString(16).padStart(2,'0')).join('');
}
window.windmillPose=async n=>{advance(n);return {frame:n,pose:await digest(),state:{...state},metrics:{...metrics}};};
function projection(box){
 const lo=[Infinity,Infinity],hi=[-Infinity,-Infinity],v=new T.Vector3();
 for(const x of [box.min.x,box.max.x])for(const y of [box.min.y,box.max.y])for(const z of [box.min.z,box.max.z]){
  v.set(x,y,z).project(camera);lo[0]=Math.min(lo[0],v.x);lo[1]=Math.min(lo[1],v.y);hi[0]=Math.max(hi[0],v.x);hi[1]=Math.max(hi[1],v.y);
 }
 return {min:lo,max:hi,extent:Math.max(...lo.map(Math.abs),...hi.map(Math.abs))};
}
function chooseCamera(n,v,fixed){
 const t=n/30,progress=fixed?0:Math.min(1,t/5);
 const target=new T.Vector3(0,rootY+12.2,centerZ-.1);
 const c=[
  {eye:[23.5,10.8,52.8],fov:52,push:.035},
  {eye:[38.5,14.5,39.8],fov:50,push:.026},
  {eye:[16.6,22.5,63.5],fov:53,push:-.045},
 ][v]||null;if(!c)throw Error('Invalid windmill camera view');
 camera.fov=c.fov;camera.updateProjectionMatrix();
 let eye=new T.Vector3(c.eye[0],rootY+c.eye[1],centerZ+c.eye[2]),dir=eye.clone().sub(target),fit=1,bounds;
 for(let i=0;i<5;i++){
  camera.position.copy(target).addScaledVector(dir,fit*(1-c.push*progress));
  camera.lookAt(target);camera.updateMatrixWorld(true);
  bounds=projection(modelBox);if(bounds.extent<=.94)break;fit*=bounds.extent/.91;
 }
 if(bounds.extent>.96)throw Error('Full windmill envelope clipped '+JSON.stringify(bounds));
 const clearance=camera.position.y-surface(camera.position.x,camera.position.z);
 let sight=Infinity;
 for(let i=1;i<=11;i++){const u=i/12,p=camera.position.clone().lerp(target,u);sight=Math.min(sight,p.y-surface(p.x,p.z));}
 if(clearance<4||sight<1.5)throw Error('Actual terrain obstructed windmill camera');
 return {fit,bounds,clearance,sight,target:target.toArray()};
}
window.frame=async(n,v=0,fixed=false)=>{
 advance(n);const view=chooseCamera(n,v,fixed),visibleForest=cullForest(),t=n/30;gt.value=t;
 world.update(camera,t);renderer.render(scene,camera);
 return {frame:n,actor:null,seed,pose:await digest(),state:{...state},metrics:{...metrics},modelSha:modelSHA,rotorPivot:pivot.toArray(),rotorRadius:maxR,visibleForest,view,pos:{x:camera.position.x,y:camera.position.y,z:camera.position.z},triangles:renderer.info.render.triangles,draws:renderer.info.render.calls,jpeg:renderer.domElement.toDataURL('image/jpeg',.94).split(',')[1]};
};
window.drawFrame=(q,i,offset=0)=>{window.setup(q);return window.frame(i+offset,q.camera==='arc'?1:q.camera==='pull'?2:0,false);};
window.windmillReady=true;window.ready=true;
