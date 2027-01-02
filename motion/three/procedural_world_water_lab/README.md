# Dormant script local-stream actual geometry

Original lab-only extension of `procedural_world_terrain_lab` for an explicit
`beside a stream` script world. Constructs a dry deterministic precursor as
an input only, then carves the actual indexed meshes using original seed and
local extent and attaches an actual water surface; final binding includes
water, not a silent dry substitute. No copied external code/models/media.
Only 36–180m local reach in woodland/tropical forest/grassland, no props.
Pond, mountain hydrology, waterless or unguarded calls fail closed.

The water channel's seeded side, irregular center, width relative to mesh
sample spacing, measured actual terrain base and bank/bed envelope determine
actual rendered terrain positions. Original indices/UV and far geometry are
unchanged, no overlap at shared tile edges, normals share exact world-space
values after carve. The local water exits both local-world boundaries; far
hydrological network/source/outlet is **not verified** and must not be assumed
for a full scene. Water surface is an actual 0.8% downhill grade toward -Z,
not a fluid simulation or a claim of animated water motion. Debug materials
only. `renderAuthorized:false`, `fluidMotionVerified:false` and
`visualVerified:false` always. Full terrain topology source and root gate
remain untouched, no production route.

Four tests, actual Three0.187 and script compiler. Script-derived seed715911757
100m reach, 6.111m water width, 576 real water triangles, 941 independent
water vertex/triangle-center to actual terrain depth probes (.6999999–.7000001m),
50 actual bank probes (min .13714m above water), 813 modified terrain vertices,
zero shared-edge position/normal difference, actual water fall .800000012m.
122 root boundary samples passed beside stream; intentionally crossing water
is rejected. Three sizes of distinct seeded streams, repeatable native mesh
bytes, original X/Z/index/UV and distant geometry preserved; real bank/bed
and monotonic water-surface triangle geometry tested, not raster or velocity.

Run `node --test motion/three/procedural_world_water_lab/stream.test.mjs`
from root using pinned Three 0.187 (optional `NEXUS_THREE_MODULE` env for
isolated identical vendor module). Existing compiler, source terrain and
native root guard exact dependency closure below. No new assets.
- `91381fa6780884699e939a3df80bf11704541b8828dff7444b2c91456f451098  motion/three/procedural_world_terrain_lab/terrain.mjs`
- `f2a0640988555dfd3f333d8fe4644c668c47b48e26e9bbce9db1c075b34c36ef  motion/three/script_native_path_lab/path_gate.mjs`
- `342a9f97652aaf3663b81550a378693c83df6649deefc2c6b7eabee9ac05b2c7  motion/three/script_to_scene_intent.py`
- `4f5f2dbd33aad3e60d0a38ee371a2210fb615a248dd80797bae1aa75b9bc3f55  motion/three/vendor/package-lock.json`
