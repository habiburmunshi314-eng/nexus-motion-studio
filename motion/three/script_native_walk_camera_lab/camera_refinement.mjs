/** Explicit camera-only refinement proposal from measured original framing.
 * Preserve original camera positions, target, shot types, caption clocks and actors.
 * Only adjust the same automatically selected focal length for the entire sequence.
 */
const need=(v,m)=>{if(!v)throw Error(m)};
const hash=async v=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',v)),x=>x.toString(16).padStart(2,'0')).join('');
const sig=v=>JSON.stringify(v);
export async function proposeAutoCamera(p,curve,baselineBytes,{optIn=false}={}){
 need(optIn===true&&p.render_authorized===false&&curve.renderAuthorized===false,'Explicit dormant opt-in required');
 const baselineSha=await hash(baselineBytes);need(baselineSha==='e43a26bcf3cf3feaf7ba9555d587e4838b4f60522ed73d9fb6b595e907cd425e','Original camera receipt changed');
 const b=JSON.parse(new TextDecoder().decode(baselineBytes)),shots=p.proposed_compiled.shots,prior=p.original_compiled.shots;
 need(b.status==='HOLD_original_camera'&&b.rows.length===curve.samples.length&&b.rows.length===121&&b.rows.every((r,i)=>r.tick===i&&r.ndc.length===4&&r.ndc.every(Number.isFinite)&&!r.behind&&r.clearance>=.10),'Unsupported original actual framing audit');
 need(shots.length===prior.length&&shots.every((s,i)=>sig(s.camera)===sig(prior[i].camera)&&s.caption===prior[i].caption&&s.start_tick===prior[i].start_tick&&s.end_tick===prior[i].end_tick&&s.world_id===prior[i].world_id&&s.world_sha256===prior[i].world_sha256&&s.cast[0].actor_id===prior[i].cast[0].actor_id),'Original camera/caption/actor scope changed');
 const originalFocal=shots[0].camera.focal_mm;
 need(originalFocal===35&&shots.every(s=>s.camera.focal_mm===originalFocal&&['fixed','dolly'].includes(s.camera.kind)),'Only original automatic common 35mm fixed/dolly group supported');
 const maxNDC=Math.max(...b.rows.flatMap(r=>r.ndc.map(Math.abs))),margin=.08;
 // Lens scaling is exactly linear in NDC for fixed eye/target and projection
 // center. Choose largest half-mm focal length within margin, preserve all else.
 const focal=Math.floor(originalFocal*(1-margin)/maxNDC*2)/2;
 need(focal>=originalFocal*.85&&focal<=originalFocal&&Number.isFinite(focal),'Refinement exceeds bounded 15% lens variation');
 const cameraOriginal=Object.fromEntries(shots.map(s=>[s.id,structuredClone(s.camera)]));
 const refinedCameras=Object.fromEntries(shots.map(s=>[s.id,{...structuredClone(s.camera),focal_mm:focal}]));
 for(let i=1;i<shots.length;i++){const a=refinedCameras[shots[i-1].id],c=refinedCameras[shots[i].id];need(sig(a.end_m)===sig(c.start_m)&&sig(a.look_at_m)===sig(c.look_at_m)&&a.focal_mm===c.focal_mm,'Camera cut discontinuity');}
 const body={version:'exact-auto-camera-lens-proposal-v1',status:'proposed_camera_native_review_required',renderAuthorized:false,nominalProposalSha256:p.proposal_sha256,sourceCurveSha256:curve.curveSha256,baselineCameraReceiptSha256:baselineSha,actorId:curve.actorId,worldId:curve.worldId,originalCaptionClock:curve.originalCaptionClock,cameraOriginal,refinedCameras,originalFocalMm:originalFocal,refinedFocalMm:focal,originalMaxAbsNDC:maxNDC,predictedMargin:1-maxNDC*focal/originalFocal,minRequiredMargin:margin,maxLensChangeFraction:.15,cutEyeTargetAndLensContinuity:true};
 return {...body,proposalSha256:await hash(new TextEncoder().encode(sig(body)))};
}
