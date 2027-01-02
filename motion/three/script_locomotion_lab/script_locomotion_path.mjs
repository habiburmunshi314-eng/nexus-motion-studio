/** Lab only: recheck geometry root path on caller's actual static world. Never renders. */
import {verifyScriptGroundPaths} from '../script_native_path_lab/path_gate.mjs';
const require=(ok,msg)=>{if(!ok)throw Error(msg)};
const close=(a,b)=>Math.abs(a-b)<1e-7;
export function evaluateTypedLocomotionPath(T,binding,worldBindings,{labOnly=false}={}){
 require(labOnly===true,'Explicit lab only');
 require(binding?.version==='script-locomotion-hold-v1'&&binding.status==='typed_binding_native_hold'&&binding.render_authorized===false,'Typed binding required; no native approval');
 const p=binding.compiled;require(p?.fps===30&&Object.keys(p.worlds).length===1&&Object.keys(p.actors).length===1,'Unexpected compiled world/cast');
 require(p.worlds[binding.world_id]&&p.actors[binding.actor_id],'Binding/world actor mismatch');
 require(binding.native_adapter_scope?.grounded_cast_ara_identity_substitution_allowed===false&&binding.native_adapter_scope?.rocketbox_fixed_route_reuse_allowed===false,'Unsupported source substitution');
 const rows=[];
 for(const s of p.shots){require(s.world_id===binding.world_id&&s.cast.length===1&&s.cast[0].actor_id===binding.actor_id,'Changed shot actor/world');
 for(const a of s.cast[0].actions){require(['walk','idle'].includes(a.kind),'Unsupported native action');
 rows.push({shot_id:s.id,kind:a.kind,start_tick:s.world_start_tick+a.start_tick,end_tick:s.world_start_tick+a.end_tick,start:a.start,end:a.end});}}
 require(rows.length===binding.actions.length,'Changed typed action count');
 for(let i=0;i<rows.length;i++){const x=rows[i],y=binding.actions[i];require(x.shot_id===y.shot_id&&x.kind===y.kind&&x.start_tick===y.start_tick&&x.end_tick===y.end_tick&&x.start.xz_m.every((n,k)=>close(n,y.start.xz_m[k]))&&x.end.xz_m.every((n,k)=>close(n,y.end.xz_m[k]))&&close(x.start.yaw_rad,y.start.yaw_rad)&&close(x.end.yaw_rad,y.end.yaw_rad),'Changed typed action root or clock')}
 const geometry=verifyScriptGroundPaths(T,p,worldBindings,{labOnly:true});
 return {status:'typed_script_actual_root_path_native_hold',worldId:binding.world_id,actorId:binding.actor_id,sourceIdentity:binding.source_identity,geometry,renderAuthorized:false,actualSoleOrRigVerified:false,nativeReasons:[...new Set(binding.actions.flatMap(a=>a.reasons))]};
}
