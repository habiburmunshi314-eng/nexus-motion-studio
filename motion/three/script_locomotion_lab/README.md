# Dormant source-speed script locomotion proposal

Original script, cast reservation and compiled intent remain immutable. An
explicit opt-in separate walk-only proposal adjusts unspecified displacement
to the pinned source nominal speed, re-compiles exact world/action clock,
keeps captions and camera unchanged; source-native appearance acceptance stays
explicit. The script parser rejects explicit distance or speed; proposal also
holds idle and turn. It does not fit actual animation speed, change source
stride, retarget, reroute, or render. Use the Python validator before handing
any proposal to the geometry gate; a JS geometry result alone is not a
cryptographically verified original script or character identity receipt.

For the two 60-tick test walks, original root end 4.6m vs separate proposal
4.048m at 1.012m/s. Actor identity, captions, original/future clock and
world remain unchanged; the gate rejects same-speed reversed heading too.
Root's new integration test generates the *actual script-specified* 9-tile
terrain, seed2317164661, ±2600m far range, 48,672 triangles, 122 root
boundary samples on actual triangles. Earlier static test meshes also remain.
This is not a full woodland/character scene, actual pose, sole contact,
collision with ungenerated scenery, or camera quality. Actual character
animation speed from every source tick remains unverified for arbitrary world.
Existing Ara grounded cast is incompatible with reserved Rocketbox source;
Rocketbox native walk has fixed flat world/origin, not arbitrary script terrain.
Both are held. No new assets downloaded. No live route authorized.

Source-only lab tests (7 Python, 4 Node):

```
P="$PWD/motion/three/script_locomotion_lab"
PYTHONPATH="$PWD/motion:$P" python -m unittest discover -s "$P" -p 'test_*.py' -v
PYTHONPATH="$PWD/motion:$P" node --test "$P/script_walk_speed_path.test.mjs"
```

Requires existing pinned Three 0.187 dependency; optional `NEXUS_THREE_MODULE`
points to the identical module in an isolated test environment. Source sha256
closure in source_contract.json. Existing source and asset licenses unchanged.
