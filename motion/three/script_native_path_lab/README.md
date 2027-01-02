# Dormant actual geometry script path gate

Original lab-only source; no production renderer/route changes. A valid compiled
script plan can still walk into a chair, water, a steep slope or beyond rendered
terrain. This preflight binds every 30fps root boundary to real static Three.js
mesh triangles, keeps the returned world/actor clock through cuts and revisits,
and rejects rather than silently reroutes. It is **not** a character pose,
sole-contact, camera, quality, scene-generation or end-to-end video proof.

`verifyScriptGroundPaths(THREE, validatedCompiledIntent, worldBindings,
{labOnly:true})` requires exactly one world binding per compiled world. Each is
`{worldId,seed,terrain,props,obstacles,water}`. Terrain/water must be actual
static non-instanced non-skinned meshes; props are initial roster ID to actual
scene object; extra static scenery collision bounds are explicit. The caller
must supply validated compiler output and the actual complete scene geometry,
not a proxy or fabricated receipt. An exact world/seed and declared prop roster,
XZ placement and conservative support tolerance are checked before any path.
Water geometry must match the requested world. Nothing is spawned during shots.

Every root sample uses nine true raycasts across a 0.35m disc; slope limit 0.6,
vertical discontinuity maximum 0.10m/tick. Grounded root height comes directly
from mesh intersection, not analytic height. The swept XZ disc is conservatively
checked against actual transformed static mesh AABBs over the actor's planned
height; may hold near nonconvex or overhead details rather than claim collision
freedom. For a script with no actor no actor samples are claimed. Multi-actor,
dynamic prop, unverified skinned rig, foot-to-floor contact and camera clearance
remain separate work. World bindings are static for this preflight; do not
interpret their seed string as proof of source geometry or visual fidelity.
Returns `renderAuthorized:false` and `actualSoleOrRigVerified:false` always.

Exact existing source inputs reviewed at lab `98daf764acebfece4aabb97b86187a3e5181c714`:
- `script_to_scene_intent.py` Git blob `969a5fe218d6508d3e27188d41c6fc118c8cf20d`.
- `procedural_scene_intent.py` blob `b2c96c045d8a6e4d8b1dd0e7dd0e42c80883438d`.
- `tropical_valley.mjs` blob `952e2b04c01fa708907e48962e4ba63be95043f5`.
- `vendor/package-lock.json` blob `e65e6434c839262abf3ce1e3731647379951dcb8`;
  Three.js 0.187.0 existing MIT dependency, no new upstream code or assets.

Test from repo root (existing pinned vendor dependency must be installed):
`node --test motion/three/script_native_path_lab/path_gate.test.mjs`.
The six tests use actual indexed Three.js mesh raycasts and script compiler,
including six shots across two worlds, an actual initial prop attached through
world revisit, positive real heightfield surfaces and rejection of hidden
missing geometry, steep/hole terrain, real water and obstacle intersection,
changed prop anchor/support, multi-actor and wrong world. Five distinct script
seeds also use the existing tropical source field to generate actual local
triangulated test surfaces (no canopy or production scene imported/rendered).
These are new actual geometry probes, no preview/full video raster.
