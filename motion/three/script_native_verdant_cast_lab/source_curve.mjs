/** Independent authored root proposal, no retiming or pose correction. */
const require=(ok,msg)=>{if(!ok)throw Error(msg)};
const digest=async v=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',new TextEncoder().encode(JSON.stringify(v)))),x=>x.toString(16).padStart(2,'0')).join('');
export async function proposeAuthoredRootCurve(p,track,hipScale,duration){
 require(p?.version==='verdant-source-cast-candidate-v1'&&p.render_authorized===false&&p.status==='source_candidate_native_hold','Require exact dormant new cast proposal');
 const b=p.source_binding,old=p.original_compiled,now=p.proposed_compiled;
 require(p.compiled_source_sha256==='53c82a1b34e1ee79cc13dc71ff13bdd6676e9f6794b70fdf724e67d5833b826e'&&b.actor_id==='actor-b89927c97f86d83e'&&b.world_id==='verdant'&&old.total_ticks===120&&JSON.stringify(old)===JSON.stringify(now)&&b.source_identity.actual_walk_verified===false,'Exact immutable Verdant fixture or new cast scope changed');
 require(b.source_identity.source_asset==='Male_Adult_04'&&b.source_identity.animation_sha256==='a561be52345e83d78f624c2ddc633feffb0c569a84cb0c4675c9666564dca887','Unsupported source asset');
 require(b.actions.every(a=>a.kind==='walk')&&old.total_ticks===now.total_ticks&&old.total_ticks<=180&&old.shots.every(s=>s.cast.length===1&&s.cast[0].actions.length===1&&s.cast[0].actions[0].kind==='walk'&&s.cast[0].actions[0].start.yaw_rad===0&&s.cast[0].actions[0].end.yaw_rad===0),'Walk-only fixed heading required');
 // Accept only parser's canonical unspecified-distance walk phrase. No generic natural-language interpretation.
 require(old.shots.every(s=>/^(?:In a (?:wide )?modern tropical highland valley called [a-z][a-z0-9_-]*, )?[A-Z][a-zA-Z0-9_-]* walks forward for [1-9][0-9]* seconds?\.$/.test(s.caption)),'Explicit or unsupported distance/speed caption');
 require(track?.name?.toLowerCase().endsWith('.position')&&track.getInterpolation()===2301&&track.times.length>=2&&track.values.length===track.times.length*3&&Math.abs(duration-1.2)<1e-6&&Number.isFinite(hipScale)&&hipScale>=.9&&hipScale<=1.1,'Unsupported immutable source track');
 const ts=Array.from(track.times),vs=Array.from(track.values);
 require(ts.every(Number.isFinite)&&vs.every(Number.isFinite)&&ts.every((v,i)=>i===0||v>ts[i-1])&&Math.abs(ts[0])<1e-6&&Math.abs(ts.at(-1)-duration)<1e-6,'Invalid source track timestamps');
 function evaluate(t){if(t<=ts[0])return vs.slice(0,3);if(t>=ts.at(-1))return vs.slice(-3);let i=0;while(ts[i+1]<t)i++;const a=(t-ts[i])/(ts[i+1]-ts[i]);return [0,1,2].map(k=>vs[i*3+k]+(vs[(i+1)*3+k]-vs[i*3+k])*a);}
 const initial=old.shots[0].cast[0].actions[0].start.xz_m,origin=evaluate(0),end=evaluate(duration),stride=end.map((v,i)=>(v-origin[i])*hipScale);
 const samples=Array.from({length:old.total_ticks+1},(_,tick)=>{const cycle=Math.floor(tick/36),phase=(tick%36)/30,pos=evaluate(phase);return {tick,cycle,phase,yaw:0,xz:[initial[0]+cycle*stride[0]+(pos[0]-origin[0])*hipScale,initial[1]+cycle*stride[2]+(pos[2]-origin[2])*hipScale]};});
 const trackSha=await digest({name:track.name,times:ts,values:vs,interpolation:track.getInterpolation(),hipScale,duration});
 const payload={version:'source-authored-walk-root-v1',status:'derived_exact_track_native_hold',renderAuthorized:false,sourceAsset:b.source_identity.source_asset,sourceModelSha256:b.source_identity.model_sha256,sourceAnimationSha256:b.source_identity.animation_sha256,nominalProposalSha256:p.proposal_sha256,actorId:b.actor_id,worldId:b.world_id,sourceTrackSha256:trackSha,cycleTicks:36,sourceDuration:duration,sourceStride:stride,originalCaptionClock:old.shots.map(s=>({id:s.id,caption:s.caption,start_tick:s.start_tick,end_tick:s.end_tick,actor_id:s.cast[0].actor_id,design_sha256:s.cast[0].design_sha256,world_id:s.world_id,world_sha256:s.world_sha256,camera:s.camera})),samples};
 return {...payload,curveSha256:await digest(payload)};
}
