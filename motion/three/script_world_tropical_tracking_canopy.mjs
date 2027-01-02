/** Dormant actual script-world vegetation binding. Existing exact native Proc geometry,
 * existing Apache Poisson sampler; no fabricated visible trail or nexusGrid. */
import {makeScriptTriangleSampler} from './script_world_triangle_sampler.mjs';
import {verifyScriptGroundPaths} from './script_native_path_lab/path_gate.mjs';
import {validateModelRoots} from './view_forest_native.mjs';
import {createForestModel} from './vendor/proc-tree/src/forest/model.js';
const species=['Kapok','Wild Fig','Açaí Palm'];
import {poissonDisk} from './view_forest_sources/poisson.mjs';
import {hash} from './view_forest_sources/random.mjs';
const unit=(a,b,c)=>hash(a,b,c)/4294967296,clamp=(x,a,b)=>Math.min(b,Math.max(a,x));
const distSeg=(x,z,a,b)=>{const dx=b[0]-a[0],dz=b[1]-a[1],k=clamp(((x-a[0])*dx+(z-a[1])*dz)/(dx*dx+dz*dz||1),0,1);return Math.hypot(x-a[0]-k*dx,z-a[1]-k*dz)};
const known={tracking:'4c2392e6c8b83043f493edc5e2abccd23aab201419c91603168784aa610c4f99',curve:'87f5639200ce0e6be023ef518d80514bc27aa8fdfdba84030277a120a8e845a6',proposal:'cf506ce6dc815dc70ef4f0ae00b4428a0b9c701ca65801012e6643a46857b51a'};
async function verifyRaw(raw){const enc=new TextEncoder();for(const k of Object.keys(known)){if(typeof raw?.[k]!=='string')throw Error('Missing exact tracking source '+k);const bytes=await crypto.subtle.digest('SHA-256',enc.encode(raw[k])),sha=[...new Uint8Array(bytes)].map(x=>x.toString(16).padStart(2,'0')).join('');if(sha!==known[k])throw Error('HOLD tracking source bytes mismatch '+k);}return Object.fromEntries(Object.keys(known).map(k=>[k,JSON.parse(raw[k])]))}
function sceneEnvelope(T,c,w,t,surface,receipt){
 const path=verifyScriptGroundPaths(T,c,{[w.id]:t.binding},{labOnly:true}),{tracking,curve,proposal}=receipt;
 if(JSON.stringify(proposal.proposed_compiled)!==JSON.stringify(c)||tracking.status!=='actual_bounded_tracking_camera_geometry_pass'||tracking.renderAuthorized!==false||curve.status!=='actual_walk_pose_geometry_pass_native_render_hold'||curve.renderAuthorized!==false||tracking.actorId!==curve.actorId||tracking.worldId!==w.id||tracking.sourceCurveSha256!==curve.curveProposal.curveSha256||tracking.samples.length!==121||tracking.actualBoxes.length!==121||curve.rows.length!==121)throw Error('HOLD exact 121-tick actual tracking and source curve required');
 const routes=[],views=[],eyes=[];let maxActualRootError=0,minActualCameraGround=Infinity;
 for(let i=0;i<121;i++){const q=tracking.samples[i],b=tracking.actualBoxes[i],r=curve.rows[i];if(q.tick!==i||b.tick!==i||r.tick!==i)throw Error('Actual tick discontinuity');
  const expected=r.expectedRoot,actualGround=surface(expected[0],expected[2]);maxActualRootError=Math.max(maxActualRootError,Math.abs(actualGround-expected[1]));
  const ground=surface(q.eye[0],q.eye[2]);minActualCameraGround=Math.min(minActualCameraGround,q.eye[1]-ground);if(q.eye[1]-ground<1.35)throw Error('HOLD actual tracking camera ground collision');
  const camera=new T.PerspectiveCamera(50,1080/1920,.05,6500);camera.position.set(...q.eye);camera.setFocalLength(q.focalMm);camera.quaternion.set(...q.quat);camera.updateMatrixWorld(true);camera.updateProjectionMatrix();
  views.push({camera,frustum:new T.Frustum().setFromProjectionMatrix(new T.Matrix4().multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse)),eye:camera.position.clone(),look:new T.Vector3(...q.target),box:b,tick:i});eyes.push(q.eye);
  if(i>0){const prev=tracking.samples[i-1],bb=tracking.actualBoxes[i-1],rr=curve.rows[i-1],center=x=>[(x.min[0]+x.max[0])/2,(x.min[2]+x.max[2])/2],radius=x=>Math.hypot(x.max[0]-x.min[0],x.max[2]-x.min[2])/2;routes.push({a:center(bb),b:center(b),clear:Math.max(radius(bb),radius(b))+.35,height:Math.max(bb.max[1]-rr.expectedRoot[1],b.max[1]-expected[1])+.35});routes.push({a:[prev.eye[0],prev.eye[2]],b:[q.eye[0],q.eye[2]],clear:.75,height:Math.max(prev.eye[1]-surface(prev.eye[0],prev.eye[2]),q.eye[1]-ground)+.5});}
 }
 if(maxActualRootError>.002)throw Error('HOLD actual root curve not bound to current terrain');return {views,routes,eyes,path,maxActualRootError,minActualCameraGround,actorBoxReceipts:121};
}
/** Empirical source-hull density calibration, not a visual-coverage guarantee. */
export function deriveTrackingDensitySpacing(baseline,world){
 const b=baseline?.stats;if(!b||!baseline.qualityHold||baseline.renderAuthorized!==false||b.seed!==world.seed||!b.geometryPass||b.requestedCover!==world.vegetation_cover||!Number.isFinite(b.localCrownEnvelopeProxy)||b.localCrownEnvelopeProxy<=0||b.localCrownEnvelopeProxy>=1||!Number.isFinite(b.meanLocalCrownArea)||b.meanLocalCrownArea<=0||!Number.isInteger(b.localCenterCount)||b.localCenterCount<10||!Number.isFinite(b.spacing)||b.spacing<7.6||b.spacing>14)throw Error('HOLD verified actual measured density baseline required');
 const observedDensity=b.localCenterCount/(world.extent_m**2),overlapFactor=-Math.log1p(-b.localCrownEnvelopeProxy)/(observedDensity*b.meanLocalCrownArea),targetDensity=-Math.log1p(-world.vegetation_cover)/(overlapFactor*b.meanLocalCrownArea),spacing=clamp(b.spacing*Math.sqrt(observedDensity/targetDensity),7.6,b.spacing);
 return {observedDensity,targetDensity,overlapFactor,meanLocalCrownArea:b.meanLocalCrownArea,baselineSpacing:b.spacing,spacing,observedCover:b.localCrownEnvelopeProxy,targetCover:world.vegetation_cover};
}
export async function preflightTrackingTropicalVegetation({THREE:T,compiled,world,terrain,mode,rawReceipts,reverseViews=false,densityBaseline}){
 if(!['script-world-tropical-tracking-geometry-lab','script-world-tropical-tracking-density-lab'].includes(mode)||world?.biome!=='tropical_forest'||world.seed!==79043701)throw Error('HOLD exact verified tropical tracking geometry lab only');
 if(Object.keys(compiled?.worlds??{}).length!==1||compiled.worlds[world.id]!==world)throw Error('HOLD exact compiled world required');
 const receipt=await verifyRaw(rawReceipts),calibration=mode==='script-world-tropical-tracking-density-lab'?deriveTrackingDensitySpacing(densityBaseline,world):null;
 const begin=performance.now(),sampler=makeScriptTriangleSampler(T,world,terrain),surface=sampler.at;
 const env=sceneEnvelope(T,compiled,world,terrain,surface,receipt);if(reverseViews)env.views.reverse();
 const create=detail=>species.map((sp,i)=>createForestModel({species:sp,seed:(world.seed+i*937)%1000000},{resolution:128,detail,meshlets:false})),models=create(.12),fullModels=models,mid=create(.025),hval=validateModelRoots(models,[]),mval=validateModelRoots(mid,[]);
 if(models.some((m,i)=>m.recipe?.species!==species[i])||mid.some((m,i)=>m.recipe?.species!==species[i]))throw Error('HOLD exact tropical source recipe mismatch');
 const ratios=hval.models.map((s,i)=>Math.max(s.foot/s.height,mval.models[i].foot/mval.models[i].height));
 const canonical=[],selected=[],seed=world.seed,half=world.extent_m/2,range=Math.min(world.distance_m,half+128),density=.60+.35*world.vegetation_cover,spacing=calibration?.spacing??(10.6+3.0*(.89-world.vegetation_cover));
 let rejected={density:0,route:0,root:0,slope:0},rootProbes=0;
 const low=(model,scale,base,height)=>{let radius=0;for(const mesh of model.children){const a=mesh.geometry.attributes.position;for(let i=0;i<a.count;i++)if((a.getY(i)-base)*scale<=height)radius=Math.max(radius,Math.hypot(a.getX(i),a.getZ(i))*scale)}return radius;};
 const maxClearHeight=Math.max(...env.routes.map(r=>r.height),2.4)+1.35,lowRatioCache=new Map();
 function lowEnvelope(type,h){const key=type+':'+Math.round(h*2),existing=lowRatioCache.get(key);if(existing!==undefined)return existing;const ht=Math.round(h*2)/2-.25,rv=Math.max(low(models[type],ht/hval.models[type].height,hval.models[type].base,maxClearHeight)/(ht||1),low(mid[type],ht/mval.models[type].height,mval.models[type].base,maxClearHeight)/(ht||1));lowRatioCache.set(key,rv);return rv*h}
 const safe=(x,z,foot)=>env.routes.every(r=>distSeg(x,z,r.a,r.b)>=foot+r.clear);
 function seat(r){let gap=0,c=Math.cos(r.yaw),s=Math.sin(r.yaw);for(const val of [hval,mval]){const st=val.models[r.model],scale=r.height/st.height;for(const a of st.samples)if(a[1]-st.base<st.height*.012){const x=r.x+(c*a[0]+s*a[2])*scale,z=r.z+(-s*a[0]+c*a[2])*scale,y=r.y+(a[1]-st.base)*scale;try{gap=Math.max(gap,y-surface(x,z));rootProbes++}catch{return null;}}}
  const sink=Math.max(.035,gap+.025);return sink>Math.min(1.35,r.height*.065)?null:sink;}
 const farLimit=range,ts=64;
 for(let i=Math.floor(-range/ts);i<Math.ceil(range/ts);i++)for(let j=Math.floor(-range/ts);j<Math.ceil(range/ts);j++){
  const a=poissonDisk(i*ts,j*ts,ts,spacing,seed);
  for(let k=0;k<a.length;k+=3){const x=a[k],z=a[k+1];if(Math.abs(x)>range||Math.abs(z)>range)continue;const ix=Math.round(x*100),iz=Math.round(z*100),y=surface(x,z),slope=Math.hypot(surface(x+1,z)-surface(x-1,z),surface(x,z+1)-surface(x,z-1))/2;
   if(slope>1.05){rejected.slope++;continue}if(a[k+2]>density*(1-.24*slope)){rejected.density++;continue}
   const type=unit(ix,iz,seed+33)<.22?2:unit(ix,iz,seed+17)<.52?0:1,h=hval.models[type].height*(.82+.36*unit(ix,iz,seed+66)),foot=Math.max(.55,ratios[type]*h*1.06);
   const envelope=Math.max(foot,lowEnvelope(type,h)+.15);if(!safe(x,z,envelope)){rejected.route++;continue;}
   const row={id:ix+':'+iz,x,y,z,height:h,foot,lowEnvelope:envelope,model:type,tile:i+':'+j,yaw:unit(ix,iz,seed+81)*Math.PI*2,tone:.8+.18*unit(ix,iz,seed+107),slope};
   const sink=seat(row);if(sink===null){rejected.root++;continue}row.sink=sink;const hClear=maxClearHeight-1.35+sink,actualEnvelope=Math.max(foot,low(models[type],h/hval.models[type].height,hval.models[type].base,hClear),low(mid[type],h/mval.models[type].height,mval.models[type].base,hClear));if(!safe(x,z,actualEnvelope)){rejected.route++;continue}row.lowEnvelope=Math.max(row.lowEnvelope,actualEnvelope);canonical.push(row);
  }
 }
 const fullRootRatio=validateModelRoots(models,canonical).rootRatio,midRootRatio=validateModelRoots(mid,canonical).rootRatio;
 // Camera selection never alters accepted world anchors. Whole-scene far coverage is explicitly not claimed.
 const sphere=new T.Sphere(),p=new T.Vector3();
 for(const r of canonical){sphere.center.set(r.x,r.y+r.height*.54-r.sink,r.z);sphere.radius=r.height*.72;let score=0,dist=Infinity,near=Infinity;for(const v of env.views){const d=v.eye.distanceTo(sphere.center);near=Math.min(near,Math.hypot(r.x-v.eye.x,r.z-v.eye.z));if(!v.frustum.intersectsSphere(sphere))continue;dist=Math.min(dist,d);score=Math.max(score,sphere.radius/Math.max(1,d)*v.camera.projectionMatrix.elements[5])}if(score>.009)selected.push({...r,score,dist,near});}
 selected.sort((a,b)=>b.score-a.score||a.id.localeCompare(b.id));const hero=new Set(selected.filter(r=>r.near<45&&r.score>.13&&r.sink<=.45).slice(0,18).map(r=>r.id)),midIds=new Set(selected.filter(r=>!hero.has(r.id)&&r.dist<150&&r.score>.055).slice(0,32).map(r=>r.id));
 const kept=selected.slice(0,780).map(r=>({...r,geometry:hero.has(r.id)?'mesh':midIds.has(r.id)?'mid':'impostor-reserved'}));
 const actual=kept.filter(r=>r.geometry!=='impostor-reserved');let triangles=0,shadowTriangles=0;
 const group=new T.Group();group.name='actual-script-world-vegetation-geometry-lab-not-production';const matrix=new T.Matrix4(),scale=new T.Vector3(),position=new T.Vector3(),rot=new T.Quaternion(),axis=new T.Vector3(0,1,0),color=new T.Color();
 for(const row of actual){const isMid=row.geometry==='mid',model=(isMid?mid:models)[row.model],st=(isMid?mval:hval).models[row.model],s=row.height/st.height;
  matrix.compose(position.set(row.x,row.y-st.base*s-row.sink,row.z),rot.setFromAxisAngle(axis,row.yaw),scale.setScalar(s));
  for(const part of model.children){if(!part.geometry.index.count)continue;const mesh=new T.InstancedMesh(part.geometry,part.material,1);mesh.setMatrixAt(0,matrix);mesh.name='actual-script-tree:'+row.id+':'+part.name;mesh.castShadow=!isMid&&row.near<23;mesh.receiveShadow=true;mesh.customDepthMaterial=part.customDepthMaterial;if(part.name==='leaf')mesh.setColorAt(0,color.setScalar(row.tone));mesh.computeBoundingSphere();group.add(mesh);const n=part.geometry.index.count/3;triangles+=n;if(mesh.castShadow)shadowTriangles+=n;}
 }
 group.updateMatrixWorld(true);
 const reserved=kept.length-actual.length,upperTriangles=triangles+reserved*2;
 const ray=new T.Raycaster(new T.Vector3(),new T.Vector3(0,-1,0));let maxRootError=0,independentRays=0;
 for(const r of kept.filter((r,i)=>r.geometry!=='impostor-reserved'||i%Math.max(1,Math.floor(kept.length/65))===0)){ray.ray.origin.set(r.x,world.relief_m+100,r.z);const hit=ray.intersectObjects(terrain.meshes,false)[0];if(!hit)throw Error('Actual tree outside triangle terrain');maxRootError=Math.max(maxRootError,Math.abs(hit.point.y-r.y));independentRays++;}
 let cameraOcclusions=0,actorSightlineRays=0;
 for(const v of env.views){const b=v.box,c=b.min.map((x,i)=>(x+b.max[i])/2),h=b.max[1]-b.min[1],points=[[c[0],b.max[1]-.07,c[2]],[c[0],c[1],c[2]],[b.min[0]+.06,b.min[1]+h*.75,c[2]],[b.max[0]-.06,b.min[1]+h*.75,c[2]],[c[0],b.min[1]+h*.4,c[2]]];for(const pos of points){const dir=new T.Vector3(...pos).sub(v.eye),d=dir.length();if(d<.1)throw Error('Bad actual AABB target');const q=new T.Raycaster(v.eye,dir.normalize(),.05,d-.05);actorSightlineRays++;if(q.intersectObjects(group.children,false).length)cameraOcclusions++;}}
 // Actual source leaf convex-envelope projection. Holes/alpha not counted as visibility; not an occupancy proof.
 function hull(model){const pts=[];for(const part of model.children)if(part.name==='leaf'){const a=part.geometry.attributes.position;for(let i=0;i<a.count;i++)pts.push([a.getX(i),a.getZ(i)])}if(pts.length<3)throw Error('Actual leaf geometry missing');pts.sort((a,b)=>a[0]-b[0]||a[1]-b[1]);const cross=(a,b,c)=>(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]);const lower=[],upper=[];for(const q of pts){while(lower.length>=2&&cross(lower.at(-2),lower.at(-1),q)<=0)lower.pop();lower.push(q)}for(let i=pts.length-1;i>=0;i--){const q=pts[i];while(upper.length>=2&&cross(upper.at(-2),upper.at(-1),q)<=0)upper.pop();upper.push(q)}lower.pop();upper.pop();const ring=[...lower,...upper];return {ring,radius:Math.max(...ring.map(q=>Math.hypot(...q)))}}
 const hulls=models.map(hull),sourceCrownAreas=hulls.map(h=>Math.abs(h.ring.reduce((a,q,i)=>{const r=h.ring[(i+1)%h.ring.length];return a+q[0]*r[1]-q[1]*r[0]},0))/2),localCenters=canonical.filter(r=>Math.abs(r.x)<=half&&Math.abs(r.z)<=half),meanLocalCrownArea=localCenters.reduce((a,r)=>a+sourceCrownAreas[r.model]*(r.height/hval.models[r.model].height)**2,0)/Math.max(1,localCenters.length),crowns=canonical.map(r=>{const h=hulls[r.model],s=r.height/hval.models[r.model].height;return {x:r.x,z:r.z,c:Math.cos(r.yaw),s:Math.sin(r.yaw),scale:s,r:h.radius*s,ring:h.ring}});
 function inside(c,x,z){const dx=x-c.x,dz=z-c.z;if(Math.hypot(dx,dz)>c.r)return false;const u=(c.c*dx-c.s*dz)/c.scale,v=(c.s*dx+c.c*dz)/c.scale;for(let i=0;i<c.ring.length;i++){const a=c.ring[i],b=c.ring[(i+1)%c.ring.length];if((b[0]-a[0])*(v-a[1])-(b[1]-a[1])*(u-a[0])<0)return false}return true}
 let hits=0,n=0;
 for(let x=-half+1;x<half;x+=3)for(let z=-half+1;z<half;z+=3){n++;if(crowns.some(c=>inside(c,x,z)))hits++;}
 let minRouteGap=Infinity,minActualLowGap=Infinity;for(const r of canonical)for(const q of env.routes)minRouteGap=Math.min(minRouteGap,distSeg(r.x,r.z,q.a,q.b)-r.lowEnvelope-q.clear);
 for(const r of actual){const height=maxClearHeight-1.35+r.sink,actualRadius=Math.max(r.foot,low(models[r.model],r.height/hval.models[r.model].height,hval.models[r.model].base,height),low(mid[r.model],r.height/mval.models[r.model].height,mval.models[r.model].base,height));for(const q of env.routes)minActualLowGap=Math.min(minActualLowGap,distSeg(r.x,r.z,q.a,q.b)-actualRadius-q.clear);}
 const localCover=hits/n,geometryPass=hero.size>=4&&upperTriangles<=650000&&shadowTriangles<=330000&&maxRootError<=.002&&independentRays>=55&&minRouteGap>=-1e-8&&minActualLowGap>=-1e-8&&!cameraOcclusions;
 const reasons=[];if(!geometryPass)reasons.push('HOLD actual geometry/root/hero/camera gate');if(localCover<world.vegetation_cover)reasons.push('HOLD requested local crown coverage not met');if(farLimit<world.distance_m)reasons.push('HOLD full far vegetation scope unsupported');if(reserved)reasons.push('HOLD native far impostor raster not bound');
 return {group,canonical,selected:kept,stats:{seed,biome:world.biome,requestedCover:world.vegetation_cover,spacing,localCenterCount:localCenters.length,meanLocalCrownArea,sourceCrownAreas,calibration,localCrownEnvelopeProxy:localCover,localCoverageProbeCount:n,canonical:canonical.length,selected:kept.length,hero:hero.size,mid:actual.length-hero.size,reservedFar:reserved,triangles,upperTriangles,shadowTriangles,rootProbes,independentRays,maxRootError,minRouteGap,minActualLowGap,fullRootRatio,midRootRatio,leafHullVertices:hulls.map(h=>h.ring.length),cameraOcclusions,actorSightlineRays,actualTrackingSourceHashes:known,actualTrackingRootError:env.maxActualRootError,minActualCameraGround:env.minActualCameraGround,actualBoxReceipts:env.actorBoxReceipts,species,sourceHeroTriangles:hval.models.map(s=>s.triangles),sourceMidTriangles:mval.models.map(s=>s.triangles),cameraViews:env.views.length,nominalActorRootSamples:env.path.samples,actualSourceCurveSamples:121,actualPriorActorRigReceipt:true,combinedSkinCollisionVerified:false,farLimit,worldFarRequested:world.distance_m,rejected,elapsedMs:performance.now()-begin,geometryPass,reasons},renderAuthorized:false,productionEligible:false,qualityHold:true,dispose(){for(const m of group.children)m.dispose?.();group.clear();[...fullModels,...mid].forEach(x=>x.dispose());}};
}
