/** Dormant script/actual mesh ground-root binding. No animation or route authorization. */
const require=(ok,msg)=>{if(!ok)throw Error(msg)};
const finite=(a,n)=>Array.isArray(a)&&a.length===n&&a.every(Number.isFinite);
const angle=(a,b)=>Math.atan2(Math.sin(b-a),Math.cos(b-a));
const mix=(a,b,t)=>a+(b-a)*t;
const same=(a,b)=>a.length===b.length&&a.every((x,i)=>Math.abs(x-b[i])<1e-7);
const keys=(o,known)=>o&&typeof o==='object'&&!Array.isArray(o)&&Object.keys(o).every(k=>known.includes(k))&&known.every(k=>Object.hasOwn(o,k));
// Conservative swept XZ disc vs true transformed geometry AABB. Corner false
// positives are permitted; exact skin/prop collisions require later proof.
function segmentBox(a,b,box,r,height){
 if(Math.max(a[1],b[1])+height<box.min.y||Math.min(a[1],b[1])>box.max.y)return false;
 let lo=0,hi=1;
 for(const k of [0,2]){const mn=(k===0?box.min.x:box.min.z)-r,mx=(k===0?box.max.x:box.max.z)+r,d=b[k]-a[k];
  if(Math.abs(d)<1e-12){if(a[k]<mn||a[k]>mx)return false;continue;}
  const q=(mn-a[k])/d,u=(mx-a[k])/d;lo=Math.max(lo,Math.min(q,u));hi=Math.min(hi,Math.max(q,u));if(lo>hi)return false;
 }return true;
}
function realMeshes(xs,label){require(Array.isArray(xs)&&xs.length<=256,label+' list invalid');for(const m of xs){require(m?.isMesh&&!m.isInstancedMesh&&!m.isSkinnedMesh&&m.geometry?.attributes?.position&&m.geometry.attributes.position.count>=3,label+' requires static actual mesh');m.updateWorldMatrix(true,false);require(m.matrixWorld.elements.every(Number.isFinite),label+' transform invalid');}return xs;}
function box(T,m){m.updateWorldMatrix(true,true);const b=new T.Box3().setFromObject(m,true);require(!b.isEmpty()&&[...b.min.toArray(),...b.max.toArray()].every(Number.isFinite),'Invalid actual obstacle bounds');return b;}
function raySurface(T,meshes,x,z,top,bottom){const r=new T.Raycaster(new T.Vector3(x,top,z),new T.Vector3(0,-1,0),0,top-bottom);const h=r.intersectObjects(meshes,false)[0];return h?.point.y??null;}
function prepare(T,w,binding){
 require(keys(binding,['worldId','seed','terrain','props','obstacles','water'])&&binding.worldId===w.id&&binding.seed===w.seed,'World/seed binding differs from compiled intent');
 const terrain=realMeshes(binding.terrain,'Terrain'),water=realMeshes(binding.water,'Water');require(terrain.length,'Missing actual terrain');
 require((w.water==='none')===(water.length===0),'Script water geometry does not match declared world');
 const terrainBox=new T.Box3();for(const m of terrain)terrainBox.union(box(T,m));for(const m of water)terrainBox.union(box(T,m));
 const top=terrainBox.max.y+1,bottom=terrainBox.min.y-1;
 const at=(x,z,which=terrain)=>raySurface(T,which,x,z,top,bottom);
 require(binding.props&&typeof binding.props==='object'&&!Array.isArray(binding.props),'Invalid script props geometry');
 const expected=w.objects.map(o=>o.id).sort();require(sameStrings(Object.keys(binding.props).sort(),expected),'Script prop roster must exist exactly once before first shot');
 const objects=[];const ids=new Set();
 for(const p of w.objects){const o=binding.props[p.id];require(o?.isObject3D&&!ids.has(o),'Duplicate actual prop instance');ids.add(o);o.updateWorldMatrix(true,true);const anchor=o.getWorldPosition(new T.Vector3());require(Math.hypot(anchor.x-p.xz_m[0],anchor.z-p.xz_m[1])<=.01,'Script prop anchor differs');const bounds=box(T,o),g=at(anchor.x,anchor.z);require(g!==null&&Math.abs(bounds.min.y-g)<=.08,'Script prop actual support gap');objects.push({id:p.id,bounds});}
 require(Array.isArray(binding.obstacles)&&binding.obstacles.length<=2048,'Invalid static obstacle list');
 for(let i=0;i<binding.obstacles.length;i++){const o=binding.obstacles[i];require(o?.isObject3D&&!ids.has(o),'Duplicate actual obstacle instance');ids.add(o);objects.push({id:'scenery-'+i,bounds:box(T,o)});}
 return {at,water,objects};
}
function sameStrings(a,b){return a.length===b.length&&a.every((x,i)=>x===b[i]);}
function rootAt(T,w,x,z,r){
 const ys=[];for(const [dx,dz]of [[0,0],...Array.from({length:8},(_,i)=>[r*Math.cos(i*Math.PI/4),r*Math.sin(i*Math.PI/4)])]){const y=w.at(x+dx,z+dz);require(Number.isFinite(y),'Actor footprint outside actual terrain');const water=w.water.length?w.at(x+dx,z+dz,w.water):null;require(water===null||water-y<=.015,'Actor footprint in actual water');ys.push(y);}
 const slope=Math.max(...ys.slice(1).map(y=>Math.abs(y-ys[0])/r));require(slope<=.60,'Actor footprint slope exceeds grounded walk gate');return{root:[x,ys[0],z],slope};
}
/** Consume exact compiler result and actual static geometry, sample every root
 * boundary at 30fps, preserve actor/world revisits. Does not reroute actors,
 * render, measure foot contact, accept skinned character, or certify visuals.
 * This is conservative path feasibility, not an exact collision simulation. */
