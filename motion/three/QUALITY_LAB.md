# NEXUS quality lab (not main)
This optional renderer consumes the existing story planner's output and
produces a native 1080×1920 30fps H.264 MP4 with Hinglish captions and generated
SFX only. The existing main workflow is untouched.

The current renderer intentionally supports only dry daytime/twilight
forest or mountain scenes, and refuses unsupported settings/actions or crowds.
It uses the existing deterministic story-specific actor profile and location
seed, so a camera change does not regenerate the identity or world. 3D terrain,
trees, grass, moving character, animated wind, shadows and rocks are rendered
directly rather than as a flat background plate. Equipment and environment
classes beyond these have not yet passed.

The actor's gait is a medium/wide-shot procedural visualization, not the separate
terrain IK controller; faces, hair, shoes, sufficiently natural tree silhouettes,
lighting and forest density still need improvement before production promotion.
Crowd and independent terrain locomotion adapters have separate component proofs
and are not yet selected by this lab renderer.

See surface_provenance.json and THIRD_PARTY_NOTICES.md for provenance.
The proof workflow is public, branch-only and deliberately runs two unrelated
stories. quality_manifest.json records shot identity, scene keys, frames,
duration, runtime and pixel motion. The proof remains lab-only even if tests pass.

## Public native proof (2027-01-02)

Run 53215363306, commit 13929a82cf750c41200f4a6a229acc1d4e552d81, both
jobs completed. Independently downloaded artifact SHA-256 verified, decoded all
150 + 139 frames, native 1080x1920 H.264 30 fps, SFX-only AAC matching duration,
different actor IDs across stories, constant within each story. Render cost
~1750s for ~5s footage per job. Contact sheets show stylized trees, walking and
grass, not photoreal cinema, so neither speed nor quality is production-approved.
The later 25.1% triangle reduction grass-tile benchmark retained identical pixels
at 540x960; it was not part of that exact run.

The independent human proof workflow evaluates actual generated, fully clothed
adult rigs with an immutable per-script profile, no external animation clips,
and real terrain locomotion. It does not alter the main renderer or imply
production approval. Inspect warnings, contact measurements, clothing and facial
quality from the output before any renderer integration.

The first public human proof 53221298817 created all five medium-detail clothed
GLBs from exact pinned CC0 data. Its gait gate correctly rejected the five
source ToeBase pivots (0.069–0.075 x leg length). The artifact's exact five
GLBs were reused locally; toe pivots were calibrated toward the existing
Toe_End, preserving tip position and rest skinned vertices (max change
<0.0000001 m), with no controller warnings. Five walkers each moved 3.18–3.38 m
and produced five footstep events in 90 fixed 30fps simulation frames.
Actual sampled planted-shoe mesh minimum terrain gap measured -0.0089 to
+0.0021 m. Medium detail still does not constitute photoreal close-up quality;
the next proof varies hair and facial morphs, warms from bind pose and
checks direct mesh ground contact. This is lab-only.

Frame sharding keeps original frame and camera interpolation ranges and
per-world offsets; joining verifies the plan hash, exact frame range, stream
size, frame rate, complete decode and one continuous generated SFX track.
A synthetic 12-frame native H.264 test exposed B-frame concat metadata drift;
the corrected no-B-frame encoding and 30000 time base now passes exact 30fps
mux tests, pending actual native scene shard validation.

Night Street MIT procedural city source was rendered at six actual 540x960
camera stations, then two different layout seeds at four sampled walker
positions over 3 virtual seconds. Both sampled trajectories moved ~4.05 m
without reported collision and about 63% of pixels changed by >12 by the final
sample; 22.3% differed at the same initial camera across the two seeds.
The fixed-step film adapter is for a modern quiet street at golden hour only.
There are no walking characters or moving cars in this candidate; street and
car placements remain fixed while building/prop variation changes with seed.
The source audio is disabled prior to mounting the renderer.

The exact city film adapter also produced six consecutive rendered frames
with clock 1/30 s per frame, seed preserved, accelerating from rest to 1.029 m/s,
with zero browser errors and no reported collisions. This proves the narrow
POV component, not a complete actor/crowd/traffic city backend.
