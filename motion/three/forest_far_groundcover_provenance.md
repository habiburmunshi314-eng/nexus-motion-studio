# Original far terrain ground mantle — dormant QA candidate
Base NEXUS commit 61e6fea3d3cd2a948261b05fafd05a5fb4aef515, exact Three.js 0.187.0 npm lock. No existing route changes. User's previous 891027 frame allocation not touched.

**Source audit, reference concepts only:** GroundsJS https://github.com/maxliebscher/groundsjs exact commit e15331abab63df9a1766f6d3fc99f84ce6c9c867, Apache-2.0, 2026 Max Liebscher; exact official LICENSE and NOTICE accompanying this module. Source src/surfaces/base.js plantCover uses world-coordinate cover field and derivative-aware procedural detail; src/moss-colonies.js defines seeded irregular overlapping colonies; src/surfaces/leaf-mud.js uses trail-margin substrate masks; src/moss-bed.js slope/moisture beds. New implementation is original code, no copied shader/source textures or binaries. GroundsJS LICENSE-MEDIA.md says demo film/pictures CC BY 4.0; these, songs, media, font and texture binaries excluded. Existing NEXUS far_material.mjs already cites MIT THREE.Terrain slope/elevation ideas; current component not duplicating that mapper or importing a pre-authored scene. Reference THREE.Terrain exact HEAD 74296e0dd8ed402de1d4bddac608bee992a53881; no new source used. GrassSystemThreeJS exact HEAD b236b2a38d9f35daa2ddc7b0152544b10e635d0c candidate only; external moss textures/source not imported or license assumed.

## Mechanics
World-stable runtime-generated 192/256px RGBA data field uses actual triangulated terrain height and slope, logical world seed, canonical root anchors (not visible subset), procedural clustered vegetation tint, protected real trail/water masks and altitude. Fades cover on steep exposed rock, no added geometry/displacement/colliders; cannot claim full dense forest canopy. Applies shader-only original PBR material clone to actual far terrain not near walk meshes. Per-pixel derivative fade on microtexture so detail decays before aliasing. Existing material map/normal/roughness and lighting retained. Extra one map lookup and bounded procedural noise; zero new scene geometry/draws. Explicit mode=far-groundcover-lab-preview only. No automatic fog or renderer route changes. Pure farFogPlan computes candidate atmosphere from physical FogExp2 transmittance, not a visual approval.

## Geometry/performance preflight
Two distinct seed terrain grids (724185 and 517992) using native Three indexed terrain and existing landscapeField, actual terrainGridHeight queries, deterministic generated fields and changed seed divergence. 192×192 RGBA = 147456B, 36864/36864 actual valid samples per seed; build 311/367ms. Low slope coverage 84.00% /83.52%; moderate 68.71% /70.14%; steep 9.30% /13.09%; woodland vs open 81.12%/73.46% and 82.38%/75.81%; trail/water zero in both. Geometry/index positions and actual raycast heights unchanged; exactly 0 added draws and triangles. Shader source insertion and material cleanup test pass (actual renderer shader compilation still needed). Pure atmosphere gate: at 250m existing .004 fog transmittance .368, candidate .0021756 transmission .744; at 400m .077→.469, retaining distant haze. Ground-cover metrics are map weights, NOT raster canopy coverage or premium quality claim. Source test 3/3 pass. Source-only opt-in candidate, not production approved prior to matched visual/runtime proof.

## New-seed actual native proof (held for production)
Seed 724185, four paired 1080x1920 native stills, same 660 canonical / 335
selected plants and actual matched camera poses, no geometry or draw-call
increase, no WebGL/shader error. Scenic camera preflight 14/49 distant
terrain rays, 5/9 central, zero near occlusion. Ground actual baseline
and candidate 1,273,204 triangles / 165 draws; scenic both 588,218 triangles /
83 draws. Shared CPU wall time ground 61.74s -> 45.54s and scenic 19.98s ->
16.90s (not a speed guarantee). Generated world field 65,536 valid indexed
terrain samples, 262,144 bytes, low-slope coverage87.13%, moderate65.29%,
steep4.27%, trail0. Actual paired scenic middle crop pale haze65.93% ->
19.54%, green19.78% ->70.06%. Independently inspected comparison: real
distant color/depth improvement; ground still stylized, smoother than
desired, sparse far canopy and chunky far impostors remain. Preserve
optional lab material helper only, not automatic scenic or production route.
No new imagery, maps or renderer integration in this patch.
