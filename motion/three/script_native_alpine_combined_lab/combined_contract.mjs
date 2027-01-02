/** Bind only exact independently measured world/cast profiles and source receipts.
 * A new profile requires actual proof; never silently reuse an actor or world. */
const req=(ok,m)=>{if(!ok)throw Error(m)};
const H=async s=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',new TextEncoder().encode(s))),x=>x.toString(16).padStart(2,'0')).join('');
export const verifiedCombinedProfiles={
 'alpine-actual-combined-geometry-lab':{worldId:'alpine',seed:1001454887,actorId:'actor-1956364835884165',modelSha:'4fe5f281d0f15e50760e149c2526778a5a6b8a5f1633a381adf212d6e5b82aab',animSha:'a561be52345e83d78f624c2ddc633feffb0c569a84cb0c4675c9666564dca887',triangles:6722,vertices:4043,skinMeshes:2,ticks:121,cutTicks:[60],curveSha:'bb9a994ca3c531749d71a6c4ce0a4e34cace95501dcde6735b1ec73295d2c77e',receiptSha:{tracking:'7a7f5fd296665a25904191765e728b256a6e49a9143307e59afe3b914fd94dca',curve:'eec1aa34d121b51db25453baebfddc4faa9d18d940dd851a89aa560ff0c2b2b7',proposal:'98fbd4399411a3029cc729d35ceb9cca0b3b37508b9046224da935927065990d'}},
 'cedar-actual-combined-geometry-lab':{worldId:'cedar',seed:2317164661,actorId:'actor-158de5f113d26847',modelSha:'3573078d5b3dbb76eb9f3ea17f702324b0df018bacf182680bde04884ea1c183',animSha:'a561be52345e83d78f624c2ddc633feffb0c569a84cb0c4675c9666564dca887',triangles:7440,vertices:4803,skinMeshes:3,ticks:121,curveSha:'c3067b4e86d0ecb3e8e90512cf548411f1e2d426f9c49cb4c869ac1944c13102',receiptSha:{tracking:'5915204bd1272da248e1857529b0edc5da77c1772b357695aad474e4e672c41d',curve:'46c0f700c692d478123a659abb1ae789c50f5127521df21b1811ab5db2bb1dc2',proposal:'bc4c0c60e1efd438bd723a431892f22c107e21903b4ebda3a6e799ce0e8e16c7'}},
 'kapok-actual-combined-geometry-lab':{worldId:'kapok',seed:79043701,actorId:'actor-e774e6388d5ac893',modelSha:'7babb8654de360c819570a4e0ebf81484e23e81b00811f5ecd22917986fa83e7',animSha:'325d452b39c233d428043fa6ba1b9a17338217e5a92532fdf411c66e390c2a76',triangles:8732,vertices:5563,skinMeshes:3,ticks:121,curveSha:'aa82a74ea525cad52c5f95de3c1fa6ddb8524001095f7f7daa4c5f98a9ff60e9',receiptSha:{tracking:'4c2392e6c8b83043f493edc5e2abccd23aab201419c91603168784aa610c4f99',curve:'87f5639200ce0e6be023ef518d80514bc27aa8fdfdba84030277a120a8e845a6',proposal:'cf506ce6dc815dc70ef4f0ae00b4428a0b9c701ca65801012e6643a46857b51a'}}
};
export async function verifyImmutableCombinedReceipts(raw,mode){
 const profile=verifiedCombinedProfiles[mode];req(profile,'Dormant exact combined profile only');
 const result={};for(const [k,sha]of Object.entries(profile.receiptSha)){req(typeof raw?.[k]==='string'&&await H(raw[k])===sha,'Combined source receipt changed: '+k);result[k]=JSON.parse(raw[k]);}return result;
}
export function validateCombinedBinding({p,curve,rows,tracking,terrain,mode}){
 const q=verifiedCombinedProfiles[mode],b=p?.source_binding;
 req(q&&p.render_authorized===false&&curve.renderAuthorized===false&&tracking.renderAuthorized===false,'Dormant exact combined profile only');
 req(b.actor_id===q.actorId&&b.world_id===q.worldId&&b.source_identity.model_sha256===q.modelSha&&b.source_identity.animation_sha256===q.animSha&&curve.actorId===q.actorId&&curve.worldId===q.worldId&&curve.curveSha256===q.curveSha&&tracking.actorId===q.actorId&&tracking.worldId===q.worldId&&tracking.sourceCurveSha256===q.curveSha,'Exact cast/source/world identity mismatch');
 req(p.proposed_compiled.worlds[q.worldId].seed===q.seed&&terrain.binding.worldId===q.worldId&&terrain.binding.seed===q.seed&&terrain.meshes.length===9&&terrain.renderAuthorized===false,'Exact terrain identity mismatch');
 req(rows.length===q.ticks&&tracking.samples.length===q.ticks&&tracking.actualBoxes.length===q.ticks&&rows.every((r,i)=>r.tick===i)&&tracking.samples.every((r,i)=>r.tick===i)&&tracking.actualBoxes.every((r,i)=>r.tick===i),'Exact corrected pose/camera clock mismatch');
 return q;
}
