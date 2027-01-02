/** NEXUS adapter preserving procedural source tree material/depth atlas.
 * Upstream ProcThreeTree MIT pinned cd8dfc89f6025c0b14b83dc206132b7f8542a41c.
 * No prebuilt scene, no downloaded tree textures. */
import {createForestModel} from './vendor/proc-tree/src/forest/model.js';
import {bakeImpostor,createImpostor} from './vendor/proc-tree/src/impostor.js';
import {terrainGridHeight} from './road_extension.mjs';
import {buildCanopyPlan} from './view_forest_plan.mjs';
const names=['Kapok','Wild Fig','Açaí Palm','Boston Fern','Split Leaf Philodendron'];
function meshTriangles(m){return m.geometry.index.count/3}
export function createCanopyModels(seed){
 return names.map((species,i)=>createForestModel({species,seed:(seed+i*937)%1000000},{resolution:128,detail:i>=3?.15:.18,meshlets:false}));
}
export function createMidModels(seed){return names.slice(0,3).map((species,i)=>createForestModel({species,seed:(seed+i*937)%1000000},{resolution:128,detail:.045,meshlets:false}));}
export function validateModelRoots(models,rows){
 const stats=models.map((model,i)=>{
  const bounds=model.bounds,height=bounds.max.y-bounds.min.y,base=bounds.min.y;
  const bark=model.children.find(m=>m.name==='bark'),attr=bark?.geometry.attributes.position;
  let foot=0;if(attr)for(let i=0;i<attr.count;i++)if(attr.getY(i)<base+height*.075)foot=Math.max(foot,Math.hypot(attr.getX(i),attr.getZ(i)));
  const roots=[];if(attr)for(let j=0;j<attr.count;j++)if(attr.getY(j)<=base+height*.018)roots.push([attr.getX(j),attr.getY(j),attr.getZ(j)]);const samples=roots.filter((_,j)=>j%Math.max(1,Math.floor(roots.length/24))===0).slice(0,32);
  return {name:names[i],height,base,foot,samples,triangles:model.children.reduce((a,m)=>a+meshTriangles(m),0)};
 });
 // Reserve actual trunk envelope across terrain and protected paths. If a
 // procedural recipe exceeds the reserve, fail instead of growing through path.
 let rootRatio=0;for(const r of rows){const p=stats[r.model],ratio=p.foot*r.height/p.height/r.foot;rootRatio=Math.max(rootRatio,ratio);if(ratio>1.04)throw Error('Tree root envelope exceeds clearance '+JSON.stringify({species:r.species,ratio}));}
 return {models:stats,rootRatio};
}
export function preflightViewCanopy({THREE:T,seed,terrainMeshes,trail,views,exclude=()=>false,options={}}){
 const begin=performance.now();
 const surface=(x,z)=>terrainGridHeight(terrainMeshes,x,z),models=createCanopyModels(seed),midModels=createMidModels(seed),baseValidation=validateModelRoots(models,[]),midValidation=validateModelRoots(midModels,[]),footRatios=baseValidation.models.slice(0,3).map((q,i)=>Math.max(q.foot/q.height,midValidation.models[i].foot/midValidation.models[i].height));
 let rootSurfaceProbes=0;
 // World-level root seating is independent of camera/LOD. Every canonical
 // tree is admitted only if BOTH native model detail envelopes fit terrain.
 // A subsequent shot cannot make a previously pruned root reappear.
 function seat(r){let gap=0;
  const c=Math.cos(r.yaw),s=Math.sin(r.yaw);
  for(const validation of [baseValidation,midValidation]){
   const st=validation.models[r.model],scale=r.height/st.height;
   for(const a of st.samples)if(a[1]-st.base<st.height*.012){const x=r.x+(c*a[0]+s*a[2])*scale,z=r.z+(-s*a[0]+c*a[2])*scale,y=r.y+(a[1]-st.base)*scale;let h;try{h=surface(x,z);}catch{return null;}gap=Math.max(gap,y-h);rootSurfaceProbes++}
  }
  const sink=Math.max(.035,gap+.025);return sink>Math.min(1.35,r.height*.065)?null:{sink};
 }
 const plan=buildCanopyPlan({THREE:T,seed,surface,trail,views,exclude,...options,footRatios,seat});
 if(plan.rows.length<100||plan.counts.hero<4)throw Error('Sparse root-seated visible canopy '+JSON.stringify(plan.counts));
 const validation=validateModelRoots(models,plan.rows.filter(r=>r.geometry!=='mid'));validateModelRoots(midModels,plan.rows.filter(r=>r.geometry==='mid'));
 const maxRootBurial=Math.max(...plan.rows.map(r=>r.sink)),pruned=plan.counts.rootRejected;
  let upperTriangles=0,upperShadowTriangles=0;for(const r of plan.rows){let t=r.geometry==='mesh'?validation.models[r.model].triangles:r.geometry==='mid'?midValidation.models[r.model].triangles:2;upperTriangles+=t;if(r.geometry==='mesh'&&r.model<3&&r.near<23)upperShadowTriangles+=t;}
 if(upperTriangles>650000||upperShadowTriangles>330000)throw Error('Planned forest geometry over budget');
 const ray=new T.Raycaster(new T.Vector3(),new T.Vector3(0,-1,0));let maxRootError=0,probes=0;
 const probes0=plan.rows.filter((r,i)=>r.geometry!=='impostor'||i%Math.max(1,Math.floor(plan.rows.length/65))===0);
 for(const r of probes0){ray.ray.origin.set(r.x,1200,r.z);const hit=ray.intersectObjects(terrainMeshes,false)[0];if(!hit)throw Error('Plant outside actual terrain');maxRootError=Math.max(maxRootError,Math.abs(hit.point.y-r.y));probes++}
 if(maxRootError>.002||probes<55)throw Error('Forest grounded raycast failed');
 return {plan,models,midModels,validation,midValidation,maxRootBurial,rootSurfaceProbes,pruned,maxRootError,probes,upperTriangles,upperShadowTriangles,preflightMs:performance.now()-begin};
}
export const GROUND_PREVIEW_LABEL='ground-level-lab-preview-not-premium';
// Deliberately dormant, opt-in only. A high-canopy scenic camera can pass
// root/near collision tests yet obscure the entire distant view. Do NOT
// activate aerial/elevated/scenic routes until actual multi-ray native
// composition proof and visual review have passed. Geometry preflight alone
// is not permission to render a route.
export function assertGroundPreviewViews({mode,views,surface}){
 if(mode!=='ground-level-lab-preview'||typeof surface!=='function'||!Array.isArray(views)||!views.length)throw Error('Dormant forest: explicit ground-level lab preview only; not premium or production');
 for(const v of views){
  if(v.intent!=='ground-preview'||!Array.isArray(v.eye)||v.eye.length!==3||v.eye.some(n=>!Number.isFinite(n)))throw Error('HOLD scenic/elevated/non-preview forest until actual canopy composition proof');
  const ground=surface(v.eye[0],v.eye[2]),height=v.eye[1]-ground;
  if(!Number.isFinite(height)||height<.65||height>3.8)throw Error('HOLD elevated/unsafe canopy camera until actual multi-ray composition proof');
 }
 return GROUND_PREVIEW_LABEL;
}
export async function createViewCanopy({scene,THREE:T,renderer,seed,terrainMeshes,trail,views,exclude=()=>false,mode,options={}}){
 const qualityLabel=assertGroundPreviewViews({mode,views,surface:(x,z)=>terrainGridHeight(terrainMeshes,x,z)});
 const pf=preflightViewCanopy({THREE:T,seed,terrainMeshes,trail,views,exclude,options}),{plan,models,midModels,validation,midValidation,maxRootBurial,rootSurfaceProbes,pruned,maxRootError,probes,upperTriangles,upperShadowTriangles,preflightMs}=pf,group=new T.Group();group.name='script-view-aware-canopy';
 const t0=performance.now();const atlases=models.slice(0,3).map(model=>bakeImpostor(renderer,model,{system:'depth',grid:5,tile:128,supersample:1,brightness:.72}));const bakeMs=performance.now()-t0;
 const batches=new Map(),F=new T.Matrix4(),rot=new T.Quaternion(),scl=new T.Vector3(),p=new T.Vector3(),axis=new T.Vector3(0,1,0),color=new T.Color();
 for(const row of plan.rows){let id=row.model+':'+row.tile+':'+row.geometry+':'+(row.geometry==='mesh'&&row.model<3&&row.near<23?'shadow':'lit');const a=batches.get(id)??[];a.push(row);batches.set(id,a)}
 let triangles=0,shadowTriangles=0,impostors=0,geometryBatches=0;
 for(const subset of batches.values()){
  const head=subset[0],model=(head.geometry==='mid'?midModels:models)[head.model],st=(head.geometry==='mid'?midValidation:validation).models[head.model],matrices=new Float32Array(subset.length*16);
  subset.forEach((r,i)=>{const scale=r.height/st.height;F.compose(p.set(r.x,r.y-st.base*scale-r.sink,r.z),rot.setFromAxisAngle(axis,r.yaw),scl.setScalar(scale)).toArray(matrices,i*16)});
  if(head.geometry==='impostor'){
   const mesh=createImpostor(atlases[head.model],{matrices,fast:true,castShadow:false,receiveShadow:false});
   mesh.name='source-native-impostor:'+head.tile;mesh.castShadow=false;mesh.receiveShadow=false;mesh.computeBoundingBox();mesh.computeBoundingSphere();mesh.frustumCulled=true;
   subset.forEach((r,i)=>mesh.setColorAt(i,color.setScalar(r.tone)));mesh.instanceColor.needsUpdate=true;
   group.add(mesh);triangles+=meshTriangles(mesh)*subset.length;impostors+=subset.length;
  }else{
   // Only meshes within actual foreground camera area may cast shadows.
   for(const part of model.children){if(!part.geometry.index.count)continue;const mesh=new T.InstancedMesh(part.geometry,part.material,subset.length);mesh.name='native-canopy:'+head.tile;
    mesh.instanceMatrix.array=matrices;mesh.instanceMatrix.needsUpdate=true;mesh.customDepthMaterial=part.customDepthMaterial;mesh.customDistanceMaterial=part.customDistanceMaterial;
    mesh.castShadow=head.geometry==='mesh'&&head.model<3&&head.near<23;mesh.receiveShadow=true;mesh.frustumCulled=true;mesh.computeBoundingSphere();
    if(part.name==='leaf'){subset.forEach((r,i)=>mesh.setColorAt(i,color.setScalar(r.tone)));mesh.instanceColor.needsUpdate=true;}
    group.add(mesh);let t=meshTriangles(mesh)*subset.length;triangles+=t;if(mesh.castShadow)shadowTriangles+=t;geometryBatches++;
   }
  }
 }
 if(triangles>650000||shadowTriangles>330000)throw Error('Actual forest geometry or shadow triangle budget exceeded '+JSON.stringify({triangles,shadowTriangles}));
 scene.add(group);scene.updateMatrixWorld(true);
 const rootAnchors=plan.all.map(r=>({at:[r.x,r.y,r.z],tree:r.model,scale:r.height/validation.models[r.model].height,turn:r.yaw,tone:r.tone,foot:r.foot}));
 return {group,plan,models,rootAnchors,counts:{viewForest:{qualityLabel,productionEligible:false,...plan.counts,actualSelected:plan.rows.length,actualHero:plan.rows.filter(r=>r.geometry==='mesh'&&r.model<3).length,actualMid:plan.rows.filter(r=>r.geometry==='mid').length,triangles,shadowTriangles,impostors,geometryBatches,batches:batches.size,maxRootError,probes,maxRootBurial,rootSurfaceProbes,pruned,upperTriangles,upperShadowTriangles,preflightMs,bakeMs,rootRatio:validation.rootRatio,models:validation.models.map(({samples,...q})=>q),midModels:midValidation.models.map(({samples,...q})=>q)}},update(camera,t,wind){[...models,...midModels].forEach(model=>model.updateWind?.(t,.22,{direction:65}));},dispose(){scene.remove(group);for(const mesh of [...group.children])mesh.dispose?.();group.clear();for(const atlas of atlases)atlas.dispose?.();for(const model of [...models,...midModels])model.dispose?.();}};
}
