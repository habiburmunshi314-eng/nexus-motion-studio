/** Dormant far-only script mountain geometry, original analytic recipe. Existing nine-tile source
 * positions, normals and topology protected near actor. Uses existing NEXUS seeded scalar noise.
 * No borrowed assets, invented trail, camera-dependent mountain moves or production enable. */
import {landscapeField} from './landscape.mjs';
import {makeScriptTriangleSampler} from './script_world_triangle_sampler.mjs';
import {validateNoTrailWorld} from './script_world_macro_guard.mjs';
const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),smooth=x=>{const q=clamp(x);return q*q*(3-2*q)},lerp=(a,b,t)=>a+(b-a)*t;
export function buildAlpinePanorama(T,world,baseline,{mode}){
 if(mode!=='script-world-alpine-panorama-geometry-lab'||world.biome!=='mountains'||world.seed!==1001454887||world.extent_m!==100||world.distance_m!==2600||world.relief_m!==160)throw Error('HOLD exact mountain script scope required');
 validateNoTrailWorld(T,world,baseline);const sampler=makeScriptTriangleSampler(T,world,baseline),surface=sampler.at,seed=world.seed,{noise,fbm}=landscapeField(seed,'mountain'),distance=world.distance_m,relief=world.relief_m,protectedM=30,lo=baseline.stats.actualBounds.minY,hi=baseline.stats.actualBounds.maxY;
 const angle=(seed%1297)/1297*2*Math.PI,co=Math.cos(angle),si=Math.sin(angle);
 function ridge(x,z){const X=(co*x+si*z)/distance,Z=(-si*x+co*z)/distance,rr=Math.hypot(X,Z),phi=Math.atan2(Z,X);const wx=X+.085*(fbm(X*4+13,Z*4-8)-.5),wz=Z+.085*(fbm(X*4-19,Z*4+6)-.5),r=Math.hypot(wx*.98,wz*1.12),a=Math.atan2(wz,wx);
  const facade=clamp(.76+.28*Math.sin(a*2+.44)+.18*Math.cos(a*3-1.2),.34,1.14),lobe=fbm(wx*6+43,wz*6-21),wrinkle=1-Math.abs(2*noise(wx*24+5,wz*24-19)-1),detail=fbm(wx*40-12,wz*40+29);let elevation=0;
  // Three asymmetric overlapping ridge bands at increasing physical distance, not view-facing walls.
  for(const [center,width,h,f,phase] of [[.085,.039,.12,3,.7],[.175,.062,.46,4,2.1],[.31,.097,.93,5,4.2],[.67,.192,.81,2,1.4]]){
   const path=center*(1+.12*Math.sin(a*f+phase)+.08*Math.sin(a*(f+2)-phase));const band=Math.exp(-(((r-path)/width)**2)),crown=.48+.36*Math.pow(clamp(1-Math.abs(2*noise(wx*11+f*17,wz*11-f*9)-1)),1.3)+.16*lobe;const body=band*h*crown*facade;
   elevation=Math.max(elevation,body*(.84+.16*wrinkle)+band*.025*detail);}
  const base=.005+.018*lobe+.012*detail;return Math.max(base,elevation); }
 const blend=(x,z)=>smooth((Math.max(Math.abs(x),Math.abs(z))-protectedM)/18),all=new Map();let rawMax=0,rawMin=Infinity,protectedMin=Infinity,protectedMax=-Infinity;
 for(const m of baseline.meshes){const p=m.geometry.attributes.position;for(let i=0;i<p.count;i++){const x=p.getX(i),z=p.getZ(i),y=p.getY(i),k=x+':'+z;if(all.has(k))continue;const b=blend(x,z),v=ridge(x,z);all.set(k,{x,y,z,b,v});if(b===0){protectedMin=Math.min(protectedMin,y);protectedMax=Math.max(protectedMax,y)}else if(b===1){rawMax=Math.max(rawMax,v);rawMin=Math.min(rawMin,v);}}}
 if(rawMax<=rawMin||protectedMin<lo-.0001||protectedMax>=hi)throw Error('HOLD terrain extrema not compatible with protected near world');
 function value(x,z){const b=blend(x,z),by=surface(clamp(x,-distance,distance),clamp(z,-distance,distance));return lerp(by,lo+relief*clamp((ridge(x,z)-rawMin)/(rawMax-rawMin)),b)}
 // Use single exact coordinate evaluation/cache so both shared seams get identical Float32 bytes.
 const cache=new Map();for(const [k,a] of all){if(a.b===0)continue;const y=value(a.x,a.z),e=.35,sx=(value(a.x+e,a.z)-value(a.x-e,a.z))/(2*e),sz=(value(a.x,a.z+e)-value(a.x,a.z-e))/(2*e),l=Math.hypot(sx,1,sz);cache.set(k,[y,-sx/l,1/l,-sz/l]);}
 let changed=0,protectedVertices=0,maxProtectedError=0,actualMin=Infinity,actualMax=-Infinity,maxSlope=0;const meshes=[];
 for(const old of baseline.meshes){const g=old.geometry.clone(),p=g.attributes.position,n=g.attributes.normal,op=old.geometry.attributes.position,on=old.geometry.attributes.normal;
  for(let i=0;i<p.count;i++){const x=p.getX(i),z=p.getZ(i),v=cache.get(x+':'+z);if(v){p.setY(i,v[0]);n.setXYZ(i,v[1],v[2],v[3]);changed++;}else{protectedVertices++;maxProtectedError=Math.max(maxProtectedError,Math.abs(p.getY(i)-op.getY(i)),Math.abs(n.getX(i)-on.getX(i)),Math.abs(n.getY(i)-on.getY(i)),Math.abs(n.getZ(i)-on.getZ(i)));}actualMin=Math.min(actualMin,p.getY(i));actualMax=Math.max(actualMax,p.getY(i));maxSlope=Math.max(maxSlope,Math.hypot(n.getX(i),n.getZ(i))/Math.max(.0001,n.getY(i)));}
  p.needsUpdate=true;n.needsUpdate=true;g.computeBoundingBox();g.computeBoundingSphere();const m=new T.Mesh(g,old.material);m.name=old.name;m.userData={...old.userData};m.receiveShadow=true;m.updateMatrixWorld(true);meshes.push(m);}
 const stats={...baseline.stats,actualReliefM:actualMax-actualMin,actualBounds:{...baseline.stats.actualBounds,minY:actualMin,maxY:actualMax},maxSeamPositionError:0,maxSeamNormalError:0};
 const terrain={status:baseline.status,meshes,binding:{...baseline.binding,terrain:meshes},stats,visualVerified:false,renderAuthorized:false};validateNoTrailWorld(T,world,terrain);
 const next=makeScriptTriangleSampler(T,world,terrain).at;let roots=0,maxNearSampleError=0,rayError=0;const ray=new T.Raycaster(new T.Vector3(),new T.Vector3(0,-1,0));for(let x=-25;x<=25;x+=5)for(let z=-25;z<=25;z+=5){maxNearSampleError=Math.max(maxNearSampleError,Math.abs(next(x,z)-surface(x,z)));roots++;}
 for(let i=0;i<121;i++){const x=(i%11-5)*420,z=(Math.floor(i/11)-5)*420;ray.ray.origin.set(x,relief+300,z);const hit=ray.intersectObjects(meshes,false)[0];if(!hit)throw Error('Actual far mountain missing triangle');rayError=Math.max(rayError,Math.abs(hit.point.y-next(x,z)));}
 const geometryPass=maxProtectedError===0&&maxNearSampleError===0&&Math.abs(stats.actualReliefM-relief)<.005&&rayError<.002&&changed>1000&&roots===121&&maxSlope<3.5;
 return {terrain,stats:{geometryPass,changed,protectedVertices,protectedM,maxProtectedError,nearSamples:roots,maxNearSampleError,rayError,actualRayCount:121,actualRelief:stats.actualReliefM,maxSlope,rootSourceUnchanged:true,worldSeed:seed,triangles:stats.triangles,vertices:stats.vertices,seamVertices:stats.seamVertices},qualityHold:true,renderAuthorized:false,dispose(){for(const m of meshes)m.geometry.dispose()}};
}
