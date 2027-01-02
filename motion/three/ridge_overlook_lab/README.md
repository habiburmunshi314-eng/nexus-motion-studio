# Terrain-first tropical ridge overlook (isolated lab)

A new explicit bounded caption grammar: “In a wide modern tropical ridge
overlook called sunridge, Eden walks forward for 2 seconds.” This separate
adapter retains the original caption, source identity hash, existing compiler
world, action clock, and camera intent. It supports only one actor/world and
up to three straight walking captions; no route or rendering is authorized.

Unlike the enclosing Verdant valley, this new world builds a broad exposed
ridge crest, sloping foreground valley and connected oblique far ridgelines
from the new world seed **before** forest scattering or camera selection.
It uses original NEXUS landscape noise and the existing 9-tile topology,
not imported stock, a painted backdrop or manipulated old trees. The existing
Verdant scene, actor profiles and all prior geometry receipts remain unchanged.

Actual geometry output: 48,672 indexed triangles, 25,281 vertices, 632 exact
shared seam vertices; 260m actual relief, crest-to-forward-valley 85.056m,
242 independent terrain-ray checks (max 2.28e-13m), 121 nominal root samples
with max slope .03556 and adjacent tick vertical movement .001361m.
The first hold was an incorrect global versus shot-local action clock at a cut;
its receipt is retained; corrected clock uses both shot and action start.
All 12 terrain-only camera candidates have 28–44% of upper grid rays on
terrain beyond 100m, including hits beyond 350m (max 1,332m). Sky not counted.
No character bounding-box, actual gait, native tree/crowd geometry, materials,
lighting, animation, raster or premium quality verified. Do not claim a finished
video. Next test habitat-based foliage and exact actual source walk before
10–15 representative real frames.

Run from repository root:
```sh
PYTHONPATH=motion python -m unittest discover -s motion/three/ridge_overlook_lab -v
node motion/three/ridge_overlook_lab/probe.mjs
```
Existing pinned Three.js r187 vendor dependency required. No new workflow.
