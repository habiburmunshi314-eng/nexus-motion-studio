/** Geometry gate for a separately recompiled source-speed proposal. No animation authorization. */
import {verifyScriptGroundPaths} from '../script_native_path_lab/path_gate.mjs';
const need=(x,m)=>{if(!x)throw Error(m)};
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
export function verifyProposedWalkGeometry(T,p,worldBindings,{labOnly=false}={}){
 need(labOnly===true&&p?.version==='script-walk-source-speed-proposal-v1'&&p.status==='source_speed_proposed_native_hold'&&p.render_authorized===false,'Explicit dormant source-speed proposal required');
 const old=p.original_compiled,now=p.proposed_compiled,b=p.source_binding;
 need(same(old,b.compiled)&&same(old.worlds,now.worlds)&&same(old.actors,now.actors)&&old.total_ticks===now.total_ticks&&old.shots.length===now.shots.length,'Original identity/world/clock changed');
 need(b.source_identity?.verified_source_clips?.includes('walk')&&Number.isFinite(p.source_nominal_speed_mps)&&p.source_nominal_speed_mps>0&&b.actions.every(a=>a.kind==='walk'&&a.source_nominal_walk_speed_mps===p.source_nominal_speed_mps),'No exact verified source nominal speed');
 let prev=null;
 for(let i=0;i<now.shots.length;i++){
  const a=old.shots[i],z=now.shots[i];
  for(const k of ['id','world_id','world_sha256','transition','caption','start_tick','end_tick','world_start_tick','world_end_tick','camera'])need(same(a[k],z[k]),'Original shot modified: '+k);
  need(z.cast.length===1&&a.cast.length===1&&z.cast[0].actor_id===a.cast[0].actor_id&&z.cast[0].design_sha256===a.cast[0].design_sha256&&z.cast[0].actions.length===a.cast[0].actions.length,'Original source actor changed');
  for(let j=0;j<z.cast[0].actions.length;j++){
   const x=a.cast[0].actions[j],y=z.cast[0].actions[j];
   need(x.kind==='walk'&&y.kind==='walk'&&x.ticks===y.ticks&&x.start_tick===y.start_tick&&x.end_tick===y.end_tick&&x.start.yaw_rad===y.start.yaw_rad&&x.end.yaw_rad===y.end.yaw_rad,'Original action clock/heading changed');
   need(prev?same(prev,y.start):same(x.start,y.start),'Proposed root discontinuity');
   const delta=y.end.xz_m.map((v,k)=>v-y.start.xz_m[k]),length=p.source_nominal_speed_mps*y.ticks/30,yaw=y.start.yaw_rad;
   need(Math.abs(delta[0]-Math.sin(yaw)*length)<2e-7&&Math.abs(delta[1]-Math.cos(yaw)*length)<2e-7,'Proposed walking speed or heading changed');
   prev=y.end;
  }
 }
 const geometry=verifyScriptGroundPaths(T,now,worldBindings,{labOnly:true});
 return {status:'source_speed_proposal_actual_root_geometry_native_hold',geometry,renderAuthorized:false,actualSoleOrRigVerified:false,cameraVerified:false};
}
