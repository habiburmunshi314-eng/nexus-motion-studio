# Dormant actual terrain from script world

This original geometry component consumes a validated compiled script-world
record, reuses the existing seeded NEXUS landscape noise, and generates actual
indexed terrain in nine non-overlapping tiles from the declared local extent,
seed, biome, requested relief and distant distance. Unlike a fixed scene or
painted backdrop, all eight far headings are real mesh. It supports dry
forest, tropical forest, mountains and grassland terrain **only**; explicit
water and static props fail closed until their actual source generators bind.
A biome does not imply appropriate vegetation, textures or historical era.
No character/crowd, camera, texture quality or production render is approved.

Local tile has 72×72 cells; two outer axis bands 42 cells each grow sublinearly
from local boundary to ± declared distance. Every tile uses the same seeded
height field normalized to requested relief and same world-coordinate normals
and UV metres. Exact Float32 seam position/normal equality checked. The shared
material is intentionally a debug color; actual realistic ground is separate.
Return `visualVerified:false` and `renderAuthorized:false` always.

Example (explicit lab only): `buildTerrainWorld(THREE, compiled.worlds[id],
{labOnly:true})`, then the returned `binding` can be passed to existing actual
root gate. Scene attachments or rendering are not included.

Tests run against pinned Three.js 0.187, existing validated script compiler,
and `script_native_path_lab/path_gate.mjs`: exactly 4 tests. Five different
script worlds produced 48,672 actual triangles each, 5 distinct repeatable
geometry digests, requested vs actual relief 22/36/160/12/22m exact, 122 actual
root boundary samples each (610 total), maximum measured footprint slope
.023312. A vast mountain script actual distance ±5200m, 240m relief, zero
actual shared-edge position and normal errors, independent 8-heading and 6
seam ray checks with no missing intersection or mismatched duplicate height.
No world/scene raster generated. These are terrain and root geometry probes,
not an actual character gait or scene quality guarantee. Do not route into
production or infer arbitrary text-to-video coverage from this data test.

Run `node --test motion/three/procedural_world_terrain_lab/terrain.test.mjs`
from root with the existing pinned dependency installed. The optional
`NEXUS_THREE_MODULE` points to that identical module in an isolated test env.

Existing source closure reviewed at lab `b871f803b652e28a1838264343cc406d8d8bc3a4` (SHA-256):
- `landscape.mjs` 8b63d1dc7684d066da85f4adf5a176991c839f3ff911e7c9287ab01fc5688118
- `script_native_path_lab/path_gate.mjs` f2a0640988555dfd3f333d8fe4644c668c47b48e26e9bbce9db1c075b34c36ef
- `script_to_scene_intent.py` 342a9f97652aaf3663b81550a378693c83df6649deefc2c6b7eabee9ac05b2c7
- `procedural_scene_intent.py` 442bb720d6ec3485c25ba960e629e6aee914c5e4ac06f52ac05ed33704102504
- `vendor/package-lock.json` 4f5f2dbd33aad3e60d0a38ee371a2210fb615a248dd80797bae1aa75b9bc3f55 (existing Three.js MIT 0.187.0).
No external code/models/assets imported. Existing source notices remain unchanged.
