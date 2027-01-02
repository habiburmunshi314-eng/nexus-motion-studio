/** Original NEXUS woodland ground dressing, using exact CC0 Poly Haven scans.
 * Reference ideas: MIT SeedRock scatter (per-variant instancing) and MIT
 * pine-forest-threejs hero dressing (terrain placed logs/rocks). This version
 * preserves real scanned surfaces, fits authored ground-plane samples to
 * actual terrain, conservatively clears path/tree/prop space, and exposes a
 * ground cover exclusion mask. No dynamic chopping, physics or collision claim.
 */
const SKUS=['rock_moss_set_01','dead_tree_trunk_02','tree_stump_01'];
const EXPECTED_TRIS=[11000,10996,5000,10589,16548,8994,83128,41046];
const TAU=Math.PI*2;
export function seedRandom(seed){let s=seed>>>0;return()=>{s=(s+0x6d2b79f5)>>>0;let t=s;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return((t^(t>>>14))>>>0)/4294967296;}}
const median=arr=>{const a=[...arr].sort((x,y)=>x-y);return a[Math.floor(a.length/2)];};
const hashHex=buf=>crypto.subtle.digest('SHA-256',buf).then(x=>Array.from(new Uint8Array(x),b=>b.toString(16).padStart(2,'0')).join(''));
function centroidBins(T,geometry,kind){
 const b=geometry.boundingBox,p=geometry.attributes.position,nx=kind==='log'?7:4,nz=kind==='log'?2:4;
 const points=new Map(),extremes=new Map();
 for(let i=0;i<p.count;i++){
  const v=new T.Vector3().fromBufferAttribute(p,i),ix=Math.max(0,Math.min(nx-1,Math.floor((v.x-b.min.x)/(b.max.x-b.min.x)*nx))),iz=Math.max(0,Math.min(nz-1,Math.floor((v.z-b.min.z)/(b.max.z-b.min.z)*nz))),key=ix+':'+iz;
  const old=points.get(key);
  if(!old||Math.abs(v.y)<Math.abs(old.y))points.set(key,v);
  const e=extremes.get(key);
  if(!e)extremes.set(key,{lo:v,hi:v});else{if(v.y<e.lo.y)e.lo=v;if(v.y>e.hi.y)e.hi=v;}
 }
 const plane=[...points.values()].filter(v=>Math.abs(v.y)<.10);
 const ext=[...extremes.values()].flatMap(e=>[e.lo,e.hi]);
 if(plane.length<6||ext.length<12)throw Error('Not enough real scan ground-line samples '+kind+':'+plane.length);
 return {plane,ext};
}
export async function loadWoodlandScans({THREE:T,base,pins}){
 if(!Array.isArray(pins)||pins.length!==15||pins.some(r=>r.license!=='CC0-1.0'||!SKUS.includes(r.slug)||!r.url.startsWith('https://dl.polyhaven.org/file/ph-assets/Models/')||r.file.includes('..')||!/^([0-9a-f]{64})$/.test(r.sha256)))throw Error('Invalid scan provenance pins');
 const files=new Map();
 for(const r of pins){const raw=await fetch(base+r.slug+'/'+r.file).then(x=>{if(!x.ok)throw Error('Missing exact local scan '+r.file);return x.arrayBuffer()});if(raw.byteLength!==r.bytes||await hashHex(raw)!==r.sha256)throw Error('Changed exact CC0 scan: '+r.file);files.set(r.slug+'/'+r.file,raw);}
 const {GLTFLoader}=await import('three/addons/loaders/GLTFLoader.js');
 const loader=new GLTFLoader(),protos=[];
 for(const [skuIdx,slug] of SKUS.entries()){
  const file=slug+'_1k.gltf',text=new TextDecoder().decode(files.get(slug+'/'+file)),json=JSON.parse(text);
  if([...(json.buffers??[]),...(json.images??[])].some(r=>r.uri&&!files.has(slug+'/'+r.uri))||json.animations?.length||json.skins?.length)throw Error('Unapproved external/animated scan dependency');
  const gltf=await loader.parseAsync(text,base+slug+'/');gltf.scene.updateMatrixWorld(true);
  const meshes=[];gltf.scene.traverse(m=>{if(m.isMesh)meshes.push(m);});
  if(meshes.length!==(skuIdx===0?6:1))throw Error('Unexpected scan node count');
  for(const m of meshes){
   if(Array.isArray(m.material)||!m.material.isMeshStandardMaterial||!m.material.map||!m.material.normalMap||Math.abs(m.quaternion.w-1)>1e-6||Math.abs(m.scale.x-1)>.0001||Math.abs(m.scale.y-1)>.0001||Math.abs(m.scale.z-1)>.0001)throw Error('Unexpected scan transform/material');
   const geometry=m.geometry.clone();geometry.computeBoundingBox();let b=geometry.boundingBox;geometry.translate(-(b.min.x+b.max.x)/2,0,-(b.min.z+b.max.z)/2);geometry.computeBoundingBox();geometry.computeBoundingSphere();b=geometry.boundingBox;
   const tris=(geometry.index?.count??geometry.attributes.position.count)/3,kind=skuIdx===0?'rock':skuIdx===1?'log':'stump';
   const expected=EXPECTED_TRIS[protos.length];if(tris!==expected||b.min.y>=-.1||b.max.y<=.2||b.max.y>2)throw Error('Scan triangle or authored ground line mismatch '+m.name);
   const sample=centroidBins(T,geometry,kind),halfX=Math.max(-b.min.x,b.max.x),halfZ=Math.max(-b.min.z,b.max.z);
   protos.push({name:m.name,kind,geometry,material:m.material,halfX,halfZ,tris,samples:sample,bounds:[b.min.toArray(),b.max.toArray()]});
  }
 }
 if(protos.length!==8)throw Error('Wrong number of scan prototypes');
 return protos;
}
export function footprintContains(p,x,z,margin=0){
 // Elliptical low ground-contact footprint, with an expanded outline when
 // callers clear grass/cobbles. Collision reservation uses a stricter circle.
 const dx=x-p.x,dz=z-p.z,c=Math.cos(p.yaw),s=Math.sin(p.yaw),lx=c*dx-s*dz,lz=s*dx+c*dz;
 return (lx/(p.hx+margin+.08))**2+(lz/(p.hz+margin+.08))**2<=1;
}
export function placeWoodlandScans({scene,THREE:T,seed,terrainMeshes,trail,trailHalfWidth,excluded=()=>false,isSpur=()=>false,places=[],protos,terrainGridHeight,sceneKind='forest'}){
 if(!Number.isInteger(seed)||!Array.isArray(terrainMeshes)||terrainMeshes.length<3||protos.length!==8||sceneKind!=='forest')throw Error('Invalid woodland scan scene');
 const surface=(x,z)=>terrainGridHeight(terrainMeshes,x,z),rand=seedRandom(seed^0x5c4a15b1),rows=[];
 let attempts=0,contactPoints=0,maxGroundGap=0,minGroundGap=0,rayCount=0,rayError=0,contactMore=0,footClearance=Infinity,triangleBudget=0;
 const up=new T.Vector3(0,1,0),ray=new T.Raycaster(new T.Vector3(),new T.Vector3(0,-1,0));scene.updateMatrixWorld(true);
 // This opt-in route replaces inherited stylized large SDF boulders; keep ordinary ground stones.
 function free(x,z,radius){
  const margin=.42;let gap=Infinity;
  for(const dz of [-radius,-radius*.5,0,radius*.5,radius])gap=Math.min(gap,Math.abs(x-trail(z+dz))-radius-trailHalfWidth);
  if(gap<margin||excluded(x,z,radius)||isSpur(x,z)||rows.some(p=>Math.hypot(p.x-x,p.z-z)<p.radius+radius+.12)||places.some(p=>p.at&&Math.hypot(p.at[0]-x,p.at[2]-z)<radius+.55))return null;

  return gap;
 }
 function tryPlacement(proto,targetZ,side,baseScale,index){
  for(let tries=0;tries<180;tries++){
   attempts++;
   const scale=baseScale*(.85+.3*rand()),hx=proto.halfX*scale,hz=proto.halfZ*scale,radius=Math.hypot(hx,hz)+.06;
   const z=targetZ+(rand()-.5)*(tries>60?7:4.4),x=trail(z)+side*(trailHalfWidth+radius+.7+rand()*(proto.kind==='log'?1.1:1.9));
   if(z<-49||z>9||Math.abs(x)>19)continue;const clearance=free(x,z,radius);if(clearance===null)continue;
   const dx=(surface(x+.6,z)-surface(x-.6,z))/1.2,dz=(surface(x,z+.6)-surface(x,z-.6))/1.2,slope=Math.hypot(dx,dz);
   if(slope>(proto.kind==='log'?.55:.72))continue;
   const yaw=proto.kind==='log'?Math.PI*.5+(rand()-.5)*.72+(index%2)*Math.PI:rand()*TAU;
   const q=new T.Quaternion().setFromUnitVectors(up,new T.Vector3(-dx,1,-dz).normalize()).multiply(new T.Quaternion().setFromAxisAngle(up,yaw));
   const point=v=>v.clone().multiplyScalar(scale).applyQuaternion(q);
   const plane=proto.samples.plane.map(point),offsets=plane.map(p=>surface(x+p.x,z+p.z)-p.y),y=median(offsets)-(proto.kind==='log'?.012:.022);
   const gaps=plane.map((p,i)=>y-offsets[i]),lo=Math.min(...gaps),hi=Math.max(...gaps),contact=gaps.filter(g=>Math.abs(g)<.065).length;
   if(lo<-.22||hi>.14||contact<4)continue;
   const eg=proto.samples.ext.map(point).map(p=>y+p.y-surface(x+p.x,z+p.z));if(Math.min(...eg)>-.025||Math.max(...eg)<.12)continue;
   // Independent actual rendered terrain ray ground measurements, not only analytic height.
   let maxRay=0,probes=0;
   for(let i=0;i<plane.length;i+=Math.max(1,Math.floor(plane.length/4))){const p=plane[i];ray.ray.origin.set(x+p.x,80,z+p.z);const hit=ray.intersectObjects(terrainMeshes,false)[0];if(!hit)throw Error('Scan placement ray outside terrain');maxRay=Math.max(maxRay,Math.abs(hit.point.y-surface(x+p.x,z+p.z)));probes++;}
   if(maxRay>.0001)throw Error('Scan terrain grid differs from rendered mesh');
   const treeClearance=Math.min(100,...places.filter(p=>p.at).map(p=>Math.hypot(p.at[0]-x,p.at[2]-z)-radius));
   const row={proto,x,y,z,scale,yaw,q,hx,hz,radius,lo,hi,contact,slope,clearance,treeClearance,meshBelow:Math.min(...eg),meshAbove:Math.max(...eg),rayProbes:probes};
   rows.push(row);contactPoints+=contact;contactMore+=gaps.length;maxGroundGap=Math.max(maxGroundGap,hi);minGroundGap=Math.min(minGroundGap,lo);rayCount+=probes;rayError=Math.max(rayError,maxRay);footClearance=Math.min(footClearance,clearance);triangleBudget+=proto.tris;return true;
  }
  return false;
 }
 const sign=rand()<.5?-1:1;
 // Long deadwood at different depth; keep it beside the cleared walking corridor.
 for(const [i,z] of [1,-22].entries())if(!tryPlacement(protos[6],z,i? -sign:sign,.76+.14*rand(),i))throw Error('Could not ground a scan log');
 for(const [i,z] of [-5,-16,-34].entries())if(!tryPlacement(protos[7],z,i%2?sign:-sign,.73+.25*rand(),i))throw Error('Could not ground a stump');
 // Jittered clusters of natural six-variant moss-rock silhouettes.
 const rockZones=[4,-1,-7,-12,-18,-25,-32,-39];
 for(let i=0;i<16;i++){
  const z=rockZones[Math.floor(i/2)],side=(i%2===0?sign:-sign),p=protos[i%6];
  if(!tryPlacement(p,z,side,.33+.22*rand(),i))throw Error('Could not ground a moss rock');
 }
 if(triangleBudget>525000||rows.length!==21||contactPoints<84||rayCount<84||footClearance<.42)throw Error('Dressing budget/placement evidence failed');
 const group=new T.Group(),obj=new T.Object3D();group.name='nexus-woodland-scans-v1';
 for(const proto of protos){const instances=rows.filter(r=>r.proto===proto);if(!instances.length)throw Error('Missing approved scan variant');const inst=new T.InstancedMesh(proto.geometry,proto.material,instances.length);for(let i=0;i<instances.length;i++){const r=instances[i];obj.position.set(r.x,r.y,r.z);obj.quaternion.copy(r.q);obj.scale.setScalar(r.scale);obj.updateMatrix();inst.setMatrixAt(i,obj.matrix);}
  inst.instanceMatrix.needsUpdate=true;inst.computeBoundingSphere();inst.castShadow=true;inst.receiveShadow=true;group.add(inst);}
 scene.add(group);
 let signature=2166136261;for(const p of rows)for(const v of [protos.indexOf(p.proto),p.x,p.y,p.z,p.scale,p.yaw,p.lo,p.hi])signature=Math.imul(signature^Math.round(v*1000),16777619);
 return {group,exclude:(x,z,margin=0)=>rows.some(p=>footprintContains(p,x,z,margin)),
  stats:{dressingVersion:'woodland-scans-v1',dressingCount:rows.length,dressingLogs:2,dressingStumps:3,dressingRocks:16,dressingTriangles:triangleBudget,dressingGroundContacts:contactPoints,dressingGroundSamples:contactMore,dressingMinGap:minGroundGap,dressingMaxGap:maxGroundGap,dressingRayProbes:rayCount,dressingRayError:rayError,dressingTrailClearance:footClearance,dressingTreeClearance:Math.min(...rows.map(r=>r.treeClearance)),dressingTreeAnchors:places.filter(p=>p.at).length,dressingAttempts:attempts,dressingLayoutHash:(signature>>>0).toString(16).padStart(8,'0'),dressingPrototypes:protos.map(p=>({name:p.name,kind:p.kind,tris:p.tris,bounds:p.bounds,plane:p.samples.plane.length})),dressingRows:rows.map(r=>({kind:r.proto.kind,name:r.proto.name,x:r.x,y:r.y,z:r.z,scale:r.scale,lo:r.lo,hi:r.hi,contact:r.contact,slope:r.slope,clearance:r.clearance,treeClearance:r.treeClearance,meshBelow:r.meshBelow,meshAbove:r.meshAbove,rayProbes:r.rayProbes}))}};
}

