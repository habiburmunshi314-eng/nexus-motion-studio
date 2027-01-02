/** Dormant exact-source mountain establishing→tracking proposal.
 * Camera only; actual adapted terrain and measured source-skinned bounds.
 * Candidate search is constrained; no renderer or arbitrary script claim. */
const req=(ok,m)=>{if(!ok)throw Error(m)};
const norm=a=>Math.hypot(...a),sig=v=>JSON.stringify(v);
const hash=async s=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',new TextEncoder().encode(s))),x=>x.toString(16).padStart(2,'0')).join('');
export async function proposeMountainSceneCamera({T,p,curve,boxes,terrain,ground,rawReceipts,optIn=false}){
 req(optIn&&T.REVISION==='187'&&p.render_authorized===false&&curve.renderAuthorized===false,'Dormant exact mountain camera opt-in');
 const pins={proposal:'98fbd4399411a3029cc729d35ceb9cca0b3b37508b9046224da935927065990d',pose:'eec1aa34d121b51db25453baebfddc4faa9d18d940dd851a89aa560ff0c2b2b7',boxes:'07cb37b5ad88b5ae9abe6ea8223d35852933b0c37aae259424cfd63b73446da8'};
 for(const [k,h]of Object.entries(pins))req(typeof rawReceipts?.[k]==='string'&&await hash(rawReceipts[k])===h,'Changed actual source/camera receipt '+k);
 req(p.source_binding.source_identity.source_asset==='Male_Adult_12'&&curve.curveSha256==='bb9a994ca3c531749d71a6c4ce0a4e34cace95501dcde6735b1ec73295d2c77e'&&boxes.length===121&&curve.samples.length===121&&terrain.binding.worldId==='alpine'&&terrain.binding.seed===1001454887&&terrain.meshes.length===9&&typeof ground==='function','Exact alpine actor/terrain/clock mismatch');
 const shots=p.original_compiled.shots;
 req(shots.length===2&&shots[0].start_tick===0&&shots[0].end_tick===60&&shots[1].start_tick===60&&shots[1].end_tick===120&&sig(boxes)===sig(JSON.parse(rawReceipts.boxes)),'Exact shot boundaries/skin bounds modified');
 const old=JSON.parse(rawReceipts.pose);
 req(old.status==='actual_walk_pose_geometry_pass_native_render_hold'&&old.failures.length===0&&old.rows.every((r,i)=>r.tick===i&&Math.abs(ground(r.expectedRoot[0],r.expectedRoot[2])-r.expectedRoot[1])<=1e-7),'Adapted terrain changed exact actor-path ground');
 const camera=new T.PerspectiveCamera(50,1080/1920,.05,6500),v=new T.Vector3(),ray=new T.Raycaster();
 const limits={minMargin:.10,estCoverage:[.12,.28],trackCoverage:[.38,.68],maxCameraSpeed:1.5,maxAcceleration:1.8,maxAngularSpeed:.55,minEyeClear:1.35,minTerrainSightline:.1,estFar100Ratio:.15,estFar300Ratio:.05,trackFar100Ratio:.05,estActorCenterMaxX:.30,estActorCenterMaxY:.48,trackActorCenterMaxX:.22,trackActorCenterMaxY:.22};
 const results=[],shotRows=[{name:'establish',start:0,end:59},{name:'track',start:60,end:120}];
 function rayMetrics(q,dense=false){
  camera.position.set(...q.eye);camera.quaternion.set(...q.quat);camera.setFocalLength(q.focalMm);camera.updateMatrixWorld(true);camera.updateProjectionMatrix();
  const xs=dense?[-.9,-.6,-.3,0,.3,.6,.9]:[-.8,-.4,0,.4,.8],ys=dense?[-.3,-.1,.1,.3,.5,.7,.9]:[-.15,.05,.25,.45,.65,.85];
  let count=0,h100=0,h300=0,h1000=0,sky=0,depth=[],heights=[];
  for(const y of ys)for(const x of xs){ray.setFromCamera(new T.Vector2(x,y),camera);ray.near=.05;ray.far=6500;const hit=ray.intersectObjects(terrain.meshes,false)[0];count++;if(!hit){sky++;continue;}depth.push(hit.distance);if(hit.distance>=100){h100++;heights.push(hit.point.y);}if(hit.distance>=300)h300++;if(hit.distance>=1000)h1000++;}
  return {count,far100Ratio:h100/count,far300Ratio:h300/count,far1000Ratio:h1000/count,skyRatio:sky/count,maxDepth:Math.max(0,...depth),farHeightRange:heights.length?[Math.min(...heights),Math.max(...heights)]:null};
 }
 function audit(config,range){
  const out=[],metrics={minMargin:Infinity,minCoverage:Infinity,maxCoverage:0,maxCenterX:0,maxCenterY:0,minEyeClear:Infinity,minTerrainSightline:Infinity,maxSpeed:0,maxAcceleration:0,maxAngularSpeed:0,sumCoverage:0};
  let prev=null,velocityPrev=null;const fail=[];
  const a=curve.samples[range.start].xz,b=curve.samples[Math.min(range.end+1,120)].xz,dt=Math.min(range.end+1,120)-range.start;
  for(let tick=range.start;tick<=range.end;tick++){
   const t=(tick-range.start)/dt,x=a[0]+(b[0]-a[0])*t,z=a[1]+(b[1]-a[1])*t,box=boxes[tick],root=curve.samples[tick].xz,az=config.angle*Math.PI/180;
   const ex=x+config.side*Math.sin(az)*config.distance,ez=z+Math.cos(az)*config.distance,groundEye=ground(ex,ez),ey=groundEye+config.height,tx=x,tz=z+config.lead,ty=ground(tx,tz)+config.targetH;
   const eye=[ex,ey,ez],target=[tx,ty,tz];camera.position.set(...eye);camera.setFocalLength(config.lens);camera.lookAt(...target);camera.updateMatrixWorld(true);camera.updateProjectionMatrix();const quat=camera.quaternion.toArray();
   let loX=Infinity,hiX=-Infinity,loY=Infinity,hiY=-Infinity,behind=false;for(const px of [box.min[0],box.max[0]])for(const py of [box.min[1],box.max[1]])for(const pz of [box.min[2],box.max[2]]){v.set(px,py,pz).project(camera);loX=Math.min(loX,v.x);hiX=Math.max(hiX,v.x);loY=Math.min(loY,v.y);hiY=Math.max(hiY,v.y);behind||=v.z< -1||v.z>1;}
   const margin=Math.min(1+loX,1-hiX,1+loY,1-hiY),coverage=(hiY-loY)/2,cx=(loX+hiX)/2,cy=(loY+hiY)/2,eyeClear=ey-groundEye,center=box.min.map((n,j)=>(n+box.max[j])/2);
   let sight=Infinity;for(const h of [center[1],box.min[1]+.72*(box.max[1]-box.min[1]),box.min[1]+.92*(box.max[1]-box.min[1])])for(let k=1;k<16;k++){const f=k/16,xx=ex+(center[0]-ex)*f,yy=ey+(h-ey)*f,zz=ez+(center[2]-ez)*f;sight=Math.min(sight,yy-ground(xx,zz));}
   const velocity=prev?eye.map((n,j)=>(n-prev.eye[j])*30):[0,0,0],speed=prev?norm(velocity):0,acc=velocityPrev?norm(velocity.map((n,j)=>(n-velocityPrev[j])*30)):0,ang=prev?camera.quaternion.angleTo(new T.Quaternion(...prev.quat))*30:0;
   const isEst=range.name==='establish',cover=isEst?limits.estCoverage:limits.trackCoverage;
   if(behind||margin<limits.minMargin||coverage<cover[0]||coverage>cover[1]||Math.abs(cx)>(isEst?limits.estActorCenterMaxX:limits.trackActorCenterMaxX)||Math.abs(cy)>(isEst?limits.estActorCenterMaxY:limits.trackActorCenterMaxY)||eyeClear<limits.minEyeClear||sight<limits.minTerrainSightline||speed>limits.maxCameraSpeed||acc>limits.maxAcceleration||ang>limits.maxAngularSpeed)fail.push(tick);
   metrics.minMargin=Math.min(metrics.minMargin,margin);metrics.minCoverage=Math.min(metrics.minCoverage,coverage);metrics.maxCoverage=Math.max(metrics.maxCoverage,coverage);metrics.maxCenterX=Math.max(metrics.maxCenterX,Math.abs(cx));metrics.maxCenterY=Math.max(metrics.maxCenterY,Math.abs(cy));metrics.minEyeClear=Math.min(metrics.minEyeClear,eyeClear);metrics.minTerrainSightline=Math.min(metrics.minTerrainSightline,sight);metrics.maxSpeed=Math.max(metrics.maxSpeed,speed);metrics.maxAcceleration=Math.max(metrics.maxAcceleration,acc);metrics.maxAngularSpeed=Math.max(metrics.maxAngularSpeed,ang);metrics.sumCoverage+=coverage;
   out.push({tick,eye,target,quat,focalMm:config.lens,ndc:[loX,hiX,loY,hiY],margin,coverage,center:[cx,cy],eyeClear,sightlineClearance:sight,speed,acceleration:acc,angularRadPerSec:ang});if(prev)velocityPrev=velocity;prev=out.at(-1);
  }
  const mid=out[Math.floor(out.length/2)],scenic=rayMetrics(mid);
  const desired=range.name==='establish'?.19:.50,mean=metrics.sumCoverage/out.length,scenicPass=range.name==='establish'?(scenic.far100Ratio>=limits.estFar100Ratio&&scenic.far300Ratio>=limits.estFar300Ratio):scenic.far100Ratio>=limits.trackFar100Ratio;
  return {config,range,metrics:{...metrics,meanCoverage:mean},samples:out,failedTicks:fail,scenicMid:scenic,scenicPass,score:Math.abs(mean-desired)+.1*Math.max(metrics.maxCenterX,metrics.maxCenterY)-.4*scenic.far100Ratio-.2*scenic.far300Ratio};
 }
 for(const side of [-1,1])for(const distance of [10,12])for(const height of [4,6])for(const lens of [36,42])for(const lead of [.75,1.25])results.push(audit({side,distance,height,lens,angle:145,lead,targetH:2.3},shotRows[0]));
 for(const side of [-1,1])for(const distance of [3.6,4.0])for(const angle of [40,55,70])for(const lens of [32,36,40])results.push(audit({side,distance,height:1.8,lens,angle,lead:.12,targetH:.9},shotRows[1]));
 const es=results.filter(r=>r.range.name==='establish'&&!r.failedTicks.length&&r.scenicPass),ts=results.filter(r=>r.range.name==='track'&&!r.failedTicks.length&&r.scenicPass),pairs=[];
 for(const a of es)for(const b of ts)if(a.config.side===b.config.side)pairs.push({a,b,score:a.score+b.score});
 pairs.sort((x,y)=>x.score-y.score);const best=pairs[0];
 if(!best)return {status:'HOLD_scenic_camera_no_valid_pair',renderAuthorized:false,rasterCount:0,tested:results.length,estPass:es.length,trackPass:ts.length,limits,candidates:results.map(({samples,...r})=>r),sourceCurveSha256:curve.curveSha256};
 const selectedSamples=[...best.a.samples,...best.b.samples],denseRays=[];
 for(const q of selectedSamples.filter(r=>[0,15,30,45,59,60,75,90,105,120].includes(r.tick))){denseRays.push({tick:q.tick,...rayMetrics(q,true)});}
 const densePass=denseRays.every(q=>q.tick<60?q.far100Ratio>=limits.estFar100Ratio&&q.far300Ratio>=limits.estFar300Ratio:q.far100Ratio>=limits.trackFar100Ratio);
 const payload={version:'dormant-mountain-establish-tracking-v1',status:densePass?'actual_scenic_camera_geometry_pass':'HOLD_scenic_dense_ray_review',renderAuthorized:false,rasterCount:0,actorId:p.source_binding.actor_id,worldId:'alpine',sourceCurveSha256:curve.curveSha256,sourceReceiptHashes:pins,originalCaptionClock:curve.originalCaptionClock,limits,candidateCount:results.length,estPass:es.length,trackPass:ts.length,pairCount:pairs.length,selected:{establish:best.a.config,tracking:best.b.config},establishMetrics:best.a.metrics,trackingMetrics:best.b.metrics,actualTerrainRays:denseRays,actualBoxes:boxes,samples:selectedSamples,cutTick:60,cutSidePreserved:true,scope:'actual static terrain ray depth + actual source-skinned bounds; no vegetation occlusion or visual grade'};
 return {...payload,proposalSha256:await hash(sig(payload))};
}
