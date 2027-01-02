/** Original dormant long-distance aggregated canopy relief, source-backed by exact Proc leaf geometry/colors.
 * Reference existing tropical_valley cellular canopy concept only. No billboard/cards, no new ground geometry,
 * no individual far stems or true alpha coverage claim. No rendering.
 */
import {makeScriptTriangleSampler} from './script_world_triangle_sampler.mjs';
import {createForestModel} from './vendor/proc-tree/src/forest/model.js';
const species=['English Oak','European Beech','Scots Pine'];
import {hash} from './view_forest_sources/random.mjs';
const unit=(i,j,k)=>hash(i,j,k)/4294967296,clamp=(x,a,b)=>Math.min(b,Math.max(a,x));
const smooth=(a,b,x)=>{const q=clamp((x-a)/(b-a),0,1);return q*q*(3-2*q)};
function noise(x,z,seed){let i=Math.floor(x),j=Math.floor(z),a=smooth(0,1,x-i),b=smooth(0,1,z-j);return (1-b)*((1-a)*unit(i,j,seed)+a*unit(i+1,j,seed))+b*((1-a)*unit(i,j+1,seed)+a*unit(i+1,j+1,seed));}
const linear=v=>v<=.04045?v/12.92:((v+.055)/1.055)**2.4;
function sourceProfile(model){
 const leaf=model.children.find(m=>m.name==='leaf'),p=leaf?.geometry?.attributes?.position,c=leaf?.geometry?.attributes?.color,image=leaf?.material?.map?.image;
 if(!p?.count||!c?.count||c.count!==p.count||!image?.data||image.data.length!==image.width*image.height*4)throw Error('HOLD exact source foliage profile unavailable');
 let radius=0,meanVertex=[0,0,0],tex=[0,0,0],count=0;
 for(let i=0;i<p.count;i++){radius=Math.max(radius,Math.hypot(p.getX(i),p.getZ(i)));meanVertex[0]+=c.getX(i)/p.count;meanVertex[1]+=c.getY(i)/p.count;meanVertex[2]+=c.getZ(i)/p.count;}
 const height=model.bounds.max.y-model.bounds.min.y,base=model.bounds.min.y,bins=new Array(8).fill(0),samples=new Array(8).fill(0);
 for(let i=0;i<p.count;i++){const q=Math.min(7,Math.floor(Math.hypot(p.getX(i),p.getZ(i))/radius*8));bins[q]=Math.max(bins[q],(p.getY(i)-base)/height);samples[q]++}
 if(bins.some(x=>x<=0))throw Error('Sparse actual source crown profile');
 for(let i=0;i<image.data.length;i+=4){if(image.data[i+3]<128)continue;for(let k=0;k<3;k++){let v=image.data[i+k]/255;tex[k]+=leaf.material.map.colorSpace==='srgb'?linear(v):v}count++;}
 if(!count)throw Error('Empty actual source leaf pigment');const color=tex.map((v,i)=>v/count*meanVertex[i]);
 return {radius,height,bins,samples,leafVertices:p.count,color,opaqueColorPixels:count,textureWidth:image.width,textureHeight:image.height};
}
function axis(limit,inner){const a=[0];function add(end,step){let old=a.at(-1),n=Math.ceil((end-old)/step);if(n>0)for(let i=1;i<=n;i++)a.push(old+(end-old)*i/n)}add(inner,14);add(Math.min(limit,500),12);add(limit,42);return [...a.slice(1).reverse().map(x=>-x),...a]}
export async function buildTrackingFarCanopy({THREE:T,compiled,world,terrain,local,rawTracking,mode}){
 if(mode!=='script-world-temperate-tracking-far-geometry-lab'||world.biome!=='temperate_forest'||world.seed!==2317164661||local?.stats?.localCrownEnvelopeProxy<world.vegetation_cover||compiled.worlds[world.id]!==world||!local?.stats?.geometryPass||local.stats.seed!==world.seed||local.renderAuthorized!==false||local.productionEligible!==false)throw Error('HOLD requires strict actual local vegetation gate');
 const bytes=await crypto.subtle.digest('SHA-256',new TextEncoder().encode(rawTracking)),sha=[...new Uint8Array(bytes)].map(x=>x.toString(16).padStart(2,'0')).join('');if(sha!==local.stats.actualTrackingSourceHashes.tracking)throw Error('HOLD exact tracking bytes mismatch');const tracking=JSON.parse(rawTracking);if(tracking.samples.length!==121||tracking.actualBoxes.length!==121||tracking.renderAuthorized!==false||tracking.worldId!==world.id)throw Error('HOLD actual tracking receipt');
 const sampler=makeScriptTriangleSampler(T,world,terrain),surface=sampler.at,seed=world.seed,inner=local.stats.farLimit,limit=world.distance_m;
 if(limit<=inner||limit>3500||inner<80)throw Error('HOLD unsupported far aggregate distance');
 const models=species.map((sp,i)=>createForestModel({species:sp,seed:(seed+i*937)%1000000},{resolution:128,detail:.12,meshlets:false}));if(models.some((m,i)=>m.recipe?.species!==species[i]))throw Error('HOLD incompatible temperate source');const profiles=models.map(sourceProfile);models.forEach(m=>m.dispose());
 const axes=axis(limit,inner),n=axes.length,verts=[],cols=[],ids=[],groundY=[],ofs=[],boundsMin=Infinity;
 const crownSpacing=local.stats.spacing;
 function top(x,z){const i=Math.floor(x/crownSpacing),j=Math.floor(z/crownSpacing);let best=0,tone=[0,0,0];
  for(let a=i-2;a<=i+2;a++)for(let b=j-2;b<=j+2;b++){const type=unit(a,b,seed^0x731)<.22?2:unit(a,b,seed^0x894)<.53?0:1,p=profiles[type],cx=(a+.18+.64*unit(a,b,seed^123))*crownSpacing,cz=(b+.18+.64*unit(a,b,seed^321))*crownSpacing,s=.78+.42*unit(a,b,seed^98),rad=Math.hypot(x-cx,z-cz)/(p.radius*s);if(rad>1)continue;
   const q=clamp(rad*8-.5,0,7),k=Math.floor(q),f=q-k,h=(p.bins[k]*(1-f)+p.bins[Math.min(7,k+1)]*f)*p.height*s;if(h>best){best=h;tone=p.color.map(c=>c*(.82+.32*unit(a,b,seed^0x74)));}}
  return {height:best,color:tone};
 }
 const cells=[];let possibleArea=0;
 for(let j=0;j<n-1;j++)for(let i=0;i<n-1;i++){
  const x=(axes[i]+axes[i+1])/2,z=(axes[j]+axes[j+1])/2;if(Math.max(Math.abs(x),Math.abs(z))<inner)continue;
  const area=(axes[i+1]-axes[i])*(axes[j+1]-axes[j]),slope=Math.hypot(surface(x+1,z)-surface(x-1,z),surface(x,z+1)-surface(x,z-1))/2;
  const rank=.72*noise(x*.009,z*.009,seed^0x513)+.28*noise(x*.025+151,z*.025-17,seed^0x17)-.2*clamp(slope,0,1);possibleArea+=area;cells.push({i,j,area,rank});
 }
 cells.sort((a,b)=>b.rank-a.rank||a.j-b.j||a.i-b.i);let retainedArea=0;const use=new Set();for(const c of cells){if(retainedArea>=possibleArea*world.vegetation_cover)break;use.add(c.i+':'+c.j);retainedArea+=c.area}
 // Actual terrain heights at every roof vertex. No source root or terrain mutation. Continuous relief only.
 let minOffset=Infinity,maxOffset=0;
 for(const z of axes)for(const x of axes){const ground=surface(x,z),v=top(x,z),edge=smooth(inner,inner+24,Math.max(Math.abs(x),Math.abs(z))),height=Math.max(.2,v.height)*Math.max(.02,edge);groundY.push(ground);ofs.push(height);verts.push(x,ground+height,z);const color=v.height>.1?v.color:profiles[0].color.map(c=>c*.65);cols.push(...color);minOffset=Math.min(minOffset,height);maxOffset=Math.max(maxOffset,height);}
 let actualArea=0,omittedLow=0;
 for(const c of cells){if(!use.has(c.i+':'+c.j))continue;const a=c.j*n+c.i,b=a+1,d=a+n,e=d+1;
  // Omit unbacked canopy holes instead of fabricating a cloud/ground overlay at those corners.
  for(const tri of [[a,d,b],[b,d,e]]){if(tri.some(k=>ofs[k]<.08)){omittedLow++;continue}ids.push(...tri);actualArea+=c.area/2;}
 }
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(verts,3));g.setAttribute('color',new T.Float32BufferAttribute(cols,3));g.setIndex(ids);g.computeVertexNormals();g.computeBoundingSphere();
 const mesh=new T.Mesh(g,new T.MeshStandardMaterial({vertexColors:true,roughness:1,color:0xffffff}));mesh.name='script-far-canopy-source-profile-geometry-lab-not-premium';mesh.receiveShadow=true;mesh.castShadow=false;mesh.updateMatrixWorld(true);
 const roofTris=ids.length/3,combined=local.stats.upperTriangles+roofTris;
 let maxGroundRayError=0,roofRayProof=0,roofMinClear=Infinity,groundRays=0;
 const ray=new T.Raycaster(new T.Vector3(),new T.Vector3(0,-1,0)),usedCells=cells.filter(c=>use.has(c.i+':'+c.j));
 for(let k=0;k<usedCells.length;k+=Math.max(1,Math.floor(usedCells.length/100))){const c=usedCells[k],x=(axes[c.i]+axes[c.i+1])/2,z=(axes[c.j]+axes[c.j+1])/2,ground=surface(x,z);ray.ray.origin.set(x,world.relief_m+100,z);const gh=ray.intersectObjects(terrain.meshes,false)[0],rh=ray.intersectObject(mesh,false)[0];if(!gh)throw Error('Actual far canopy ground missing');maxGroundRayError=Math.max(maxGroundRayError,Math.abs(gh.point.y-ground));groundRays++;if(rh){roofRayProof++;roofMinClear=Math.min(roofMinClear,rh.point.y-gh.point.y);}}
 const localGroup=local.group;localGroup.updateMatrixWorld(true);let cameraSamples=0,farVisible=0,farBehindLocal=0,targetBlocked=0,cameras=0;
 let actualAabbRays=0;
 for(let tick=0;tick<tracking.samples.length;tick++){const q=tracking.samples[tick],b=tracking.actualBoxes[tick],eye=new T.Vector3(...q.eye),center=b.min.map((x,i)=>(x+b.max[i])/2),h=b.max[1]-b.min[1],points=[[center[0],b.max[1]-.07,center[2]],[center[0],center[1],center[2]],[b.min[0]+.06,b.min[1]+h*.75,center[2]],[b.max[0]-.06,b.min[1]+h*.75,center[2]],[center[0],b.min[1]+h*.4,center[2]]];
  for(const pos of points){const dir=new T.Vector3(...pos).sub(eye),d=dir.length();actualAabbRays++;if(new T.Raycaster(eye,dir.normalize(),.05,d-.05).intersectObject(mesh,false).length)targetBlocked++;}
  // Actual sampled tracking poses for far visibility; not full per-pixel visibility.
  if(tick%12!==0&&tick!==120)continue;cameras++;const camera=new T.PerspectiveCamera(50,1080/1920,.05,6500);camera.position.copy(eye);camera.setFocalLength(q.focalMm);camera.quaternion.set(...q.quat);camera.updateMatrixWorld(true);camera.updateProjectionMatrix();
  for(let iy=0;iy<7;iy++)for(let ix=0;ix<7;ix++){const r=new T.Raycaster();r.setFromCamera(new T.Vector2((ix-3)*.28,(iy-3)*.28),camera);const h=r.intersectObject(mesh,false)[0];cameraSamples++;if(!h)continue;const block=r.intersectObjects([...localGroup.children,...terrain.meshes],false)[0];if(block&&block.distance<h.distance)farBehindLocal++;else farVisible++;}
 }
 const coverage=actualArea/possibleArea,geometryPass=combined<=650000&&local.stats.shadowTriangles<=330000&&maxGroundRayError<.002&&roofRayProof>=55&&roofMinClear>0&&!targetBlocked&&coverage>=world.vegetation_cover*.80;
 return {mesh,stats:{seed,scope:'actual aggregated far relief; no individual far trees or alpha foliage coverage',sourceProfiles:profiles,species,crownSpacing,inner,limit,vertices:verts.length/3,roofTris,combinedUpperTriangles:combined,shadowTriangles:local.stats.shadowTriangles,coverage,requestedCover:world.vegetation_cover,possibleArea,actualArea,omittedLow,roofMinClear,maxOffset,groundRays,roofRayProof,maxGroundRayError,cameras,cameraSamples,actualAabbRays,farVisible,farBehindLocal,targetBlocked,geometryPass,reasons:['HOLD aggregate canopy is not individually rooted trees or premium visual','HOLD local native far impostors unbound','HOLD prior actor AABB receipts only; combined native skin/scene render unverified']},renderAuthorized:false,productionEligible:false,qualityHold:true,dispose(){g.dispose();mesh.material.dispose()}};
}
