# Ridge forest geometry — rooted canopy PASS, coverage/visual HOLD

Exact new sunridge terrain seed 2559739818, actual 260m relief and 85m crest
drop, not a mutation of Verdant or its old forest. Source from existing
reviewed ProcThreeTree MIT cd8dfc89f6025c0b14b83dc206132b7f8542a41c,
LICENSE SHA256 cfcd38f2533f467fdcd028305579fedf89aef84331efe7a14b43246377a395b9,
model.js SHA256 25ae3038705291c5f20fc2559df5d4df8768436914e1b9aa26cf73e37ff2a372.
Existing Apache-2.0 Poisson sampler and notices unchanged; no new binary asset.

The ridge habitat is selected before camera or scatter. The first attempted
52m exposure radius created an excessively wide clearing, only five native
trees and zero local crown envelope; preserved as HOLD. Recalibrated to the
actual summit shoulder (24m radius and height within 2m of crest), wind-stunted
native ecotone, no tree placement after seeing camera rays. Second attempt
22 native trees, still on HOLD. Third bound selects slender native palm on
stable sloping habitat, seeded finer 6.25m placement; same unchanged terrain
and root/slope/shadow/triangle limits. No removal based on camera or source
actor; no fake path, no forced final render.

**Actual third source geometry:** 660 near candidates, 47 native trees
(9 hero/38 mid), 5,515 actual source-derived angular crown+trunk proxies
(613 near/1806 midfar/3096 far), 586,018 combined indexed triangles,
55,242 shadow triangles, 62,842 root probes, 170 independent downward rays
(max 1.57e-13m terrain mismatch), zero proxy floating root, all 660 local
candidates accounted as actual native or near proxy. Fewer root rejects were
achieved by ecology and source footprint, not looser root clearance. These
are native tree meshes and stylized aggregate distant proxy geometry, not
premium forest visual output. Whole local crown envelope .2966, habitable
.5416, both below **.83**, so cover HOLD (circular canopy estimate, not alpha
leaf area). Do not equate it with full grass or actual foliage coverage.

12 previous terrain-only candidate camera positions were checked with actual
unchanged rooted trees; all 300 rays, 524 exact transformed source triangle
candidates and 5 original instancing parity checks. Eight candidates clear
prior far100 >= .15 and far350 >= .05 thresholds; best .32 and max depth
1000.68m. Sky excluded, CPU source triangles conservatively opaque.
Immutable forest digest bcc7a804ab9a11aed0f87913350827c2f1ba8e52120dbbfe7df3b2116ffea3a0.
No actual actor sight or production render because F08 gait HOLD; no materials,
grass or visual approval. Next develop ground-layer detail, then compatible
source cast and actual camera before a small representative render.

Run `node motion/three/ridge_overlook_lab/forest_probe.mjs` with exact existing
Three r187 and ProcThreeTree provision; the two historical source versions
and their failure logs are retained as inert text evidence, no activation.