/** Optional bounded ground-level camera, always on the cleared trail.
 * Targets actual accepted scan prop selected by requested visual; no random
 * camera through geometry. Motion remains deterministic in shot progress.
 */
export function woodlandFocusCamera(world,style,progress,focus){
 const rows=world.dressing?.stats?.dressingRows;if(!Array.isArray(rows)||!['push','arc','pull'].includes(style)||!['log','rock','stump'].includes(focus))throw Error('Unverified woodland focus');
 const candidates=rows.filter(r=>r.kind===focus);if(!candidates.length)throw Error('Missing requested woodland focus');
 // First planted subject in a near/mid corridor. Later versions may plan a
 // specific accepted prop, not invent coordinates outside the scene.
 const hero=candidates[0],p=Math.max(0,Math.min(1,progress));
 const ahead=focus==='log'?5.8:focus==='stump'?3.0:3.8;
 const distance=style==='pull'?ahead-0.65+1.35*p:style==='arc'?ahead+.25-.5*p:ahead+.8-1.45*p;
 const z=hero.z+distance,side=style==='arc'?(.38-.76*p):.23,x=world.trail(z)+side;
 const clearance=style==='pull'?1.65:style==='arc'?1.72:1.62;
 const y=world.heightAt(x,z)+clearance,ty=hero.y+(focus==='log'?.28:focus==='stump'?.21:.38);
 return {eye:[x,y,z],target:[hero.x,ty,hero.z],focus,hero:hero.name,clearance};
}
/** Verify actual placed grass meshes and bounded all-style camera support once per world. */
export function verifyWoodlandWorld(T,scene,world){
 if(!world.dressing)throw Error('Missing actual native woodland world');
 let testedGrass=0,grassOverlap=0;const mat=new T.Matrix4(),v=new T.Vector3();
 scene.traverse(m=>{if(!m.userData.nexusDressingGrass||!m.isInstancedMesh)return;for(let i=0;i<m.count;i++){m.getMatrixAt(i,mat);v.setFromMatrixPosition(mat);testedGrass++;if(world.dressing.exclude(v.x,v.z))grassOverlap++;}});
 if(grassOverlap||testedGrass<10000)throw Error('Ground dressing grass obstruction '+grassOverlap+'/'+testedGrass);
 scene.updateMatrixWorld(true);const ray=new T.Raycaster(new T.Vector3(),new T.Vector3(0,-1,0));let cameraError=0,cameraProbes=0;
 for(const f of ['log','rock','stump'])for(const s of ['push','arc','pull']){let prev=null;for(let n=0;n<=107;n++){
  const c=woodlandFocusCamera(world,s,n/107,f),gap=Math.abs(c.eye[0]-world.trail(c.eye[2]));
  if(gap>world.trailHalfWidth||world.dressing.exclude(c.eye[0],c.eye[2],.15))throw Error('Camera entered obstructed body');
  if(prev&&Math.hypot(...c.eye.map((v,i)=>v-prev.eye[i]))>.12)throw Error('Camera discontinuity');prev=c;
  if(n%18===0){ray.ray.origin.set(c.eye[0],80,c.eye[2]);const hit=ray.intersectObjects(world.terrainMeshes,false)[0];if(!hit)throw Error('Missing camera support');cameraError=Math.max(cameraError,Math.abs(c.eye[1]-hit.point.y-c.clearance));cameraProbes++;}
 }}
 if(cameraError>.10)throw Error('Camera height mismatch');
 return {dressingGrassTested:testedGrass,dressingGrassOverlap:grassOverlap,dressingCameraError:cameraError,dressingCameraProbes:cameraProbes};
}
