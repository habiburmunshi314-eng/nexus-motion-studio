# Conservative semantic aliases and read-only route metadata (lab only)

This adds an **explicitly opt-in**, offline, closed-vocabulary selector for
otherwise unmatched generic temperate mountain waterfalls and civilian
fishing vessels in dry daylight. It is not a general LLM or a new renderer.
Canonical old routes and all other scripts remain on the original path.

- Exact aliases use the existing typed `Intent`/synonym functions in
  `scene_registry.py` (the previous Scene Registry's MIT-source idea audit is
  in `REGISTRY_INTEGRATION.md` and `registry_source_pins.json`).
- A newly admitted clause must have exactly one supported subject phrase,
  explicit matching place and daylight slots, no other requested action,
  no contradictory context, no inherited subject/weather, and no unknown
  words. The unchanged old sentence guard must pass on the original text
  plus canonical additions. Original caption/timing are never rewritten.
- Existing primary route precedence is checked first. Only the existing
  waterfall/ocean flags are set by the same planner logic. The exact existing
  final route guard, task and native shard verifier still run. If the alias
  is held, the legacy outcome is unchanged (including legacy errors).
- Default is OFF. Python lab API: `build(raw, semantic_synonyms=True)`.
  Optional workflow input: `semantic_synonyms: true`, or local environment
  `NEXUS_SEMANTIC_SYNONYMS=true`. This does not enable a new model download.

Examples accepted only when opted in:
- At daybreak a mountain water cascade flows.
- Savere pahaari ghati mein jharna behta hai.
- At dawn a fishing craft glides across a tranquil sea.
- Savere shaant samundar mein fishing boat aage badhti hai.

`registry_metadata.py` separately documents nine current existing capability
contracts (Steam rail, civilian turboprop, fictional historical market cloth,
scenic mist, distant fir, Rocketbox stationary/door, Rocketbox walk, city bus, and Schwarzschild illustration). It carries exact SHA-256s of the
inspected provenance manifests, local pages, preparer names, route/shard
bounds, and native verifier names. It is NOT automatic dispatch, cannot
synthesize new flags or proof, and uses the original route resolver when
asked to describe an existing plan. Mist/fir remain overlays rather than
primary routes. Manifest hashes refer to inspected source/provenance, not new
pixel evidence. A future feature may add its static descriptor and verified
callbacks instead of repeatedly editing every global router, but no existing
live route is refactored by this patch.

## Optional five-script Rocketbox batch

Separate module `distinct_cast_batch.py` performs exact offline source-ID
allocation BEFORE rendering. Use a mapping of 1–5 unique script IDs to
distinct actual generic Rocketbox scripts. It calls the real script planner,
builds each role's compatible model/clip intersection, checks the pinned
source IDs and SHAs, reserves scarce roles first, and backtracks instead of
greedily exhausting the one cup-capable model. Same actor profile, clips,
camera, captions, timing and world groups stay intact; the plan ID is
recomputed for the final source. If no full assignment exists, the whole
batch is held rather than silently recasting.

```python
from three.distinct_cast_batch import build_distinct_batch
# Execute from motion/ or with motion/ on PYTHONPATH.
batch=build_distinct_batch({
    'story-a':'In a dry forest in daylight, an adult man sips from a cup.',
    'story-b':'In a dry forest in daylight, an adult man waves.',
    # Up to five supported scripts.
},used_assets=())  # optional previously reserved actual source asset IDs
for story_id, row in batch.items():
    # row['plan'], row['tasks'], row['manifest'] are ordinary lab planner data.
    # row['cast'] reports source asset ID, SHA, actor ID and supported clips.
    pass
```

Two male drink scripts cannot be unique with the current roster: both require
Male_Adult_01. Similarly Female_Adult_01 is the only verified female drink
asset. Three male/two female scripts can succeed if clip constraints fit.
Mixed talk/wave/drink/door/walk stays the same source actor when the exact clips share a verified model. Walk has a separate version/guard; no stationary prop flags may appear on walking shots. Female walk currently requires F01; a different female cup+walk pair therefore cannot be distinct. Female door can use F08 while cup reserves F01. Male cup reserves M01 and walk can use M12. Independent jobs without
a shared allocation or prior-used ledger can still repeat models; this
module never claims otherwise. Non-Rocketbox actors, multiple unsupported
roles, unsupported gestures and unknown scripts are held. A full engine for
arbitrary story characters remains a separate future feature.

Optional source-only local CLI from motion/:

```sh
python -m three.distinct_cast_batch --input scripts.json --output new-planned-dir
```

Input is a bounded JSON object of one to five unique IDs to script text, not a shell command. The new directory appears only after a complete valid batch; each story has plan.json, shards.json and lab_plan_manifest.json, alongside a canonical SHA-256 cast_ledger.json binding source asset IDs, source SHAs and final plan IDs. Use --used-asset to reserve a prior actual source asset ID. Impossible inputs exit nonzero, no output is written, and an existing output is not overwritten.

No new native frames were generated in this batch. Ten new exact alias
examples (including comma after daylight cue), 21 rejected contexts, unchanged existing routes, a four-clause
real lab plan and complete shard timeline, nine metadata contracts, five
distinct real Rocketbox plans and constrained/impossible allocation cases
are covered by the new tests. Existing native frame proofs remain unchanged.
