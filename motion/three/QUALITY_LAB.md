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
