/** Original, fictional civilian town composition. Only generic MIT house modules;
 * no source demos/maps, named landmarks, branding, combat, or audio. */
import * as T from 'three';
import {createHouseKit} from 'roamwright/geometry/towns/house-kit.js';
import {createUnitShapes} from 'roamwright/geometry/builder/primitives.js';
import {oldTownHouse} from 'roamwright/geometry/towns/overhung-houses.js';
import {mixedTownHouse} from 'roamwright/geometry/towns/old-town-mix.js';
import {mulberry32} from 'roamwright/math/numbers/random.js';
import {BARREL,buildFrom} from 'roamwright/geometry/props/barrel-kind.js';
import {createBuildingStuffs} from 'roamwright/rendering/towns/building-stuffs.js';
import {createPavedGroundMaterial} from 'roamwright/rendering/land/paved-ground.js';
import {createHouseKitMeshes} from 'roamwright/rendering/towns/house-kit-meshes.js';
import {createLandscape} from './landscape.mjs';
import {createTevyForest} from './tevy_tree_kit.mjs';
const renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true,powerPreference:'high-performance'});renderer.setSize(innerWidth,innerHeight);renderer.setPixelRatio(1);renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.1;renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap;document.body.appendChild(renderer.domElement);
const scene=new T.Scene(),camera=new T.PerspectiveCamera(55,innerWidth/innerHeight,.1,1200);
const seed=Number(new URLSearchParams(location.search).get('seed')||671492);
const assetRoot='./assets/';
const site={x:0,z:-24,hx:20,hz:25,margin:5,y:1.1};
const world=await createLandscape({scene,THREE:T,dependency:{},seed,biome:'forest',light:'day',assetRoot,quality:'preview',wrap:true,trailHalfWidth:2.5,site,forestKit:o=>createTevyForest({...o,renderer,root:assetRoot+'tevy/'})});
camera.layers.enable(1);
const stuffs=createBuildingStuffs({seed,age:.77});await stuffs.ready;
const houseRenderer=createHouseKitMeshes({materials:stuffs.materials});
const roadGeometry=new T.PlaneGeometry(6.1,49,10,48).rotateX(-Math.PI/2),roadColor=new T.Color(0x6c675e),colors=[],rp=roadGeometry.attributes.position;for(let i=0;i<rp.count;i++){const x=rp.getX(i),z=rp.getZ(i);const v=.82+.18*Math.sin(z*.63+x*1.75)**2;colors.push(roadColor.r*v,roadColor.g*v,roadColor.b*v);rp.setX(i,x*(1+.045*Math.sin(z*.75)+.023*Math.sin(z*2.3)));}roadGeometry.setAttribute('color',new T.Float32BufferAttribute(colors,3));roadGeometry.computeVertexNormals();
const roadMat=createPavedGroundMaterial({cobble:.20,earth:.38,rough:true});roadMat.transparent=true;roadMat.depthWrite=false;
const prior=roadMat.onBeforeCompile;roadMat.onBeforeCompile=function(shader,renderer){prior.call(this,shader,renderer);shader.vertexShader=shader.vertexShader.replace('#include <common>','#include <common>\nvarying vec2 roadUV;').replace('#include <begin_vertex>','#include <begin_vertex>\nroadUV=uv;');shader.fragmentShader=shader.fragmentShader.replace('#include <common>','#include <common>\nvarying vec2 roadUV;').replace('#include <opaque_fragment>','diffuseColor.a*=smoothstep(0.,.095,min(roadUV.x,1.-roadUV.x))*smoothstep(0.,.07,min(roadUV.y,1.-roadUV.y));\n#include <opaque_fragment>');};roadMat.customProgramCacheKey=()=> 'nexus-town-paving-fade-v1';
const paving=new T.Mesh(roadGeometry,roadMat);paving.position.set(0,1.109,-24);paving.receiveShadow=true;scene.add(paving);
const kitFactory=createHouseKit({shapes:createUnitShapes()});
const r=mulberry32(seed),list=[];
for(let row=0;row<4;row++)for(const side of [-1,1]){
 const x=side*(7.7+r()*.65),z=-5-row*11.2,w=6.4+r()*.8,d=7.2+r()*.8,rot=side<0?Math.PI/2:-Math.PI/2;
 const kit=kitFactory.kitNew(),into=kitFactory.site(kit,{seed:seed+row*3+side});
 const words=mixedTownHouse(r,{share:{stone:.43,coated:.4},colours:{tiles:[0x8b5b45,0x755a49,0xa66d50],plaster:[0xc6b797,0xd5c5aa],boards:[0x7e6659,0x665c4c]}});
 const at=new T.Matrix4().makeRotationY(rot);at.setPosition(x,world.heightAt(x,z),z);
 const assembled=oldTownHouse(into,{...words,at,wide:w,deep:d,seed:seed+row*3+side});
 const group=new T.Group();scene.add(group);
 const meshes=houseRenderer.kitStatic(kit,group);let triangles=0;
 group.traverse(m=>{if(m.isMesh){triangles+=(m.geometry.index?.count??m.geometry.attributes.position.count)/3;}});
 group.updateMatrixWorld(true);const box=new T.Box3().setFromObject(group,true);
 if(!triangles||!Number.isFinite(box.min.y)||!assembled.front)throw Error('No valid house geometry');
 list.push({kind:words.kind,x,z,w,d,rot,triangles,box:{min:box.min.toArray(),max:box.max.toArray()},front:assembled.front.at.elements.slice(12,15)});
}
const goods=[];for(const [i,p] of [[0,[-3.55,-2.8]],[1,[3.55,-12]],[2,[-3.6,-23]],[3,[3.75,-35]]]){
 const [x,z]=p,kit=kitFactory.kitNew(),into=kitFactory.site(kit,{seed:seed+200+i}),at=new T.Matrix4().makeTranslation(x,1.1,z);
 buildFrom(BARREL,into,'barrel',{at,wide:.68,high:.94,seed:seed+200+i});
 const group=new T.Group();scene.add(group);houseRenderer.kitStatic(kit,group);group.updateMatrixWorld(true);const b=new T.Box3().setFromObject(group,true);goods.push({of:'barrel',x,z,min:b.min.toArray(),max:b.max.toArray()});}
