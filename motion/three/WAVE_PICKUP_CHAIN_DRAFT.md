# Exact same-world wave → physical stance transition → slim-carton pickup (DRAFT)

**Status:** route-specific actor/ground/collision/ownership numerical proof + 15 actual low-res representative camera views (12 baseline, 3 revised). Narrow literal illustrative sequence only. No planner/registry/workflow/public activation; generic story coverage remains held. No new actor, table, carton, music or source license import. No arbitrary objects, women, wet/sloped surface, carrying after pickup, release/put-down, mere camera crop, simulated force claim or generic pose interpolation support.

## Source files
`rocketbox_wave_pickup_chain_scene.mjs`, `rocketbox_wave_pickup_chain.html`, and `normalize_grasp.py` source-only. The module intentionally imports existing exact NEXUS `rocketbox_cast.mjs`, `rocketbox_environment.mjs` and pinned assets; local symlinks used for research are not distributable files. Existing runtime pins for exact M01/animation/KinemIQ donor must continue to be checked; no binary assets belong in draft patch. Parent root should apply route-specific planner/ledger/registry/workflow only after explicit integration approval and independent regressions.

## Exact native setup contract
```
rocketbox_version: 'rocketbox-wave-pickup-chain-v1'
rocketbox_clip: 'wave_step_pickup'
rocketbox_asset: 'Male_Adult_01'
rocketbox_frames: 182
scene,location: 'forest'; light:'day'; wet:false; parked:false;
crowd_count:0; action:'default'; no competing route flags/props
actor_profile: {id: 16 lowercase hex, age:18..65, female:false, wardrobe:'modern_neutral'}
layout: uint32; scene_state_world_id: immutable explicit ID
rocketbox_group,start,frames: bounded contiguous global offsets
persistent_table_object_id:'table-01'; persistent_carton_object_id:'carton-01'
table_anchor_m:[0.2650198128914565,0,0.7644494228787088]
carton_rest_anchor_m:[0.06584912786516153,0.7767106722781135,0.5721773052808249]
carton_rest_quaternion:[0,-0.8919915111242068,0,0.4520521475254309]
```
`window.setup(q)` validates exact literal source route and performs all 182 non-raster native checks before any draw. It creates one world, one actor and fixed table/carton objects once; source state changes never cause per-caption setup resets. Same `chainIdentity(q)` reuses the world, while changed context explicitly disposes the old one. `window.advanceWavePickupChain(n)` restores full deterministic cached exact native state, verifies world pose fingerprint + persistent mesh identity and object transform, returns state; `window.wavePickupChainAudit()` returns all native compact rows; `window.drawFrame(q,i,offset)` only rasterizes authorized exact absolute clock, with deterministic per-frame camera and no source stage resetting. Physical root/heading measured from actual calibrated world pelvis, not model offsets.

### Stage and ownership schedule
- f0..85: exact authored M01 full wave (source f0..85). Table with carton visible from first shot; actor remains near standing origin. Carton owner table, no movement.
- f86..145: two true foot placements, source-anchored transition f1..60; no 86.6° joint teleport or wide-stance shoe jump. First left swing, then right swing; other sole physically planted via exact ground ray. Exact endpoint IK pole interpolation avoids knee flip, preserves thigh/shin length and foot/ toe orientation. Original exact grip/upper-body pickup donor not changed. Table/carton persist.
- f146..181: preserved narrow authored pickup (source output f1..36; original KinemIQ source f/2). Exact bridge f60 equals pickup f0 at all world joint transforms. At absolute f161/source output16 the same carton is actually supported by table AND opposing thumb/index grip, owner moves to actor-qualified left-hand without position/rotation snap. f162..181 hand sole owner, rigid grip local pose invariant and actual opposing contacts every tick. No release or disposal allowed.

### Reusable scene-state/prop contract pattern (not generic approval)
- Immutable source actor ID/model hash, explicit world ID, action stages and absolute clock; source animations additionally pinned by ordered motion recipe identity. All clips evaluated on one actor, no reload. Transition to incompatible pose requires explicit measured physical stage and actual ground/IK/collision/seam evidence.
- Every object gets persistent ID + actual content-derived geometry SHA. Static table immutable anchor/yaw + four actual grounded leg rays. Dynamic carton actual world pos/quat, support gap, owner/support list, event, opposing finger counts, grip-local pos/quat and hard collisions. Geometry hash excludes dynamic world transform; no replacing the mesh. Actor-qualified grip ID `<actorId>:left-hand` and `table-01` support under the stable world.
- Acquisition is an explicit contact event after prior support introduction: before event, object rest pose and owner unchanged; event at exact frame with both supported and contact thresholds; after event, rigid local transform + contact proof + continuity bounds. A future release, second pickup, different object, motion force, slopes or hands needs separate reviewed source adapter; generic validator must fail closed, never accept just a declared owner or caption.
- Native setup caches measured states and source poses; seek replays exact actor/prop state independent of frame order. Current raster evidence confirms camera/visibility only for this exact narrow scene. Public shards can use compact normalized actual evidence; no full new video render requested.

## Evidence
See `native_draft_records.json.gz` (actual compact native states, no raster) and `native_grasp_evidence.json` normalized receipt generated by `normalize_grasp.py` against existing root `native_grasp_track.py`. Previous research full raw actual 182-state `../combined_records.json.gz` retains sole mesh points and bit-identical source seam endpoints; `../analyze_combined.py` metrics. Revised camera `../camera_revised_records.json.gz` covers all 182 projection checks. Exactly 12 baseline real rendered views in `../proof/`, 3 corrected camera actual views in `../proof_revised/` (total15). Baseline carton was edge-on, path improved to initial −30° then gradual camera arc; 3 revised views show recognizable carton before action, two-foot stance reposition, then held same carton. No changed pose, model, object, fixture or terrain between them. Old wide pickup stance/self-shadow noted; only literal slim carton example, not general high-end action simulation.
