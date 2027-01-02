# Fixed synthetic representative native original-clock proof

This is a separate opt-in public **lab** workflow, not the full-video route:
`.github/workflows/nexus-native-representative-walk-proof.yml`. The proof has
no workflow input, no user narration, no dynamic URL or asset selection, and
does not change the existing worker/default planner/renderer. Only the fixed
generic English synthetic clause is accepted, from source code.

## What happens

1. Build the exact existing full plan for the fixed woodland walking clause.
   The current planner yields 151 frames at 30 FPS, two unchanged caption shots
   of 75 and 76 frames, one actor / one exact authored walking world. The
   existing original-clock scheduler selects **12 native visual samples**:
   0, 9, 18, 27, 37, 55, 74, 75, 93, 112, 131, 150. Both sides of the
   caption/camera boundary are included.
2. Provision only the existing audited dependencies, actual Rocketbox source
   actor/animation and clearing assets via the current preparation scripts;
   no new model, API, or licensing assumption is introduced.
3. Use one browser and the existing `rocketbox_walk.html` native page.
   Advance the **actual authored contact-median gait** at every original fixed
   tick (0 through 150) via its existing native `advanceRocketboxWalk` method.
   Only at the 12 scheduled clocks call the real `drawFrame`, using the
   original shot and its original local frame/world offset. No smoke-plan
   shortening and no 151-frame raster loop. Save the original 1080x1920 JPEGs
   and actual native compact rows. Record non-raster tick evidence separately.
4. Existing walking setup, source rig/model/animation pins, native contact
   bounds, per-frame camera/actor evidence, fixed-tick continuity, and
   cumulative actual slip/drift audit must pass. A sampled pose must equal the
   actual replayed native pose at that tick.
5. Upload the exact full plan, schedule, 12 native JPEGs, sampled-row
   manifest, and non-raster tick log. A distinct lightweight audit job
   downloads these artifacts and independently rebuilds the plan/clock,
   verifies source world, source model and animation, all tick IDs, exact
   sample IDs and original clock, native row/contact audit, and hashes and
   dimensions of all twelve distinct JPEGs. Missing/extra/mismatched/duplicate
   images, rows or ticks fail closed.

There is **no MP4**, no ffmpeg concat, no sound, and no claim that sparse
frames prove a whole video's visual continuity or every physical system.
The 151 tick rows concern the existing fixed synthetic flat-trail authored
gait and its bounded real contact correction only. Other action/route proofs
need their own verified native adapter; do not reuse this result for slopes,
running, arbitrary scenes, historical people, or unsupported physical actions.

## Local source-only checks

```sh
cd motion
python -m unittest discover -s tests -p 'test_representative_native_walk.py'
python three/representative_native_walk.py plan output/representative-input
```

The test suite checks exact original plan and schedule, existing **actual**
prior walk fixture native contact and row validators, malformed/tampered tick
and world, dimension/blank-image gate, and mocked adapter wiring proving exactly
12 draw calls versus all 151 original tick calls. The mocked receipt tests
exercise artifact count/hash/clock/duplicate rejection; neither mock produces
or claims a real native proof raster. The public workflow must run and the
actual artifact/audit must be inspected before claiming new rendered proof.

Only after the existing audited renderer dependencies are provisioned:
```sh
python three/representative_native_walk.py render output/representative-input output/representative-proof
python three/representative_native_walk.py audit output/representative-proof output/representative-audit.json
```
