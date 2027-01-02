# Persistent native scene track (candidate proof, not general story release)

A shared-world candidate uses one initial scene and one physical object graph,
one source actor, immutable static source geometry and an absolute world
clock across action/caption beats. The native actor/world route owns actual
rig, IK, collision, geometry, pad compression and ground support evidence.
The independent `native_scene_track.py` gate checks normalized actual world
state across every original tick, including absolute **world pelvis** position
and heading (not a clip-local model origin/yaw that may legitimately rebase),
one actor and source hashes, all declared static prop lifetimes/anchors,
actual grounded support and stable geometry fingerprints. Introduction masks
must be measured at the original planned frame; object disappearance or
instantaneous actor teleportation cannot be passed by a valid plan alone.

The code-owned candidate has one chair from tick 0, one M01 actor and six
fixed source action beats (392 original 30Hz ticks). It is held outside
generic production story routing. The representative local sample schedule
has 15 actual frames, covering both sides of source seams, corrected swing
foot and seat contact. Public smoke creates **two corrected cushion-contact** native rasters (378 and 391; final frame is re-tested because the deeper triangle gate found an issue in the earlier baseline)
on the same original clock, validates all state rows, and independently
audits the evidence. Neither constructs a video or uploads user narration.

```sh
python motion/three/representative_native_chair_chain.py import-local \
  /authorized/local/native-proof /new/local/audit-folder /new/local/receipt.json
python motion/three/representative_native_chair_chain.py render \
  /new/local/public-smoke-folder --mode smoke
```

A validated receipt is specific to the code-owned synthetic scene. Static
object identity/persistence is reusable; dynamic object movement/contact,
other actors, other source transitions and general multi-scene stories
require reviewed route-specific adapters and actual native evidence. No
arbitrary input's claimed "passed" flag releases the planned scene ledger.

The original local image evidence predates the deeper seat-triangle gate and
is kept as a visual baseline; `audit-revision` requires immutable source,
actor, world, hard geometry, camera/pose and contact state across the
physical cushion-only revision. It never re-labels baseline JPEGs as revised.
