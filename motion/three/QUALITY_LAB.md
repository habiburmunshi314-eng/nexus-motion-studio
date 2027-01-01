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