export function verifyScriptGroundPaths(T,compiled,worldBindings,{labOnly=false}={}){
 require(labOnly===true,'Dormant lab only');require(T?.REVISION==='187','Require existing pinned Three.js 0.187');
 require(compiled?.version==='procedural-scene-intent-v1'&&compiled.fps===30&&compiled.render_authorized===false&&compiled.status==='intent_compiled_native_review_required','Need validated dormant compiled intent');
 require(Number.isInteger(compiled.total_ticks)&&compiled.total_ticks>0&&compiled.total_ticks<=9000&&Array.isArray(compiled.shots)&&compiled.shots.length<=128,'Invalid compiled clock');
 require(worldBindings&&sameStrings(Object.keys(worldBindings).sort(),Object.keys(compiled.worlds).sort()),'Compiled world bindings incomplete');
 let sampleCount=0,maxSlope=0,global=0;const worlds={},last=new Map(),clocks=new Map(),shots=[];
 for(const [id,w]of Object.entries(compiled.worlds))worlds[id]=prepare(T,w,worldBindings[id]);
 for(const shot of compiled.shots){const world=worlds[shot.world_id],duration=shot.end_tick-shot.start_tick;require(world&&shot.start_tick===global&&Number.isInteger(duration)&&duration>0,'Compiled shot clock discontinuity');require((clocks.get(shot.world_id)||0)===shot.world_start_tick&&shot.world_end_tick-shot.world_start_tick===duration,'Persistent world clock discontinuity');
  require(Array.isArray(shot.cast)&&shot.cast.length<=1,'Multi-actor collision not verified by this single-actor gate');const tracks=[];for(const track of shot.cast){const actor=compiled.actors[track.actor_id];require(actor&&Number.isFinite(actor.height_m)&&actor.height_m>=1.2&&actor.height_m<=2.2,'Missing actor geometry envelope');const radius=.35,height=actor.height_m;
   const stateKey=shot.world_id+'\0'+track.actor_id;let prior=last.get(stateKey),samples=[],cursor=0;
   for(const a of track.actions){require(['idle','walk','turn'].includes(a.kind)&&a.start_tick===cursor&&a.end_tick-a.start_tick===a.ticks&&Number.isInteger(a.ticks)&&a.ticks>0&&finite(a.start.xz_m,2)&&finite(a.end.xz_m,2)&&Number.isFinite(a.start.yaw_rad)&&Number.isFinite(a.end.yaw_rad),'Invalid action track');
    for(let n=0;n<=a.ticks;n++){const t=n/a.ticks,x=mix(a.start.xz_m[0],a.end.xz_m[0],t),z=mix(a.start.xz_m[1],a.end.xz_m[1],t),yaw=a.start.yaw_rad+angle(a.start.yaw_rad,a.end.yaw_rad)*t;const limit=compiled.worlds[shot.world_id].extent_m/2;require(Math.abs(x)+radius<=limit&&Math.abs(z)+radius<=limit,'Actor footprint outside declared local world');const q=rootAt(T,world,x,z,radius);maxSlope=Math.max(maxSlope,q.slope);const tick=shot.world_start_tick+a.start_tick+n;
     if(prior){if(tick===prior.worldTick){require(same(prior.root,q.root)&&Math.abs(angle(prior.yaw,yaw))<1e-7,'Root/pose changes across actual world revisit or action seam');}else{require(tick===prior.worldTick+1,'Actual world actor tick gap');require(Math.abs(q.root[1]-prior.root[1])<=.10,'Actor root vertical discontinuity');}}
     for(const ob of world.objects)require(!segmentBox(prior?.root??q.root,q.root,ob.bounds,radius,height),'Actual obstacle intersects conservative actor path: '+ob.id);
     prior={worldTick:tick,root:q.root,yaw};if(n!==0||a.start_tick===0){samples.push(prior);sampleCount++;require(sampleCount<=30000,'Native root sample budget exceeded');}
    }cursor=a.end_tick;
   }require(cursor===duration,'Actor track does not cover shot');last.set(stateKey,prior);tracks.push({actorId:track.actor_id,designSha256:track.design_sha256,samples});
  }shots.push({id:shot.id,worldId:shot.world_id,tracks});clocks.set(shot.world_id,shot.world_end_tick);global=shot.end_tick;
 }
 require(global===compiled.total_ticks,'Incomplete compiled clock');return{status:'geometry_root_path_pass',renderAuthorized:false,actualSoleOrRigVerified:false,collision:'conservative-static-AABB-envelope-only',samples:sampleCount,maxSlope,shots};
}
