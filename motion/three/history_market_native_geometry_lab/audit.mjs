import {registerHooks}from'node:module';import {readFileSync,writeFileSync}from'node:fs';import {createHash}from'node:crypto';import {resolve}from'node:path';import {pathToFileURL}from'node:url';
const here=resolve('.'),repo=resolve(here,'../../nexus_motion_quality/motion/three'),lib=resolve(here,'deps/node_modules/three/build/three.module.js'),req=(ok,m)=>{if(!ok)throw Error(m)},hash=b=>createHash('sha256').update(b).digest('hex'),read=p=>readFileSync(p);
const mapping={'three':lib,'nexus-fir':resolve(repo,'natural_fir_stands.mjs'),'nexus-daylight':resolve(repo,'woodland_daylight.mjs'),'nexus-mantle':resolve(repo,'forest_far_groundcover.mjs'),'nexus-ground-grid':resolve(repo,'road_extension.mjs')};
registerHooks({resolve(spec,ctx,next){return spec in mapping?{url:pathToFileURL(mapping[spec]).href,shortCircuit:true}:next(spec,ctx)}});
const T=await import('three');
req(T.REVISION==='187'&&hash(read(lib))==='104f56145899722094556490d787aae0617cc2fc3382f31df02d724ea1aee341','Three exact source mismatch');
const raw=read(resolve(here,'../history_market_binding_root/proof-market-pair-binding.json'));req(hash(raw)==='d066325f58e8510d3483ae5a71cd6b97e92e64db3ee00fa904f381987e44b6bd','Exact data proof changed');
const proof=JSON.parse(raw),pair=JSON.parse(read(resolve(repo,'history_market_balance_lab/actual_market_pair_receipt.json.txt'))),{plan,facade,joinery}=proof;req(proof.status==='PASS_DATA_SCRIPT_WORLD'&&plan.seed===3338370601&&pair.seed===plan.seed&&pair.status==='PASS_DATA_DENSITY'&&proof.worldRoster.walkRoute.roadIndices.join(',')==='24,34','Exact world or pair changed');
const materialRaw=read(resolve(repo,'history_data_lab/material_expected_manifest.json')),materials=JSON.parse(materialRaw),mapReceipt=JSON.parse(read('decode_receipt.json'));
req(Object.keys(mapReceipt).length===45&&Object.keys(materials.output).every(k=>hash(read('maps/'+k))===materials.output[k]&&mapReceipt[k].pngSha256===materials.output[k]),'Exact material bytes changed');
const sourceTextureLoads=[];
const oldLoad=T.TextureLoader.prototype.load;
// Node geometry only: decode independently verified source pixels into CPU-side DataTexture.
// No GL allocation, material U/V source and geometry build unchanged.
T.TextureLoader.prototype.load=function(path,onLoad,_progress,onError){try{const name=path.split('/').at(-1),m=mapReceipt[name];req(m,'Unknown exact PBR map');const b=read('maps/'+name+'.rgba');req(hash(b)===m.rgbaSha256&&b.length===4*m.width*m.height,'Changed decoded map');const t=new T.DataTexture(Uint8Array.from(b),m.width,m.height,T.RGBAFormat,T.UnsignedByteType);t.flipY=true;t.needsUpdate=true;sourceTextureLoads.push(name);queueMicrotask(()=>onLoad(t));return t;}catch(e){onError(e);return null;}};
const {build}=await import(pathToFileURL(resolve(repo,'history_masonry_native_lab/variant_scene.mjs')).href),scene=new T.Scene();
let neg=false;try{await build(null,new T.Scene())}catch(e){neg=/Dormant/.test(String(e))}req(neg,'Missing explicit opt-in');
const data={plan,facade,joinery,density:{seed:pair.seed,after:pair.after,route:pair.route},materials};
const built=await build(data,scene,{labOnly:true});
T.TextureLoader.prototype.load=oldLoad;
const geo=built.metrics;console.log('native build metric',JSON.stringify({buildingCount:geo.buildingCount,rays:geo.actualWallRayChecks,joined:geo.joinedApertureRays,best:geo.best,stone:geo.stoneCandidates.length},null,2));
const V=(a,b,c)=>new T.Vector3(a,b,c),mix=(a,b,t)=>a.map((x,i)=>x+(b[i]-x)*t),ray=new T.Raycaster();
scene.updateMatrixWorld(true);
const terrain=scene.children.find(o=>o.userData.nexusGrid?.rows===181);req(terrain,'Native terrain missing');
const roadTriangles=facade.road_data.pavement_mesh.triangles.length;
const pavement=scene.children.find(o=>o.isMesh&&!o.geometry.index&&o.geometry.attributes.position.count===roadTriangles*3&&Math.abs(o.geometry.attributes.position.getY(0)-.014)<1e-6);
req(pavement,'Native pavement missing');
const physical=[];scene.traverse(o=>{if(o.isMesh&&!o.isInstancedMesh&&o!==terrain&&o!==pavement&&o.material?.isShaderMaterial!==true)physical.push(o)});
const awningData=proof.worldRoster.props[0];req(proof.worldRoster.props.length===1&&awningData.role==='awning'&&awningData.building==='plot-12','Changed exact requested awning');
const bld=facade.buildings.find(x=>x.id===awningData.building),f=bld.facades[bld.frontage_index],door=f.preexisting_openings.find(x=>x.kind==='door'),a=awningData.xz[0],b=awningData.xz[1],c=awningData.xz[2],d=awningData.xz[3],u=V(b[0]-a[0],0,b[1]-a[1]).normalize(),n=V(d[0]-a[0],0,d[1]-a[1]).normalize(),bottom=awningData.bottom_y_m,top=bottom+awningData.dimensions_m[2];
const w=awningData.dimensions_m[0],dep=awningData.dimensions_m[1],base=V(a[0],0,a[1]),point=(x,y,z)=>base.clone().addScaledVector(u,x).addScaledVector(n,z).add(V(0,y,0));
req(Math.abs(u.dot(n))<1e-6&&Math.abs(Math.hypot(b[0]-a[0],b[1]-a[1])-w)<1e-6,'Awning exact footprint orientation');
req(bottom>=2.35&&Math.abs(bottom-door.y1-.16)<1e-8,'Awning opening relation');
const group=new T.Group();group.name='explicit_source_awning_'+bld.id;
const timber=new T.MeshStandardMaterial({color:'#573b23',roughness:.85}),canvas=new T.MeshStandardMaterial({color:'#b29161',roughness:.9,side:T.DoubleSide});
// Real sloped canopy with thickness; corner source rectangle untouched; no fake actor.
const corners=[point(0,top,0),point(w,top,0),point(w,bottom+.035,dep),point(0,bottom+.035,dep),point(0,top-.035,0),point(w,top-.035,0),point(w,bottom,dep),point(0,bottom,dep)];
const ag=new T.BufferGeometry();ag.setAttribute('position',new T.Float32BufferAttribute(corners.flatMap(x=>x.toArray()),3));ag.setIndex([0,1,2,0,2,3,7,6,5,7,5,4,0,4,5,0,5,1,3,2,6,3,6,7,0,3,7,0,7,4,1,5,6,1,6,2]);ag.computeVertexNormals();group.add(new T.Mesh(ag,canvas));
function beam(start,end,r=.022){const delta=end.clone().sub(start),g=new T.BoxGeometry(r*2,delta.length(),r*2),m=new T.Mesh(g,timber);m.position.copy(start).add(end).multiplyScalar(.5);m.quaternion.setFromUnitVectors(V(0,1,0),delta.normalize());group.add(m);return m;}
const anchors=[];
for(const x of [.065,w-.065]){
 // Signed face depth: source reservation begins 20mm away. Actual attachment
 // bridges exactly to facade surface, verified by short horizontal actual ray.
 for(const y of [top-.055,bottom+.055]){
 const start=point(x,y,.055),toward=n.clone().negate();ray.set(start,toward);ray.near=0;ray.far=.2;const hit=ray.intersectObjects(physical,false)[0];req(hit&&hit.distance<.12&&hit.distance>.015,'Awning lacks real wall bearing');anchors.push({x,y,distance:hit.distance,point:hit.point.toArray()});beam(hit.point.clone().addScaledVector(n,-.003),point(x,y,.04),.015);}
 beam(point(x,top-.055,.035),point(x,bottom+.065,dep-.028),.019);
 beam(point(x,bottom+.055,.035),point(x,bottom+.065,dep-.028),.019);
}
beam(point(.025,bottom+.05,dep-.025),point(w-.025,bottom+.05,dep-.025),.018);
scene.add(group);scene.updateMatrixWorld(true);
const ab=new T.Box3().setFromObject(group);req(ab.min.y>=bottom-1e-5,'Awning underside dropped below exact source');
let undersideRays=0;for(const fx of [.12,.5,.88])for(const fz of [.12,.5,.88]){const p=point(w*fx,2,dep*fz);ray.set(p,V(0,1,0));ray.far=.8;const h=ray.intersectObject(group,true)[0];req(h&&h.point.y>=bottom-1e-5&&h.point.y<=top+.001,'Actual canopy underside not available');undersideRays++;}
// Exact actual awning projected triangles and original native road triangle shapes.
const XZ=v=>[v.x,v.z],cross=(a,b,c)=>(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]),len=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]);
function segDist(p,a,b){const d=[b[0]-a[0],b[1]-a[1]],q=Math.max(0,Math.min(1,((p[0]-a[0])*d[0]+(p[1]-a[1])*d[1])/(d[0]**2+d[1]**2||1)));return len(p,[a[0]+q*d[0],a[1]+q*d[1]])}
function triInside(p,t){const a=t.map((v,i)=>cross(v,t[(i+1)%3],p));return Math.abs(cross(...t))>1e-10&&(a.every(v=>v>=-1e-9)||a.every(v=>v<=1e-9))}
function edgesMeet(a,b,c,d){return cross(a,b,c)*cross(a,b,d)<=0&&cross(c,d,a)*cross(c,d,b)<=0&&Math.max(Math.min(a[0],b[0]),Math.min(c[0],d[0]))<=Math.min(Math.max(a[0],b[0]),Math.max(c[0],d[0]))+1e-9&&Math.max(Math.min(a[1],b[1]),Math.min(c[1],d[1]))<=Math.min(Math.max(a[1],b[1]),Math.max(c[1],d[1]))+1e-9}
function triDist(a,b){if(a.some(p=>triInside(p,b))||b.some(p=>triInside(p,a)))return 0;let min=Infinity;for(let i=0;i<3;i++)for(let j=0;j<3;j++){const x=a[i],y=a[(i+1)%3],z=b[j],q=b[(j+1)%3];if(edgesMeet(x,y,z,q))return 0;min=Math.min(min,segDist(x,z,q),segDist(z,x,y))}return min;}
const rd=facade.road_data.pavement_mesh,rt=rd.triangles.map(t=>t.map(i=>rd.vertices_xz[i]));
let minAwningRoad=Infinity,actualAwningTriangles=0;group.traverse(o=>{if(!o.isMesh)return;const g=o.geometry,p=g.attributes.position,ids=g.index?.array;for(let k=0;k<(ids?.length||p.count);k+=3){const tri=[0,1,2].map(j=>XZ(new T.Vector3().fromBufferAttribute(p,ids?ids[k+j]:k+j).applyMatrix4(o.matrixWorld)));actualAwningTriangles++;for(const r of rt)minAwningRoad=Math.min(minAwningRoad,triDist(tri,r));}});
req(minAwningRoad>=.35-1e-5,'Actual awning road clearance below original gate');
const center=point(w/2,0,dep/2);ray.set(center.clone().add(V(0,4,0)),V(0,-1,0));ray.far=5;const ground=ray.intersectObject(terrain,false)[0];req(ground&&Math.abs(ground.point.y)<1e-4,'Awning site actual ground missing');
// Actual route paving + physical corridor (not actor/crowd): 9 lateral samples each 0.25m along.
let groundSamples=0,blockedSamples=0,groundErr=0;const route=proof.worldRoster.walkRoute.points;
for(let i=1;i<route.length;i++){const aa=route[i-1],bb=route[i],L=Math.hypot(bb[0]-aa[0],bb[1]-aa[1]),v=[-(bb[1]-aa[1])/L,(bb[0]-aa[0])/L];for(let k=0;k<=Math.ceil(L/.25);k++)for(let j=-4;j<=4;j++){
 const p=mix(aa,bb,k/Math.ceil(L/.25)),off=j*.1875,x=p[0]+v[0]*off,z=p[1]+v[1]*off;ray.set(V(x,3,z),V(0,-1,0));ray.far=3.5;const h=ray.intersectObject(pavement,false)[0];req(h,'Actual corridor not paved');groundErr=Math.max(groundErr,Math.abs(h.point.y-.014));groundSamples++;
 ray.set(V(x,2.2,z),V(0,-1,0));ray.far=2.1;if(ray.intersectObjects([...physical,group],true).length)blockedSamples++;
}}
req(!blockedSamples&&groundErr<1e-5,'Actual market corridor blocked or ground mismatch');
// Camera candidates restricted to actual road; portrait frustum sees awning and source buildings.
const cam=new T.PerspectiveCamera(48,9/16,.08,850),target=point(w/2,bottom+.1,dep/2),candidates=[];
for(let i=1;i<route.length;i++)for(let f0=0;f0<=1.001;f0+=.10)for(const h of [1.8,2.5,3.2]){const p=mix(route[i-1],route[i],Math.min(1,f0));cam.position.set(p[0],h,p[1]);cam.lookAt(target);cam.updateMatrixWorld(true);const delta=target.clone().sub(cam.position),dist=delta.length();if(dist<3||dist>22||delta.dot(n)>=-.5)continue;ray.set(cam.position,delta.normalize());ray.far=dist-.25;const blockers=ray.intersectObjects(physical,false);if(blockers.length)continue;
 let visible=0;for(const bld of facade.buildings){const ff=bld.facades[bld.frontage_index],dr=ff.preexisting_openings.find(x=>x.kind==='door');if(!dr)continue;const x=(dr.x0+dr.x1)/2,dd=V(ff.a[0]+(ff.b[0]-ff.a[0])*x/ff.width+ff.normal[0]*.04,1.25,ff.a[1]+(ff.b[1]-ff.a[1])*x/ff.width+ff.normal[1]*.04),z=dd.clone().project(cam),dv=dd.clone().sub(cam.position),di=dv.length();if(di<2||dv.x*ff.normal[0]+dv.z*ff.normal[1]>=-.7||Math.abs(z.x)>.92||Math.abs(z.y)>.88||z.z>1||z.z<-1)continue;ray.set(cam.position,dv.normalize());ray.far=di-.08;if(!ray.intersectObjects(physical,false).length)visible++;}
 candidates.push({position:cam.position.toArray(),quaternion:cam.quaternion.toArray(),dist,visibleDoorCount:visible});
}
candidates.sort((a,b)=>b.visibleDoorCount-a.visibleDoorCount||a.dist-b.dist);
const metrics={status:'PASS_ACTUAL_WORLD_GEOMETRY_ONLY_HERO_CROWD_VISUAL_HOLD',proofSHA256:hash(raw),seed:plan.seed,world:proof.intent.worldID,actualNative:geo,actualMapCpuDecode:{count:45,sourceMapLoads:sourceTextureLoads,glUpload:false},actualAwning:{anchors,undersideRays,minAwningRoad,actualAwningTriangles,groundY:ground.point.y,bounds:ab.min.toArray().concat(ab.max.toArray()),sourceReservation:awningData,geometryOnly:true},actualPavedRoute:{groundSamples,groundErr,blockedSamples,length:proof.worldRoster.walkRoute.length_m},portraitCamera:{candidateCount:candidates.length,best:candidates[0]||null,threshold:3},heroHold:true,crowdHold:true,fullVisualHold:true,rasterCount:0,renderAuthorized:false};
if(!candidates.length||candidates[0].visibleDoorCount<3)metrics.status='HOLD_PORTRAIT_CAMERA_GEOMETRY';
writeFileSync('actual_market_native_geometry_receipt.json',JSON.stringify(metrics,null,2));console.log('final',JSON.stringify({...metrics,actualNative:undefined},null,2));
