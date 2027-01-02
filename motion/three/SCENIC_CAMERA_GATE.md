# Scenic camera geometry preflight (dormant)
The forest trial proved a collision-free 13m elevated camera could still be
occluded by a 20–26m canopy. Camera clearance alone does not prove the
intended distant scene is visible. This original source-only diagnostic
casts a bounded 5–15 by 5–15 grid of actual Three.js camera rays, central
coverage included, against actual evaluated physical mesh geometry. Nearby
first-hit coverage and visible distant target coverage must both pass;
sky/misses and unrelated foreground do not count as distant terrain.

Call `measureScenicFraming(THREE,{scene,camera,physicalRoots,distantTargets})`
with the complete visible physical roots from the actual evaluated scene
and explicit terrain/landmark targets under those roots. The caller MUST
include all physical occluders, update the actual evaluated time/pose/LOD,
and exclude only demonstrably nonphysical sky. Conservative mesh raycasts
treat alpha-card foliage as occluding (possible false HOLD); actual shader
depth, animation deformation and pixel composition still require separate
native visual validation. `requireScenicSequence` evaluates 1–15 sampled
camera frames, and holds the sequence on any failed geometry sample.
No new scene creation, automatic camera substitution, license/asset approval,
render, or route authorization. The returned `renderAuthorized:false` is
intentional even when the geometry preflight passes.

Default near threshold 5m, far target at least 35m; maximum foreground
coverage 25% overall and 20% central; minimum distant target coverage 22%
overall and 20% central. These are conservative illustrative defaults, not
a universal cinematic rule; the native route must define/verify its own
measured purpose-specific bounds. Existing forest ground-preview-only guard
remains authoritative; there is no elevated/scenic route enablement.

Tests exercise Seven actual Three.js mesh/ray cases: distant target, central
occlusion without camera contact, boundary foreground, open sky not counted,
instanced mesh with changed world transform, sequence hold and invalid
camera/targets. No new output rasters or external sources.
Run `node --test scenic_camera_gate.test.mjs` after provisioning existing
exact Three.js 0.187.0 closure (optional `NEXUS_THREE_MODULE` for isolated
test dependency location).
