/** Reusable adapter for the pinned MIT curved-blade shader. The existing
 * NEXUS terrain and exclusions remain authoritative, including exact
 * visible triangles rather than an approximate independent height field. */
import * as T from 'three';
import {createCurlGrass} from './curl_grass.mjs';
import {makeTerrainGridSampler} from './terrain_grid.mjs';
import {random} from './landscape.mjs';
export function createCurledGroundCover({scene,tiles,field,walkMeshes,trailHalfWidth,seed,sunLight,stationaryBackdrop=false,bladesPerCluster=8}){
 if(!Number.isInteger(bladesPerCluster)||bladesPerCluster<3||bladesPerCluster>9||!Number.isInteger(seed))throw Error('Unsupported grass density');
 const sample=makeTerrainGridSampler(walkMeshes),ray=new T.Raycaster(new T.Vector3(),new T.Vector3(0,-1,0));
 const r=random(seed^0x789ac),clock={uTime:{value:0}},wind={uWindDir:{value:new T.Vector2(.9,.435).normalize()},uWindStrength:{value:.10},uWindSpeed:{value:2.4},uWindScale:{value:.35},uGust:{value:.65}};
 const groups=[];let count=0,samples=0,maxDelta=0,rejected=0,minClearance=Infinity,backdropBlades=0;
 scene.updateMatrixWorld(true);
 for(const [key,entries] of tiles){
  const points=[];
  for(const [matrix] of entries){
   const e=matrix.elements,x0=e[12],z0=e[14],scale=Math.hypot(e[0],e[1],e[2]);
   for(let k=0;k<bladesPerCluster;k++){
    const a=r()*Math.PI*2,rad=Math.sqrt(r())*.105*scale,x=Math.fround(x0+Math.cos(a)*rad),z=Math.fround(z0+Math.sin(a)*rad);
    const clearance=Math.abs(x-field.trail(z))-trailHalfWidth;
    const behind=stationaryBackdrop&&z>=19;
    if(field.excluded(x,z)||field.isSpur(x,z)||(!behind&&clearance<.18)){rejected++;continue;}
    const y=sample(x,z);if(y===null)throw Error('Point outside visible fine terrain');
    if(count%2000===0){
     ray.ray.origin.set(x,y+3,z);const hit=ray.intersectObjects(walkMeshes,false)[0];if(!hit)throw Error('Missing independent grass root contact');
     maxDelta=Math.max(maxDelta,Math.abs(hit.point.y-y));samples++;
    }
    if(behind)backdropBlades++;else minClearance=Math.min(minClearance,clearance);points.push(x,y-.005,z,scale);count++;
   }
  }
  if(!points.length)continue;
  const patch=createCurlGrass({points:Float32Array.from(points),seed:(seed^Math.imul(groups.length+1,0x9e3779b1))>>>0,sharedUniforms:clock,windUniforms:wind,sunLight,segments:3});
  // Shader places grass in world space; set correct tile bounds rather than
  // drawing every off-camera blade in every shot.
  const min=new T.Vector3(Infinity,Infinity,Infinity),max=new T.Vector3(-Infinity,-Infinity,-Infinity);
  for(let i=0;i<points.length;i+=4){const v=new T.Vector3(points[i],points[i+1],points[i+2]);min.min(v);max.max(v);}
  const sphere=new T.Box3(min,max).getBoundingSphere(new T.Sphere());sphere.radius+=.8;patch.mesh.geometry.boundingSphere=sphere;patch.mesh.frustumCulled=true;patch.mesh.name='nexus-curled-grass-'+key;scene.add(patch.mesh);groups.push(patch);
 }
 if(count<10000||samples<5||maxDelta>.00002||minClearance<.1799)throw Error('Curled ground cover placement failed '+JSON.stringify({count,samples,maxDelta,minClearance}));
 return {groups,counts:{curlGrassBlades:count,curlGrassTiles:groups.length,curlGrassGroundSamples:samples,curlGrassGroundError:maxDelta,curlGrassMinClearance:minClearance,curlGrassRejected:rejected,curlGrassBackdropBlades:backdropBlades},update(camera,t){clock.uTime.value=t;for(const patch of groups)patch.update(camera.position)}};
}
