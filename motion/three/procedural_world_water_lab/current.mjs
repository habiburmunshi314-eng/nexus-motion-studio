/** Dormant reduced-order current on actual script stream geometry. Illustrative
 * kinematics only, not CFD, flood prediction, fluid simulation or navigation.
 * Empirical uniform-flow Manning SI speed and bounded constant Q. */
const need=(a,m)=>{if(!a)throw Error(m)};const mix=(a,b,t)=>a+(b-a)*t;
function rayY(T,meshes,x,z,top,bottom){const ray=new T.Raycaster(new T.Vector3(x,top,z),new T.Vector3(0,-1,0),0,top-bottom);return ray.intersectObjects(meshes,false)[0]?.point.y??null;}
function u(seed,i){let x=(seed^Math.imul(i+17,0x9e3779b1))>>>0;x=Math.imul(x^(x>>>16),0x7feb352d);x=Math.imul(x^(x>>>15),0x846ca68b);return ((x^(x>>>16))>>>0)/4294967296}
export function buildStreamCurrent(T,stream,{labOnly=false,roughness=.04,markers=24,ticks=120}={}){
 need(labOnly===true,'Dormant lab only');need(T?.REVISION==='187'&&stream?.status==='actual_local_stream_geometry_only_not_fluid'&&stream.renderAuthorized===false&&stream.binding?.water?.length===1&&Array.isArray(stream.meshes)&&stream.meshes.length===9,'Require actual script stream geometry');
 need(Number.isFinite(roughness)&&roughness>=.025&&roughness<=.08,'Invalid illustrative channel roughness');need(Number.isInteger(markers)&&markers>=1&&markers<=32&&Number.isInteger(ticks)&&ticks>=1&&ticks<=720,'Invalid fixed clock / marker budget');
 const w=stream.binding.water[0],p=w.geometry.attributes.position;need(w.isMesh&&p.count===365&&w.geometry.index.count===1728,'Unexpected actual stream mesh topology');w.updateMatrixWorld(true);const identity=new T.Matrix4();need(w.matrixWorld.elements.every((x,i)=>Math.abs(x-identity.elements[i])<1e-9),'Actual stream transform not identity');
 let top=-Infinity,bottom=Infinity;for(const m of [...stream.meshes,w]){m.geometry.computeBoundingBox();top=Math.max(top,m.geometry.boundingBox.max.y+2);bottom=Math.min(bottom,m.geometry.boundingBox.min.y-2);}
 const sections=[];let dist=0,depthProbes=0,minDepth=Infinity,maxDepth=0;const cols=5,N=73;
 // Actual rows ordered upstream to downstream. Measured depth/width area
 // and rectangular-side wetted perimeter are a bounded approximation.
 for(let j=N-1;j>=0;j--){let pts=[],depth=[];for(let i=0;i<cols;i++){const a=j*cols+i,x=p.getX(a),y=p.getY(a),z=p.getZ(a),bed=rayY(T,stream.meshes,x,z,top,bottom);need(Number.isFinite(bed)&&y-bed>.10,'Actual channel depth HOLD');const d=y-bed;depth.push(d);pts.push([x,y,z]);minDepth=Math.min(minDepth,d);maxDepth=Math.max(maxDepth,d);depthProbes++;}
  const center=pts[2],left=pts[0],right=pts[4],width=right[0]-left[0];need(width>0&&pts.every(q=>Math.abs(q[1]-center[1])<1e-7&&Math.abs(q[2]-center[2])<1e-7),'Unexpected actual section orientation');let area=0,perim=depth[0]+depth.at(-1);for(let i=0;i<cols-1;i++){let dx=pts[i+1][0]-pts[i][0];need(dx>0,'Actual stream section is nonmonotonic');area+=dx*(depth[i]+depth[i+1])/2;perim+=Math.hypot(dx,depth[i+1]-depth[i]);}
  let slope=null;if(sections.length){const prev=sections.at(-1),len=Math.hypot(center[0]-prev.center[0],center[2]-prev.center[2]);need(len>0&&center[2]<prev.center[2]&&center[1]<prev.center[1],'Actual stream does not descend');dist+=len;slope=(prev.center[1]-center[1])/len;}
  sections.push({center,left,right,distance:dist,area,perim,width,slope});
 }
 sections[0].slope=sections[1].slope;
 const cap=sections.map(s=>{const R=s.area/s.perim;return Math.min(s.area/roughness*R**(2/3)*Math.sqrt(s.slope),.72*Math.sqrt(9.81*s.area/s.width)*s.area);});const Q=.9*Math.min(...cap);need(Number.isFinite(Q)&&Q>0,'Actual discharge HOLD');
 for(const s of sections)s.velocity=Q/s.area;const maxFroude=Math.max(...sections.map(s=>s.velocity/Math.sqrt(9.81*s.area/s.width))),maxDischargeError=Math.max(...sections.map(s=>Math.abs(s.velocity*s.area-Q)));need(maxFroude<.8&&maxDischargeError<1e-8,'Discharge continuity or bounded subcritical gate failed');
 function sectionAt(d){let l=0,r=sections.length-1;while(r-l>1){const m=(l+r)>>1;if(sections[m].distance<=d)l=m;else r=m;}const a=sections[l],b=sections[r],t=(d-a.distance)/(b.distance-a.distance);return{left:a.left.map((x,i)=>mix(x,b.left[i],t)),right:a.right.map((x,i)=>mix(x,b.right[i],t)),speed:mix(a.velocity,b.velocity,t)};}
 const seed=stream.binding.seed,states=Array.from({length:markers},(_,i)=>({id:i,distanceM:dist*.12*u(seed,i),lateral:.18+.64*u(seed,i+97)}));const frames=[];let waterIntersectionChecks=0,exited=0,maxIncrement=0;
 for(let frame=0;frame<=ticks;frame++){const out=[];for(const m of states){if(m.exited)continue;if(frame){let at=sectionAt(m.distanceM),ds=at.speed/30;need(ds>0&&ds<.15,'Unexpected marker velocity');m.distanceM+=ds;maxIncrement=Math.max(maxIncrement,ds);if(m.distanceM>dist){m.exited=true;exited++;continue;}}
   const a=sectionAt(m.distanceM),x=mix(a.left[0],a.right[0],m.lateral),z=mix(a.left[2],a.right[2],m.lateral),y=rayY(T,[w],x,z,top,bottom);need(Number.isFinite(y),'Marker left actual rendered water');waterIntersectionChecks++;out.push({id:m.id,distanceM:m.distanceM,position:[x,y,z],velocityMps:a.speed});}frames.push({tick:frame,markers:out});}
 return{status:'illustrative_actual_water_surface_current_only',renderAuthorized:false,fluidSimulationVerified:false,sections,frames,stats:{sections:sections.length,actualDepthProbes:depthProbes,minDepthM:minDepth,maxDepthM:maxDepth,dischargeM3s:Q,minVelocityMps:Math.min(...sections.map(s=>s.velocity)),maxVelocityMps:Math.max(...sections.map(s=>s.velocity)),maxFroude,maxDischargeError,actualChannelCenterLengthM:dist,waterIntersectionChecks,maxMarkerIncrementM:maxIncrement,exitedNoRespawn:exited,frames:frames.length}};
}