const sun=scene.children.find(o=>o.isDirectionalLight);sun.position.set(-28,55,34);sun.target.position.set(0,0,-23);sun.shadow.mapSize.set(2048,2048);Object.assign(sun.shadow.camera,{left:-42,right:42,top:42,bottom:-42,near:1,far:150});sun.shadow.normalBias=.04;
// Verify world geometry rather than only the input dimensions. The source
// intentionally extends foundations 3m beneath grade. All door joints must
// meet displayed terrain, with separation along the pedestrian lane.
scene.updateMatrixWorld(true);const ray=new T.Raycaster(new T.Vector3(),new T.Vector3(0,-1,0));
const surface=(x,z)=>{ray.ray.origin.set(x,60,z);const q=ray.intersectObjects(world.terrainMeshes,false)[0];if(!q)throw Error('House outside terrain');return q.point.y;};
let minDoorClearance=Infinity,maxDoorError=0,minHouseGap=Infinity,footprints=0,barrelError=0;
for(const h of list){const [x,y,z]=h.front;maxDoorError=Math.max(maxDoorError,Math.abs(y-surface(x,z)));
 minDoorClearance=Math.min(minDoorClearance,Math.abs(x));for(const a of [h.box.min[0],h.box.max[0]])for(const b of [h.box.min[2],h.box.max[2]]){if(Math.abs(surface(a,b)-1.1)>.04)throw Error('Unlevel actual building base');footprints++;}
 if(h.box.min[1]>1.10||h.box.max[1]<4)throw Error('Invalid foundation/roof');
}
for(let i=0;i<list.length;i++)for(let j=i+1;j<list.length;j++){const a=list[i].box,b=list[j].box,dx=Math.max(a.min[0]-b.max[0],b.min[0]-a.max[0],0),dz=Math.max(a.min[2]-b.max[2],b.min[2]-a.max[2],0);minHouseGap=Math.min(minHouseGap,Math.hypot(dx,dz));}
for(const g of goods){barrelError=Math.max(barrelError,Math.abs(g.min[1]-surface(g.x,g.z)));if(Math.min(Math.abs(g.min[0]),Math.abs(g.max[0]))<2.7)throw Error('Street prop obstructs lane');}
if(maxDoorError>.025||minDoorClearance<3.2||minHouseGap<.7||barrelError>.04)throw Error('Historical site collision/contact failed '+JSON.stringify({maxDoorError,minDoorClearance,minHouseGap,barrelError}));
window.meta={seed,houses:list,goods,counts:world.counts,checks:{maxDoorError,minDoorClearance,minHouseGap,footprints,barrelError}};
window.frame=(n,v,fixed=false)=>{let t=n/30;const cams=[{x:0,y:2.1,z:8,look:[0,3,-19]},{x:0,y:7,z:15,look:[0,3,-23]},{x:0,y:1.8,z:-6,look:[0,3,-32]}],c=cams[v];camera.position.set(c.x,world.heightAt(c.x,c.z)+c.y,c.z-(fixed?0:t*.3));camera.lookAt(...c.look);world.update(camera,t);stuffs.update(t,0,10);renderer.render(scene,camera);return{frame:n,view:v,pos:camera.position.toArray(),triangles:renderer.info.render.triangles,draws:renderer.info.render.calls,jpeg:renderer.domElement.toDataURL('image/jpeg',.95).split(',')[1]};};window.ready=true;
window.setup=q=>{
 if(!q.historical_town||q.layout!==seed||q.scene!=='city'||q.location!=='city'||q.light!=='day'||q.wet||q.actor_profile||q.crowd_count!==0||q.frames<1||q.frames>120)throw Error('Unsupported historical town shot');
 return {world:JSON.stringify(['historical-town-v1',seed]),actor:null,townSeed:seed,townHouses:list.length,townProps:goods.length,...window.meta.checks,...world.counts};
};
window.drawFrame=(q,i,offset)=>{
 window.setup(q);const n=i+offset;if(!Number.isInteger(n)||n<0||n>=120)throw Error('Historical camera outside bounded world');
 const v=q.camera==='arc'?1:q.camera==='pull'?2:0,r=window.frame(n,v);
 return {...r,actor:null,townSeed:seed,time:n/30,townHouses:list.length,townProps:goods.length};
};
// Reusable checked world for lab-only civilian market cloth composition.
// Existing historical no-cast setup and frame functions stay unchanged.
export const townContext={renderer,scene,camera,world,stuffs,seed,paving,meta:window.meta};
