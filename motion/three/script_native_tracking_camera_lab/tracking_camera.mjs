/** Dormant automatically authored tracking camera proposal for a strict
 * walk-only straight source curve. No rendering or creative approval.
 * Ground sampler must evaluate the actual bound mesh, not a guessed plane. */
const req=(ok,m)=>{if(!ok)throw Error(m)};
const sig=v=>JSON.stringify(v);
const digest=async b=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),x=>x.toString(16).padStart(2,'0')).join('');
const quant=v=>Math.round(v*1e9)/1e9;
const norm=a=>Math.hypot(...a);
const limits={minMargin:.10,minVerticalCoverage:.38,maxVerticalCoverage:.68,maxCenterX:.22,maxCenterY:.22,minCameraGround:1.35,maxSpeed:1.5,maxAcceleration:1.8,maxAngularSpeedRad:.35,maxTerrainOcclusionClearance:.1,maxDistanceFromRoot:5.0,minDistanceFromRoot:2.8,maxTrackOffsetError:.10};
export async function proposeTrackingCamera(T,p,curve,boxes,ground,priorBytes,{optIn=false}={}){
 req(optIn===true&&p.render_authorized===false&&curve.renderAuthorized===false&&T.REVISION==='187','Dormant tracking proposal only');
 req(typeof ground==='function'&&curve.samples.length===121&&boxes.length===curve.samples.length&&curve.sourceAsset==='Male_Adult_01'&&curve.sourceAnimationSha256==='a561be52345e83d78f624c2ddc633feffb0c569a84cb0c4675c9666564dca887','Unsupported exact source/geometry');
 const priorHash=await digest(priorBytes);req(priorHash==='3615fda3cbdc44c8d7d35c0e6db3da65fa034bfa589446330ea4f8bd41517944','Refined fixed camera receipt changed');
 const prior=JSON.parse(new TextDecoder().decode(priorBytes)),shots=p.original_compiled.shots;
 req(prior.status==='actual_refined_camera_pass'&&prior.proposal.sourceCurveSha256===curve.curveSha256&&prior.proposal.nominalProposalSha256===p.proposal_sha256&&shots.every(s=>s.cast.length===1&&s.cast[0].actions.every(a=>a.kind==='walk')),'Original approved diagnostic scope changed');
 req(sig(prior.proposal.originalCaptionClock)===sig(curve.originalCaptionClock)&&prior.rows.length===boxes.length,'Original caption and curve binding changed');
 const valid3=a=>Array.isArray(a)&&a.length===3&&a.every(Number.isFinite);
 req(boxes.every((b,i)=>b.tick===i&&valid3(b.min)&&valid3(b.max)&&b.max.every((v,j)=>v>b.min[j]))&&curve.samples.every((r,i)=>r.tick===i&&r.yaw===0&&r.xz.length===2&&r.xz.every(Number.isFinite)),'Invalid actual bones/curve frame data');
 const first=curve.samples[0],last=curve.samples.at(-1),delta=last.xz.map((x,i)=>x-first.xz[i]),dist=norm(delta),duration=last.tick/30;
 req(dist>2&&dist<8&&duration>=2&&duration<=6&&Math.abs(delta[0])<1e-6&&delta[1]>0,'Straight forward source route required');
 const direction=delta.map(v=>v/dist),right=[direction[1],-direction[0]],base=curve.samples.map((r,i)=>first.xz.map((x,k)=>x+delta[k]*i/last.tick));
 const maxOffset=Math.max(...base.map((q,i)=>norm(q.map((v,k)=>v-curve.samples[i].xz[k]))));
 req(maxOffset<=limits.maxTrackOffsetError,'Authored curve too far from stable path tracking');
 const aabb=boxes.map(b=>({...b,center:b.min.map((x,i)=>(x+b.max[i])/2)}));
 // Measure actual ground-relative center height, not a fixed character size.
 const centerHeights=aabb.map((b,i)=>b.center[1]-ground(...curve.samples[i].xz)).sort((a,b)=>a-b),centerHeight=centerHeights[Math.floor(centerHeights.length/2)];
 req(centerHeight>.7&&centerHeight<1.2,'Unexpected measured adult target height');
 const camera=new T.PerspectiveCamera(50,1080/1920,.05,6500),v=new T.Vector3(),results=[];
 // Bounded camera grid: side/front oblique position, fixed lens and height.
 // Same tracking transform for entire continuous walk group; avoids cut jumps.
 function audit(config){
   const samples=[];let previous=null,prevVelocity=null;const m={minMargin:Infinity,minCoverage:Infinity,maxCoverage:0,maxCenterX:0,maxCenterY:0,minGround:Infinity,maxSpeed:0,maxAcceleration:0,maxAngularSpeed:0,minSightlineClearance:Infinity,minDistanceFromRoot:Infinity,maxDistanceFromRoot:0,maxCoverageJump:0,coverageSum:0};let failed=[];
   for(let i=0;i<base.length;i++){const [x,z]=base[i],r=curve.samples[i],b=aabb[i],angle=config.azimuthDeg*Math.PI/180,offset=[right[0]*Math.sin(angle)*config.distance+direction[0]*Math.cos(angle)*config.distance,right[1]*Math.sin(angle)*config.distance+direction[1]*Math.cos(angle)*config.distance];
      const ex=x+offset[0],ez=z+offset[1],ey=ground(ex,ez)+config.height,tx=x+direction[0]*.12,tz=z+direction[1]*.12,ty=ground(tx,tz)+centerHeight;
      const eye=[ex,ey,ez],target=[tx,ty,tz];camera.position.set(...eye);camera.setFocalLength(config.focalMm);camera.lookAt(...target);camera.updateMatrixWorld(true);camera.updateProjectionMatrix();
      let loX=Infinity,hiX=-Infinity,loY=Infinity,hiY=-Infinity,behind=false;
      for(const px of [b.min[0],b.max[0]])for(const py of [b.min[1],b.max[1]])for(const pz of [b.min[2],b.max[2]]){v.set(px,py,pz).project(camera);loX=Math.min(loX,v.x);hiX=Math.max(hiX,v.x);loY=Math.min(loY,v.y);hiY=Math.max(hiY,v.y);behind ||=v.z< -1||v.z>1;}
      const margin=Math.min(1+loX,1-hiX,1+loY,1-hiY),coverage=(hiY-loY)/2,cx=(loX+hiX)/2,cy=(loY+hiY)/2;
      const clearance=ey-ground(ex,ez),distance=norm([ex-r.xz[0],ez-r.xz[1]]);
      // Terrain-only occlusion probe: center, upper torso and head lines.
      let sight=Infinity;for(const h of [b.center[1],b.min[1]+.72*(b.max[1]-b.min[1]),b.min[1]+.92*(b.max[1]-b.min[1])])for(let k=1;k<16;k++){const f=k/16,qx=ex+(b.center[0]-ex)*f,qy=ey+(h-ey)*f,qz=ez+(b.center[2]-ez)*f;sight=Math.min(sight,qy-ground(qx,qz));}
      const quat=camera.quaternion.toArray(),velocity=previous?eye.map((v,k)=>(v-previous.eye[k])*30):[0,0,0],speed=previous?norm(velocity):0,accel=prevVelocity?norm(velocity.map((v,k)=>(v-prevVelocity[k])*30)):0,angular=previous?camera.quaternion.angleTo(new T.Quaternion(...previous.quat))*30:0;
      m.minMargin=Math.min(m.minMargin,margin);m.minCoverage=Math.min(m.minCoverage,coverage);m.maxCoverage=Math.max(m.maxCoverage,coverage);m.maxCenterX=Math.max(m.maxCenterX,Math.abs(cx));m.maxCenterY=Math.max(m.maxCenterY,Math.abs(cy));m.minGround=Math.min(m.minGround,clearance);m.maxSpeed=Math.max(m.maxSpeed,speed);m.maxAcceleration=Math.max(m.maxAcceleration,accel);m.maxAngularSpeed=Math.max(m.maxAngularSpeed,angular);m.minSightlineClearance=Math.min(m.minSightlineClearance,sight);m.minDistanceFromRoot=Math.min(m.minDistanceFromRoot,distance);m.maxDistanceFromRoot=Math.max(m.maxDistanceFromRoot,distance);m.maxCoverageJump=Math.max(m.maxCoverageJump,previous?Math.abs(coverage-previous.coverage):0);m.coverageSum+=coverage;
      if(behind||margin<limits.minMargin||coverage<limits.minVerticalCoverage||coverage>limits.maxVerticalCoverage||Math.abs(cx)>limits.maxCenterX||Math.abs(cy)>limits.maxCenterY||clearance<limits.minCameraGround||speed>limits.maxSpeed||accel>limits.maxAcceleration||angular>limits.maxAngularSpeedRad||sight<limits.maxTerrainOcclusionClearance||distance<limits.minDistanceFromRoot||distance>limits.maxDistanceFromRoot)failed.push(i);
      const sample={tick:i,eye,target,quat,focalMm:config.focalMm,ndc:[loX,hiX,loY,hiY],margin,coverage,center:[cx,cy],clearance,sightlineClearance:sight,distance,speed,acceleration:accel,angularRadPerSec:angular};samples.push(sample);if(previous)prevVelocity=velocity;previous=sample;
   }
   const score=Math.abs(m.coverageSum/base.length-.50)+.25*(m.maxCoverage-m.minCoverage)+.15*Math.max(m.maxCenterX,m.maxCenterY)+.02*Math.abs(config.azimuthDeg-45)/30;
   return{config,samples,metrics:{...m,meanCoverage:m.coverageSum/base.length},failed,score};
 }
 for(const distance of [3.2,3.6,4.0])for(const azimuthDeg of [40,55,70])for(const height of [1.6,1.8])for(const focalMm of [32,36,40])results.push(audit({distance,azimuthDeg,height,focalMm}));
 const passed=results.filter(q=>!q.failed.length).sort((a,b)=>a.score-b.score);
 const best=passed[0]||results.sort((a,b)=>a.failed.length-b.failed.length||a.score-b.score)[0];
 const oldCoverage=prior.rows.map(r=>(r.ndc[3]-r.ndc[2])/2);
 const payload={version:'dormant-grounded-tracking-camera-v1',status:passed.length?'actual_bounded_tracking_camera_geometry_pass':'HOLD_tracking_camera_geometry',renderAuthorized:false,rasterCount:0,priorCameraReceiptSha256:priorHash,nominalProposalSha256:p.proposal_sha256,sourceCurveSha256:curve.curveSha256,actorId:curve.actorId,worldId:curve.worldId,captions:curve.originalCaptionClock,actualBoxes:boxes,sourceTrackOffsetFromStableCamera:maxOffset,actualMedianBodyCenterHeight:centerHeight,limits,oldFraming:{minCoverage:Math.min(...oldCoverage),maxCoverage:Math.max(...oldCoverage),lastCoverage:oldCoverage.at(-1)},testedCandidates:results.length,passedCandidates:passed.length,chosenConfig:best.config,metrics:best.metrics,failedTicks:best.failed,samples:best.samples,cameraScope:'actual geometry only, continuous tracking group, terrain-only occlusion; foliage/visual grading not verified'};
 return{...payload,proposalSha256:await digest(new TextEncoder().encode(sig(payload)))};
}
