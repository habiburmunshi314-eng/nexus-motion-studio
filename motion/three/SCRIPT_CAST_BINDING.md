# Script cast-to-source identity reservation (lab only)

Original data-only proposal for the existing script-to-intent adapter. Reads
the exact approved source pins and provenance; does not provision, animate,
change an actor profile, retarget, render or authorize a native route.

Reviewed current lab commit `e13d72089a0e80e9201b7d8d22aa6cbb06a52290`:

- `rocketbox_pins.json` Git blob `2748faae522ca99bd36d11c21fe0c935890efc9b`:
  five exact models, original MIT notice, converter commit and rig animation
  packages, approved pairs. Exact file SHA checked.
- `rocketbox_cast.mjs` blob `54262e63d27344dfc040a5e13428772ac328af24`:
  generic adult modern-neutral route, fixed source geometry/rig, not arbitrary
  hair/body/height/wardrobe fitting.
- The exact previously verified five-model native roster paragraph in
  `QUALITY_LAB.md` states 15 actual representative views, 10 pose/clip
  combinations, 1,345 mesh-ground ticks, support error <=9.36mm; this is
  previously recorded native evidence, not a new render. Paragraph hash
  pinned so unrelated future text additions do not invalidate it.
- `rocketbox_walk_provenance.json` blob `8191fe6b36a2e78121797023d0a895ba7abe9cc7`:
  exact F01/M01/M12 walk sources, previously measured 12 real frames and 543
  physics ticks on dry level daylight woodland. Door and cup provenance also
  checked. No generic walking source for F08/M04.
- `FEMALE_APPROACH_NATIVE_PROOF.md` describes the exact dormant 152-state F01
  approach/stop/left-turn fixture. No general turn/stop transition claim.
- Exact current `procedural_scene_intent.py` and `script_to_scene_intent.py`
  source closure is verified; the old `distinct_cast_batch.py` allocation
  contract remains unchanged.

The source licenses are Microsoft Rocketbox MIT upstream
`0943055db6ec570bcef9f2c8b41c9e5467c808f9` and Rocketbox-threejs
`f0203b991d1ec3267fd05284efdf3f16c5f256f5`, conversion release v0.3.1.
The exact existing notice files are verified and must accompany any future
asset use; no new assets or external code imported.

## What can and cannot be bound

The roster metadata proves source model ID/SHA, immutable rig, geometry
counts, adult sex classification, exact corresponding animation package,
existing modern-neutral wardrobe scope and license. It does **not** prove
the generated procedural actor's body type, height, age-band, palette, hair,
face detail, seed appearance or a historical outfit. Exact design matching is
therefore held: no implicit downgrade to the nearest model. Modern source
appearance reservation is possible only after a separate explicit
caller-approved identity-only acceptance. This does not rewrite the intent
design or make a false match claim. Any actor appearing in a nonmodern world
is held because the existing source wardrobe is modern-neutral.

The current script parser's names and Roman Hindi grammatical endings do not
establish visual sex. Supply a separately explicitly approved `sex` constraint
(male/female/any); never infer it from names or grammar. If any source
appearance detail is actually required, do not use identity-only acceptance.

```python
from three.script_to_scene_intent import script_to_intent
from three.script_cast_binding import propose_identity_batch, validate_identity_proposal

script = "In a wide modern woodland, Arin walks forward. Arin waits."
result = script_to_intent(script)
sid = result["intent"]["story_id"]
aid = result["intent"]["actors"][0]["id"]
batch = [{"script": script, "result": result}]
# Only after caller explicitly accepts source-native appearance as identity
# reservation. This is not approval to replace an exact design or render.
requests = {sid: {aid: {
    "appearance_policy": "source_native_identity_only",
    "sex": "any", "wardrobe": "modern_neutral"
}}}
proposal = propose_identity_batch(batch, requests)
assert validate_identity_proposal(batch, requests, proposal)
assert not proposal["render_authorized"]
```

To request strict authored appearance use `appearance_policy: exact_intent`;
the bridge holds because the exact source metadata is insufficient. Optional
explicit `source_asset` must be one of the five approved pins, consistent
with the independently supplied source sex constraint and reservation.

The complete batch (1–5 scripts, total <=5 distinct actor identities) is
validated before output; exact source constraints use finite deterministic
backtracking, not greedy recasting. Each actor's per-shot attachment carries
the same model and animation hashes, across every world revisit; source
hashes cannot repeat across stories (or distinct actors in one story).
Every script is recompiled and compared against the supplied unchanged
script-to-intent output; captions, profile/clock/pose tampering cannot
silently reserve a model. The validator reconstructs the entire allocation
and compares the exact proposal. Persist the accepted reservation as a whole.
For a later separate batch, pass explicit prior reservations as a list
of `{"source_asset": id, "model_sha256": exact_hash}` so they cannot be reused.
No implicit global reservation exists without the caller preserving its
ledger; do not recompute a previously accepted batch against a different
reservation pool.

## Native action readiness remains held

All proposal shots remain `native_route_authorized: false`. Even the three
compatible walk sources need a real terrain, source clock and path motion
binding; the script intent's planned 1.15m/s displacement/duration is not
the authored root-motion speed. The existing walk proof is dry, level,
daylight woodland only. Idle/stop cannot be substituted by talking, waving
or sitting. Left/right turn cannot be mapped to F01's fixed exact turn
fixture or copied to another model/world/clock. M04 and F08 can be reserved
as known identities but their proposed walk actions remain explicitly
missing-source held; do not use an identity-only reservation as a complete
action-compatible cast assignment. Actual native pose transition, grounded
soles, collision, camera clearance, and source/wardrobe fitting are still
separate obligations.

Native integration therefore remains blocked for general scripted historical
worlds and arbitrary generated cast appearances. The five positive synthetic
contexts verify distinct source identity reservation only after intentional
modern source-native acceptance. Negative tests prove strict design, historical
wardrobe, excess/mismatched source constraints, repeated assignment, stale
input and altered output are held. There is no fallback character.

Run tests (no downloads or renderer):

```sh
python -m unittest discover -s motion/tests -p 'test_script_cast_binding.py' -v
```
