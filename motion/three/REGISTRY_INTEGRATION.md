# Optional NEXUS scene-capability registry (source-only lab)

## What is included now

- `scene_registry.py`: original standard-library Python slot evidence, exact
  synonym alternatives, stable per-story single-lead reference, immutable route
  descriptors, exact source and proof pins, static local page/preparer whitelist,
  bounded shard chunks and transactional per-world evidence accumulator.
- `registry_examples.py`: **two optional wrappers** around the existing already
  verified generic daylight mountain waterfall and calm fishing vessel routes.
  Existing planner / route / renderer / join entry points are **not changed**.
- `registry_proofs/`: only proof indexes with SHA-256 and counts; no media, raw
  rendered outputs, user scripts beyond original tiny test inputs, API keys, or
  third-party source included.
- `registry_source_pins.json` and exact license notices: idea research only;
  no runtime dependencies or imported external source.

The candidate is deliberately conservative. It does not invent assets or infer
unverified real locations, actual historical people, crash/accident scenes,
multi-actor scenes, lip sync, crowd motion, or arbitrary scenes. Unknown, negated,
conflicting, multi-subject or incompatible clauses are held, not quietly replaced
with the wrong animation. An inherited pronoun context can explain a potential
continuation, but does not bypass the audited predicate or force a route. Actor
references are diagnostic only; existing `scene_identity` owns physical cast profiles.

## Proven test scope

Packaged `motion/tests/test_scene_registry.py`: eight suites, all pass.
12 separate original English/Roman-Hinglish contexts (4 legacy exact predicates
match NEXUS, 8 safely held), 4 new exact-synonym cases (old predicate misses,
canonical evidence appended, same route guard approves), 5 alias negative cases,
stable story refs, duplicate/invalid routes, source-hash validation, no arbitrary
URL/filename, bounded shard lengths, native collectors and previous-pose
checks, and tiny **synthetic** numeric contract/tamper fixtures.

Independent local audit additionally revalidated already-rendered waterfall public
frame 0 and two native frame samples 45/46 against 86 exact recorded ticks; ocean
native rows 60/61 match immutable pose digests and continuity. Their actual
proof artifact hashes are indexed, not copied. No new high-cost render or
remote write executed for this isolated module. The synonym alternatives are only
a candidate diagnostic until future route integration/opt-in smoke is approved.

## Minimal file-only integration today

Copy the files listed in the sibling integration-file manifest into their exact
relative paths. Run from repository root:

```sh
python -m unittest discover -s motion/tests -p 'test_scene_registry.py' -v
```

No existing runtime imports this new registry: installing the optional module
and tests therefore does not alter existing routing or production.

## Future one-time wiring (do not activate yet)

Once a new capability has 10–15 actual rendered representative samples, source
asset hash/license and native setup/frame/shard proof, write one route-specific
adapter with `RouteSpec`. Prefer **new code-owned route modules with static
registration**, not dynamically imported arbitrary plugin paths from narration.
Each adapter supplies:

- `matcher(text)`: existing/audited context predicate; `eligible(q)`: strict plan
  validator; `subject`, `location`, tested max world frames, shard size, exact
  route-specific tags, and static local page.
- exact immutable source + proof index SHA, fixed preparers,
  `check_setup(meta,q)`: deterministic world signature, `collect_native(q,f,res,meta)`:
  raw browser result -> normalized evidence, `check_frame(row,f,meta)`:
  validated per-frame pose, `previous_method` and `previous_pose(raw,meta)`,
  and `check_step(prev,cur)` for actual route physics continuity. A route
  without these hooks cannot register.

A future migration has four **single generic branches**, not one new set of
shared if/elif branches per feature:

1. In the lab planner's original clause loop, after extracting full unsplit
   narration and before caption splitting, consult only the registered
   **new-route** registry. `decision = REGISTRY.select(extract(sent, ...))`.
   If selected and compatible with the existing explicit scene tag and carried
   wet/weather state, apply `spec.patch(vehicle_group)` when constructing the
   shot(s), set `forced=spec.location` for `locations.arrange`, keep original
   caption text and frames unchanged. Keep the current core route logic for
   all already-live routes. Do not use an inferred subject/alias to rewrite
   captions. Revalidate final actor/location/light/weather with
   `spec.validate_plan(q)` after identity annotation; reject unsupported
   combinations. Explicit renderer proof controls each alias expansion.
