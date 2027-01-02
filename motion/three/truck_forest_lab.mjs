/** Exact CC0 Tevy civilian tree models; original deterministic instancing and
 * wind. No site branding, viewer or external audio. Fixed LOD per shot world. */
import * as T from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {KTX2Loader} from 'three/addons/loaders/KTX2Loader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const names=['european-beech','scots-pine','silver-birch'],ferns=['male-fern','bracken-fern'];
function rng(seed){let s=seed>>>0;return()=>{s=(s+0x6d2b79f5)>>>0;let t=s;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return((t^(t>>>14))>>>0)/4294967296;}}
function windPatch(mat,time){
 const prior=mat.onBeforeCompile;
 mat.onBeforeCompile=function(shader,renderer){
  prior?.call(this,shader,renderer);shader.uniforms.nexusWindTime=time;
  shader.vertexShader=shader.vertexShader.replace('#include <common>','#include <common>\nattribute vec4 _wind;\nuniform float nexusWindTime;').replace('#include <begin_vertex>',`#include <begin_vertex>
  float phase=_wind.g*6.283185+dot(instanceMatrix[3].xz,vec2(.041,.065));
  float sway=_wind.r*.24*sin(nexusWindTime*1.25+phase);
  float flutter=_wind.b*.045*sin(nexusWindTime*8.+phase*4.9);
  transformed.x+=sway+flutter;transformed.z+=.48*sway-.7*flutter;`);
 };
 mat.customProgramCacheKey=()=> 'nexus-tevy-tree-wind-v1';
 mat.needsUpdate=true;
}
export async function createTevyForest({renderer,scene,places,seed,heightAt,trail,trailHalfWidth=1,terrainMeshes,excluded=()=>false,gaitCameraCorridor=false,stationaryBackdrop=false,historicRouteCenter=null,root='./assets/tevy/'}){
 const manifest=await fetch('./tevy_tree_pins.json').then(r=>r.arrayBuffer()),manifestSHA=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',manifest)),x=>x.toString(16).padStart(2,'0')).join('');if(manifestSHA!=='9efe74b541dc68232b029e750013d83c7160960683712d536103670c41c89525')throw Error('Changed exact tree/fern manifest');const rows=JSON.parse(new TextDecoder().decode(manifest));if(rows.length!==13||rows.some(r=>r.license!=='CC0-1.0'||![...names,...ferns].includes(r.slug)))throw Error('Invalid CC0 tree manifest');
 const ktx=new KTX2Loader().setTranscoderPath('./vendor/node_modules/three/examples/jsm/libs/basis/').detectSupport(renderer);
 const loader=new GLTFLoader().setKTX2Loader(ktx).setMeshoptDecoder(MeshoptDecoder);await MeshoptDecoder.ready;
 const prototypes=new Map(),time={value:0};
 for(const row of rows){
  const data=await fetch(root+row.file).then(r=>{if(!r.ok)throw Error('Missing tree model: '+row.file);return r.arrayBuffer()});
  const sha=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',data)),b=>b.toString(16).padStart(2,'0')).join('');
  if(sha!==row.sha256||data.byteLength!==row.bytes)throw Error('Changed licensed tree asset bytes');
  const gltf=await loader.parseAsync(data,root);if(gltf.animations.length)throw Error('Unexpected source animation');
  gltf.scene.updateMatrixWorld(true);const box=new T.Box3().setFromObject(gltf.scene,true),size=box.getSize(new T.Vector3());
  if(!Number.isFinite(size.y)||Math.abs(size.y-row.dimensions.y)>row.dimensions.y*(row.lod===0?.05:.22))throw Error('Wrong source tree scale or axis: '+JSON.stringify({file:row.file,height:size.y,declared:row.dimensions.y}));
  const meshes=[];let tris=0;gltf.scene.traverse(o=>{if(!o.isMesh)return;if(Array.isArray(o.material)||!o.geometry.attributes._wind||o.geometry.attributes._wind.itemSize!==4)throw Error('Unverified tree primitive/wind');tris+=(o.geometry.index?.count??o.geometry.attributes.position.count)/3;meshes.push(o);});
  if(tris!==row.triangles)throw Error('Model triangle count mismatch: '+JSON.stringify({file:row.file,tris,expected:row.triangles}));
  prototypes.set(row.slug+':'+row.lod,{row,meshes,size,box});
 }
 ktx.dispose();
 const r=rng(seed^0x772d2),all=places.map((p,i)=>({...p,kind:(p.tree+i)%3}));
 // Infill middle/far forest, never the camera/travel corridor. All new trunks
 // separated from original trunk anchors, terrain height sampled exactly.
 for(let i=0;i<1000&&all.length<places.length+84;i++){
  const z=-32-r()*170,x=(r()-.5)*138;if(excluded(x,z,4)||Math.abs(x-trail(z))<trailHalfWidth+6||all.some(a=>Math.hypot(a.at[0]-x,a.at[2]-z)<5.2))continue;
  all.push({at:[x,heightAt(x,z),z],scale:.54+r()*.55,turn:r()*6.283,tone:.82+.18*r(),kind:i%3});
 }
 // Middle side valleys also need actual trees, especially on side/front
 // character cameras; do not leave the sparse original terrain exposed.
 const cap=all.length+60;for(let i=0;i<1400&&all.length<cap;i++){const z=25-r()*92,x=(i%2?1:-1)*(15+r()*35);if(excluded(x,z,4)||Math.abs(x-trail(z))<trailHalfWidth+7||all.some(a=>Math.hypot(a.at[0]-x,a.at[2]-z)<4.85))continue;all.push({at:[x,heightAt(x,z),z],scale:.57+r()*.45,turn:r()*6.283,tone:.9,kind:i%3});}
 // The front-facing walking camera looks toward positive Z. Fill its
 // mid- and far-distance valley only inside the bounded wrapped terrain.
 if(gaitCameraCorridor){
  const farCap=all.length+78;for(let i=0;i<1600&&all.length<farCap;i++){const z=29+r()*168,x=(r()-.5)*138;if(excluded(x,z,4)||Math.abs(x-trail(z))<trailHalfWidth+6||all.some(a=>Math.hypot(a.at[0]-x,a.at[2]-z)<5.2))continue;all.push({at:[x,heightAt(x,z),z],scale:.55+r()*.55,turn:r()*6.283,tone:.9,kind:i%3});}
  const midCap=all.length+40;for(let i=0;i<900&&all.length<midCap;i++){const z=18+r()*66,x=(i%2?1:-1)*(13+r()*37);if(excluded(x,z,4)||Math.abs(x-trail(z))<trailHalfWidth+8||all.some(a=>Math.hypot(a.at[0]-x,a.at[2]-z)<4.85))continue;all.push({at:[x,heightAt(x,z),z],scale:.58+r()*.45,turn:r()*6.283,tone:.9,kind:i%3});}
 }
 // Stationary camera has no travel after the pad. Fill the previously
 // bare front-facing hillside beyond the subject, never in its foreground.
 let backdropTrees=0;
 if(stationaryBackdrop){
  for(let i=0;i<1600&&backdropTrees<46;i++){
   const z=20+r()*34,x=(r()-.5)*52;
   if(excluded(x,z,4)||all.some(a=>Math.hypot(a.at[0]-x,a.at[2]-z)<3.8))continue;
   all.push({at:[x,heightAt(x,z),z],scale:.62+r()*.48,turn:r()*6.283,tone:.86+.14*r(),kind:i%4===0?2:0});backdropTrees++;
  }
  if(backdropTrees<32)throw Error('Stationary forest backdrop too sparse');
 }
 // A close grove frames the path without placing trunks on it.
 for(let i=0;i<18;i++){const z=17-i*2.8,side=i%2?1:-1,x=trail(z)+side*(Math.max(trailHalfWidth+3.3,gaitCameraCorridor?9:0)+r()*1.8);if(excluded(x,z,4)||all.some(a=>Math.hypot(a.at[0]-x,a.at[2]-z)<3.6))continue;all.push({at:[x,heightAt(x,z),z],scale:.65+r()*.28,turn:r()*6.283,tone:1,kind:i%3});}
 // Original hill-road infill only beyond all validated near camera/vehicle
 // locations. Actual CC0 low-LOD trees follow the curved road corridor,
 // grounded on rendered triangles; no flat hillside backdrop image.
 // Wide vehicle shoulder keeps all source trees clear of the truck. Add
 // deterministic actual close trees beyond shoulder so LOD0 is still proven.
 const rclose=rng(seed^0x4a6d33);for(let i=0;i<10;i++){
  const z=12-i*2.6,side=i%2?1:-1,x=trail(z)+side*(14+rclose()*1.6);
  if(excluded(x,z,4)||all.some(a=>Math.hypot(a.at[0]-x,a.at[2]-z)<3.7))continue;
  all.push({at:[x,heightAt(x,z),z],scale:.55+rclose()*.30,turn:rclose()*6.283,tone:.9,kind:i%3});
 }
 const rd=rng(seed^0x48534c44);let historicDistantTrees=0;
 if(historicRouteCenter){
  for(let i=0;i<1800&&historicDistantTrees<110;i++){
   const z=i%2?18+rd()*95:-40-rd()*94,center=historicRouteCenter(z),side=i%4<2?1:-1;
   const x=center.x+side*(9+rd()*30);
   if(excluded(x,z,3.2)||all.some(a=>Math.hypot(a.at[0]-x,a.at[2]-z)<3.7))continue;
   all.push({at:[x,heightAt(x,z),z],scale:.40+rd()*.48,turn:rd()*6.283,tone:.88+.10*rd(),kind:i%3,historicDistant:true});historicDistantTrees++;
  }
  if(historicDistantTrees<80)throw Error('Too sparse actual historic hillside tree placement');
 }
 const groups=new Map(),obj=new T.Object3D(),ray=new T.Raycaster(new T.Vector3(),new T.Vector3(0,-1,0));let count=0,triangles=0,lods=[0,0,0],heightRange=[Infinity,0],windVertices=0,rootError=0,terrainDelta=0,fernCount=0;
 if(!Array.isArray(terrainMeshes)||terrainMeshes.length<3)throw Error('Missing actual terrain mesh for asset placement');scene.updateMatrixWorld(true);
 function surface(x,z){ray.ray.origin.set(x,500,z);const q=ray.intersectObjects(terrainMeshes,false)[0];if(!q)throw Error('Vegetation root outside rendered terrain');terrainDelta=Math.max(terrainDelta,Math.abs(q.point.y-heightAt(x,z)));return q.point.y;}
 function add(proto,x,z,turn,height){const y=surface(x,z),scale=height/proto.size.y;obj.position.set(x,y-.025,z);obj.rotation.set(0,turn,0);obj.scale.setScalar(scale);obj.updateMatrix();const list=groups.get(proto)??[];list.push(obj.matrix.clone());groups.set(proto,list);triangles+=proto.row.triangles;rootError=Math.max(rootError,Math.abs(obj.position.y-y));}

 for(const p of all){
  const x=p.at[0],z=p.at[2],lod=z>-15&&z<15&&Math.abs(x-trail(z))<18?0:z>-26&&z<28&&Math.abs(x-trail(z))<23?1:2;
  const proto=prototypes.get(names[p.kind]+':'+lod);
  const treeHeight=(lod===0?15.5:16.8)*p.scale;add(proto,x,z,p.turn,treeHeight);count++;lods[lod]++;heightRange=[Math.min(heightRange[0],treeHeight),Math.max(heightRange[1],treeHeight)];
 }
 // Low fern fronds form a more natural near-ground layer at safe offsets.
 for(let i=0;i<42;i++){const z=13-i*1.24,side=i%2?1:-1,x=trail(z)+side*(trailHalfWidth+1.7+r()*2.9);if(excluded(x,z)||all.some(t=>Math.hypot(t.at[0]-x,t.at[2]-z)<1.15))continue;const lod=z>-4&&z<11?0:1,proto=prototypes.get(ferns[i%2]+':'+lod);add(proto,x,z,r()*6.283,.52+r()*.5);fernCount++;}
 // Real small fern ground cover in the middle-distance hillside openings,
 // never the central 98m collision plane or actual camera positions.
 let historicDistantFerns=0;
 if(historicRouteCenter){
  for(let i=0;i<700&&historicDistantFerns<72;i++){
   const z=i%2?18+rd()*72:-40-rd()*65,center=historicRouteCenter(z),side=i%4<2?1:-1,x=center.x+side*(8.5+rd()*22);
   if(excluded(x,z,1.7)||all.some(t=>Math.hypot(t.at[0]-x,t.at[2]-z)<1.3))continue;
   const proto=prototypes.get(ferns[i%2]+':1');add(proto,x,z,rd()*6.283,.66+rd()*.45);fernCount++;historicDistantFerns++;
  }
  if(historicDistantFerns<48)throw Error('Too sparse actual historic hillside fern placement');
 }
 const group=new T.Group();group.name='nexus-tevy-cc0-forest';scene.add(group);const M=new T.Matrix4();
 for(const [proto,matrices] of groups){
  for(const o of proto.meshes){const material=o.material.clone();windPatch(material,time);
   const inst=new T.InstancedMesh(o.geometry,material,matrices.length);for(let i=0;i<matrices.length;i++)inst.setMatrixAt(i,M.multiplyMatrices(matrices[i],o.matrixWorld));inst.instanceMatrix.needsUpdate=true;inst.computeBoundingSphere();inst.boundingSphere.radius+=.8;inst.castShadow=proto.row.lod===0;inst.receiveShadow=true;
   const depth=new T.MeshDepthMaterial({depthPacking:T.RGBADepthPacking,map:material.map,alphaTest:material.alphaTest,side:material.side});windPatch(depth,time);inst.customDepthMaterial=depth;group.add(inst);windVertices+=o.geometry.attributes._wind.count*matrices.length;
  }
 }
 if(rootError>.05||!lods[0]||!lods[1]||!lods[2])throw Error('Tree placement/LOD proof failed');
 return {group,rootAnchors:all,counts:{tevyTrees:count,tevyLODs:lods,tevyTriangles:triangles,tevyWindVertices:windVertices,tevyHeightRange:heightRange,tevyAnchorError:rootError,tevyExactTerrainDelta:terrainDelta,tevyFerns:fernCount,tevySpecies:names.slice(),...(historicRouteCenter?{historicDistantTrees,historicDistantFerns}:{}),...(stationaryBackdrop?{stationaryBackdropTrees:backdropTrees}:{})},update(_camera,t){time.value=t;}};
}
