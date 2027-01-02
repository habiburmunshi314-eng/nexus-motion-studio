# Reusable scene-intent planning contract (lab only)

A shortcut for assembling new stories is a data-first intermediate
representation, rather than one executable template per narration. It is **not**
a proof of general script-to-3D automation or render quality. A planner can emit
explicit, bounded intent JSON; a future audited native adapter consumes it.
Currently the compiler returns a deterministic plan, not a render route, and
sets `render_authorized: false`.

## Audited upstream ideas (no imported code/assets)

Reviewed GitHub root trees, metadata and source documentation at these pins:

| Source | Exact reviewed revision | Useful approach / constraint |
|---|---|---|
| [Screenplay to Animatic](https://github.com/nishit47/Blender-Pre-vis-Pipeline---Screenplay-to-Animatic/tree/6d6de54a1d7143cf5487462d147bbef039de4837) | 6d6de54a1d7143cf5487462d147bbef039de4837 | Separate screenplay, scene description, location generation and camera passes. README requires external LLM credentials; no repo license identified in GitHub metadata or root. No import. |
| [StoryBlender](https://github.com/EngineeringAI-LAB/StoryBlender/tree/7b06d28b0409eb6aa2be4c27ac60b025127789e6) | 7b06d28b0409eb6aa2be4c27ac60b025127789e6 | Inter-shot identity and layout consistency, editable 3D storyboards. Its Blender manifest declares GPL-3.0-or-later. README requires reasoning/vision service and image/3D-model providers; local TRELLIS2 requires separate setup/GPU. No code imported and no model/provider used. |
| [3D-Labs](https://github.com/jsrikar12/3D-Labs/tree/2d059e2ecf8795eef98247fe5ac2e508d56662af) | 2d059e2ecf8795eef98247fe5ac2e508d56662af | Schema-first deterministic planning and composable graph, explicit motion schedule, separate native render proof. ATTRIBUTION.md expressly grants no additional source license. General composition is experimental. No code imported. |
| [AnimationStudio](https://github.com/gtrg55/animation_studio/tree/5b63441816224d913e655fbcd4575fbc6c9fea22) | 5b63441816224d913e655fbcd4575fbc6c9fea22 | Data-only generation endpoint, optional local/remote model provider, validation/repair pipeline. No repo license identified in GitHub metadata or root; no API used, no code imported. |

All implementation and tests in this patch are original. The above sources
are architecture references, not executable dependencies or licenses for
models, textures, recordings, or third-party assets.

## Existing source boundary

Reviewed NEXUS quality commit `973628e43181f5d79588c71b1a70b524fb28c773`:

- `plan_lab_job.py`: existing script planner creates route-bounded native
  shards. Do not bypass its validation or reinterpret these plans as those
  already-reviewed routes.
- `story_context.py`: small reviewed English/Roman-Hinglish grammar with
  tracked context; does not infer arbitrary actor identities or places.
- `scene_state_ledger.py`: explicit world/object/actor continuity obligations,
  separate from native evidence.
- `scene_recipe_clock.py`: typed, source-pinned clip compilation for reviewed
  action adapters; exact source metadata and actual samples remain mandatory.
- `script_preflight.py`: plan validation never implies a render passed.

The independent compiler is a possible upstream planning IR for future
procedural native generation. It intentionally does not modify these modules,
route registry, branding, workflow files, any existing script or production.

## Input contract

Use `compile_intent(spec)`, where spec is decoded plain JSON data. Unknown
fields are rejected. Format:

- `version`: `procedural-scene-intent-v1`; `story_id`: stable slug; `fps`: 30.
- `worlds`: stable IDs, 32-bit seed, biome (temperate/tropical forest,
  mountains, grassland), era, extent, distant-background radius, relief,
  vegetation cover in [0,1], water (none/stream/pond), sky, initial static
  objects with unique ID, kind, XZ anchor, yaw, and scale. These are desired
  parameters, not measured native scene geometry. All static props exist
  when their persistent world is initialized; a later shot cannot add props.
- `actors`: stable identity and independent deterministic design fields
  (style, body, height, age-band, palette, hair, face detail, seed).
  The design hashes are not native character mesh hashes.
- `shots`: world reference, explicit cut/continuous transition, caption
  (inert text, not executable), positive integer ticks, cast action timelines,
  camera (fixed/dolly, focal length, start/end/target position).
- Each action track covers the exact shot duration. Supported basic action
  intents: idle, walk, turn. Roots are XZ ground references; Y comes only
  from actual native terrain sampling. Walk heading and speed, turn speed,
  pose seam, persistent cast roster and camera seam are checked.
- World revisit resumes its planned clock and previous actor roots. Cross-world
  cut is not depicted or simulated travel. New cast appearances/disappearances
  within existing worlds, object interaction/movement, running/jumping, moving
  vehicle, autonomous crowd, arbitrary generated geometry and free-form
  language interpretation are held until a reviewed contract supports them.

`compile_batch(specs)` accepts up to five stories (unique story IDs, unique
cast designs across stories), but no tests claim their rendered faces differ.

## Proof bar before native merge/dispatch

The plan enumerates obligations rather than producing false proof. A separate
adapter must be explicitly source-pinned and validate actual geometry and asset
licenses, terrain and collision, prop persistence and exact actor rig/design
hashes, animation pose/feet, clarity and camera clearance. Then evaluate 10–15
representative frames including first/last, action seams and scene transitions.
The user requested short representative frame gates; full video quality,
motion timing and end-to-end automation remain separate checks.

Run the original synthetic multi-world and five-story batch component tests:

```sh
python -m unittest discover -s motion/tests -p 'test_procedural_scene_intent.py' -v
```

No network, external API, model, renderer, sub-process, background job or
third-party source is used by the compiler or its tests.

Current user scope is realistic actor design only; stylized/hand-painted input is held.
