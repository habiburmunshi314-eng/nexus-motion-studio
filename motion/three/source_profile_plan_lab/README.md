# Source-aware native profile planning (opt-in lab)

This separate planning schema chooses the actual pinned rig identity before
locking a new profile, rather than pretending generated hair, height, or body
attributes equal an unrelated source model. It is **not** a renderer or a
replacement for the existing v1 compiler. Source-tested walk poses are evidence
of the source rig in their original worlds, not proof of gait in a new world.

Use `plan_new_scripts(items, root, source_native_opt_in=True)` with explicit
actor constraints: sex any/male/female, age_category adult, wardrobe_scope
modern_neutral, optional exact source_asset. Actor IDs derive from the existing
strict parser. Unsupported appearance, eras, non-walking actions, water, dusk
and other unsupported text fail closed. Roman gendered walk verbs constrain
source compatibility; actor names do not. Existing parser world/layout, original
caption, ticks, action intervals and camera intent are preserved exactly.
Each cast track references the canonical hash of the immutable chosen actual
model profile, including exact model/animation/notice and pose-receipt pins.
The old generated design is not mapped onto an actual face or wardrobe.

The public lab planning function reserves the four existing proof identities,
not a perpetual prohibition on using a model in unrelated future projects.
This proof batch is currently exhausted: four verified walk models are already
reserved; F08 has no verified actual walk. No live fifth allocation or real
render is authorized. A distinct future batch will need an explicitly
specified ledger and verified source membership, not silent reset/reuse.
The complete journal is replayed against the protected snapshot and separately
supplied expected SHA256. Test-only empty-reservation allocations never enter the
live API. A historical crowd/merchant source and scenic premium quality still
need separate native evidence.

Verification from repository root:
```sh
PYTHONPATH=motion python -m unittest discover -s motion/three/source_profile_plan_lab -v
PYTHONPATH=motion python -m unittest discover -s motion/tests -p 'test_script_to_scene_intent.py' -v
PYTHONPATH=motion python -m unittest discover -s motion/tests -p 'test_procedural_scene_intent.py' -v
```
8 new source/identity/ledger tests + 8 parser + 28 compiler passed.
No new render, new workflow, main branch edits, or source downloads.
