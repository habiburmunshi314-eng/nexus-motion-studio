# Offline semantic route hints

Run from the repository root:
```sh
python motion/three/script_preflight.py local-script.txt --strict-subject-coverage --semantic-route-hints
```

The optional report doesn't change the current plan, its input, status, actor,
world, captions, execution, or defaults. It gives a bounded **review-only**
per-clause manifest from existing planner evidence. Clause indices and SHA-256
hashes identify the unchanged local text; original private captions aren't
duplicated into the diagnostic. Up to 32 clauses are inspected for hints; omitted
ones are counted. No code, assets, or URLs are selected from user prose.

- `existing_route_guard_admitted`: the current isolated clause resolves entirely
  to one non-generic route. Includes its existing independent source-contract
  quality of evidence, or explicitly labels a guard-only route. This does not
  imply exact reconstruction or prove the renderer's coverage of every word.
- `candidate_exact_existing_alias`: the reviewed English/Roman Hinglish alias
  guard proposes a route not already admitted by the literal plan. Re-runs the
  existing opt-in planner on the original text and checks the exact route and
  unchanged caption. For the explicit ferry/bus/windmill/fort grammar only,
  tests a static canonical example separately before suggesting it as
  **visual-prompt wording for review**, not a replacement for narration. It may
  simplify lighting to the existing verified daylight model.
- `held_known_subject_action`: the existing strict subject gate detects a
  known unsupported requirement. An unrelated generic or exact environment
  cannot clear this.
- `ambiguous_generic_or_mixed_plan`: local planning may succeed, but this is
  not evidence that specific objects/actions were rendered.
- `held_no_exact_route_hint`: no safe existing alias/route was identified.

When candidate aliases exist, a separate full-script opt-in diagnostic checks
the *original* story through the existing plan builder. Its result does not
repair the current plan or prove full-story meaning, visual quality, or
continuity beyond the existing plan guards. Any known subject requirements
remain held. Do not dispatch these advisory hints automatically.

## Repository research (ideas, not imported code)

The existing [registry source pins](registry_source_pins.json) record the
reviewed MIT source snapshots of vacancy/SceneGraphParser (clause entities and
relations), gizatt/spatial_scene_grammars (explicit constraints), and
pytransitions/transitions (guarded state transitions). These inform the
bounded-evidence / candidate / held separation, with no parser model installed.

New review: [ProcTHOR](https://github.com/allenai/procthor) (README Git blob
`8057764ec81f869f90b85a9da5a703fb80530927`, Apache-2.0 LICENSE blob
`4af27c71ca0190e281a54128a91d793fd643a943`) describes constrained generation
of interactive semantically plausible indoor scenes. [AI2-THOR](https://github.com/allenai/ai2thor)
(README blob `6149309e437c29d8b5fe5465783fdee9f964e7a2`, Apache-2.0 LICENSE
blob `97702f5c75eefa7ae9be02fb29093b840a7406c9`) separates environmental
interaction and manipulation capabilities. Useful idea: don't conflate
environment presence with action support; validate capability-specific
contracts before selecting a visual. No source, assets, runtime package or
trained model imported. Their actual scene data/assets are not licensed or
supported by this diagnostic simply because repository code is permissive.
