/** Geometry-only scenic framing preflight for a fully evaluated Three scene.
 * Unlike a camera collision test, this checks a grid of actual camera rays:
 * near foreground coverage AND unobstructed distant target coverage.
 * Alpha-card foliage is conservatively treated as solid ray geometry;
 * this can HOLD a valid composition, but cannot prove image/lighting quality.
 * No automatic camera adjustment, route activation, raster or rendered frame.
 */
const finite = Number.isFinite;
function require(ok,msg){if(!ok)throw new Error(msg)}
function isDescendant(node,ancestor){for(let p=node;p;p=p.parent)if(p===ancestor)return true;return false}
function visible(node){for(let p=node;p;p=p.parent)if(p.visible===false)return false;return true}
function visibleMaterials(m){return (Array.isArray(m)?m:[m]).some(x=>x&&x.visible!==false)}
const DEFAULT=Object.freeze({grid:7,nearMeters:5,farMeters:35,maxNearFraction:.25,maxCentralNearFraction:.20,minFarFraction:.22,minCentralFarFraction:.20});
function policy(input={}){
 const p={...DEFAULT,...input};
 require(Object.keys(input).every(k=>Object.hasOwn(DEFAULT,k)),"Unknown scenic camera policy");
 require(Number.isInteger(p.grid)&&p.grid>=5&&p.grid<=15&&p.grid%2===1,"Require odd 5–15 ray grid");
 require(finite(p.nearMeters)&&finite(p.farMeters)&&p.nearMeters>=.5&&p.farMeters>p.nearMeters,"Invalid physical distance thresholds");
 for(const k of ["maxNearFraction","maxCentralNearFraction","minFarFraction","minCentralFarFraction"])require(finite(p[k])&&p[k]>=0&&p[k]<=1,"Invalid fraction: "+k);
 return p;
}
export function measureScenicFraming(T,{scene,camera,physicalRoots,distantTargets,thresholds={}}){
 require(scene?.isScene&&camera?.isPerspectiveCamera,"Expected actual scene and perspective camera");
 require(Array.isArray(physicalRoots)&&physicalRoots.length>0&&new Set(physicalRoots).size===physicalRoots.length,"Explicit distinct physical roots required");
 require(Array.isArray(distantTargets)&&distantTargets.length>0&&new Set(distantTargets).size===distantTargets.length,"Explicit distant terrain/landmark targets required");
 require(physicalRoots.every(o=>o?.isObject3D&&isDescendant(o,scene)),"Physical root not in evaluated scene");
 require(distantTargets.every(o=>o?.isObject3D&&isDescendant(o,scene)&&physicalRoots.some(r=>isDescendant(o,r))),"Distant target must belong to physical roots");
 const p=policy(thresholds);
 require(camera.near>0&&camera.far>=p.farMeters&&finite(camera.far),"Camera depth does not cover distant threshold");
 scene.updateMatrixWorld(true);camera.updateProjectionMatrix();camera.updateMatrixWorld(true);
 const meshes=new Set();
 for(const root of physicalRoots)root.traverse(o=>{if(o.isMesh&&o.geometry?.attributes?.position&&visible(o)&&visibleMaterials(o.material)&&camera.layers.test(o.layers))meshes.add(o)});
 require(meshes.size>0&&meshes.size<=100000,"Invalid physical mesh universe");
 const all=[...meshes],farMeshes=new Set(all.filter(o=>distantTargets.some(t=>isDescendant(o,t))));
 require(farMeshes.size>0,"No visible actual distant-target meshes");
 const ray=new T.Raycaster();ray.near=camera.near;ray.far=camera.far;ray.layers.mask=camera.layers.mask;
 const rows=[];let near=0,far=0,centerNear=0,centerFar=0,centerCount=0,none=0;
 for(let j=0;j<p.grid;j++)for(let i=0;i<p.grid;i++){
  const x=-.84+1.68*i/(p.grid-1),y=-.84+1.68*j/(p.grid-1);
  const center=Math.abs(x)<=.36&&Math.abs(y)<=.36;
  ray.setFromCamera(new T.Vector2(x,y),camera);
  const hits=ray.intersectObjects(all,false);
  const hit=hits.find(h=>finite(h.distance)&&h.distance>=ray.near);
  let kind="none";
  if(hit){
   if(hit.distance<p.nearMeters){kind="near";near++;if(center)centerNear++;}
   else if(hit.distance>=p.farMeters&&farMeshes.has(hit.object)){kind="distant-target";far++;if(center)centerFar++;}
   else kind="mid-or-other";
  }else none++;
  if(center)centerCount++;
  rows.push({ndc:[x,y],center,kind,distanceM:hit?hit.distance:null});
 }
 const count=rows.length, metrics={samples:count,centralSamples:centerCount,physicalMeshes:all.length,distantMeshes:farMeshes.size,nearHits:near,distantTargetHits:far,unhit: none,nearFraction:near/count,farFraction:far/count,centralNearFraction:centerNear/centerCount,centralFarFraction:centerFar/centerCount};
 let reasons=[];
 if(metrics.nearFraction>p.maxNearFraction)reasons.push("foreground_coverage_excess");
 if(metrics.centralNearFraction>p.maxCentralNearFraction)reasons.push("center_foreground_occluded");
 if(metrics.farFraction<p.minFarFraction)reasons.push("distant_scenic_target_not_visible");
 if(metrics.centralFarFraction<p.minCentralFarFraction)reasons.push("center_distant_target_not_visible");
 return {status:reasons.length?"hold":"geometry_preflight_pass",reasons,metrics,thresholds:p,rays:rows,alphaCardsConservative:true,renderAuthorized:false};
}
export function requireScenicSequence(T,frames){
 require(Array.isArray(frames)&&frames.length>0&&frames.length<=15,"Require 1–15 representative evaluated camera frames");
 const results=frames.map((f,i)=>({index:i,...measureScenicFraming(T,f)}));
 return {status:results.every(x=>x.status==="geometry_preflight_pass")?"geometry_preflight_pass":"hold",results,renderAuthorized:false};
}