2. Planning/scene-resolution adapter: `spec = REGISTRY.resolve_plan(q)`
   (or old resolver when absent). Route world key from `spec.world_key(q)`,
   including immutable source/proof digest; `spec.chunks(q,start)` gives the
   bounded matrix tasks. Check summed group/world frames <= `max_world_frames`
   before *any* rendering. Common tevy/asset preparation stays unchanged. A
   trusted dispatcher can run only registered literal preparer basenames as
   a Python argument list; **never** interpolate arbitrary script text or paths
   into shell or URL. Prefer route ID in public matrix, dispatch registry
   inside Python; pre-existing workflow needs no new line per feature.
3. Native renderer for registered routes uses `spec.native_page(q)` (only a
   local HTML page plus validated numeric seed) with the same existing browser
   transport. Validate `window.setup(q)` with `spec.check_setup`. For a later
   shard, use the **code-owned** validated method name from
   `spec.previous_method` and numeric previous frame to query the existing
   browser state. `spec.prior_digest` validates it. For each frame,
   `row = spec.native_row(q, offset+i, res, meta)` normalizes and verifies actual
   browser evidence; require the expected 1080×1920 image independently and
   preserve the existing encoder/audio/manifest contract. A native per-shard
   preflight must compare first normalized row against prior raw state as
   required by its adapter. The registry cannot replace an adapter's physical
   checks.
4. Shard validation: maintain one `WorldEvidence(spec,q)` per world; append
   normalized rows with exact start, previous pose, setup metadata and
   source/proof digest. Validate total with `finish(sum_planned_frames)`.
   Cross-shard setup, source pins, clock, every row, previous pose and
   route-specific transition are enforced. Preserve all existing plan ID,
   dimensions/FPS, audio and encoded MP4 decode verification. Legacy routes
   remain on existing code until separately migrated, tested and smoke-proved.

Do not substitute the two example adapters for the live routes simply because
this module test passed. First keep the module read-only/optional, then roll
one separately approved lab route through the generic branches with regression
tests and native public smoke. No user-facing routing changes in this batch.

## Exact source research and reuse judgment

All four exact repositories below are MIT; license and relevant source content
were verified against GitHub blob SHA-1, plus independent SHA-256, listed in
`registry_source_pins.json`. The adaptation is original Python, with ideas
rather than source copied. No source assets, externally generated art/audio,
datasets or copyrighted film scripts were used.

| Repository and exact commit | Inspected source | Useful idea / decision |
|---|---|---|
| [vacancy/SceneGraphParser](https://github.com/vacancy/SceneGraphParser/tree/1b3d5fcacbf6bae5d4f6dc2672c77027df0a733f) | `sng_parser/parser.py`, `sng_parser/backends/spacy_parser.py` | Registry backend, noun/modifier/relation evidence rather than first keyword. Reimplement limited bilingual slot evidence; no spaCy downloads/model. |
| [nnrj/threejson](https://github.com/nnrj/threejson/tree/ea4a3655f4fa943b2829bc8586a4f7c178c0ceac) | `core/capabilities/scenePreparationRegistry.js`, `core/handler/businessDomainRegistry.js` | Code-owned capability descriptors and load-scoped preparation; adapt immutable Python route/pin contract, no CDN/assets or JS package. |
| [gizatt/spatial_scene_grammars](https://github.com/gizatt/spatial_scene_grammars/tree/46d85219b116ce0abbb9d73306046518e124593f) | `spatial_scene_grammars/rules.py` | Declarative child rules/feasibility constraints; adopt explicit context and bounded route selection rather than heavyweight PyTorch/Pyro/Drake. |
| [pytransitions/transitions](https://github.com/pytransitions/transitions/tree/bd42b38f3627e6bca7274fb4d9af2e105f75da7c) | `transitions/core.py` | Check state guards before committing transition; adapt transactional world/shard evidence state, zero new dependency. |

Held after exact recursive tree audit: `drwiner/ScreenPy` at
`c51ed20b742c5a61511888fb52052cd515ffb41c` (README MIT claim but no LICENSE
blob at pin; copyrighted movie-script dataset not accessed), `jsrikar12/3D-Labs`
at `2d059e2ecf8795eef98247fe5ac2e508d56662af`, `tfxsoftware/Polytale` at
`fe2f3296c48594409384d88f9bc1973b3bd1b3b7` (both no exact license file).
No source or assets imported from any held repo.
