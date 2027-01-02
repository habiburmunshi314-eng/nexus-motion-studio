# Fixed native contextual story: original-clock proof

Separate opt-in public LAB workflow:
`.github/workflows/nexus-native-representative-context-proof.yml`. No inputs,
no arbitrary user script/asset/URL, no change to existing workflow, production
or default behavior. It uses the already implemented typed context option.

Fixed code-owned synthetic story:
"In a dry forest in daylight, an adult man walks along the trail. He waves
hello. Then he sits down on a chair."

The current exact full plan is 355 frames / 30 FPS, four original caption
shots (75 + 76 + 86 + 118), three distinct authored action clocks beginning
at global 0 / 151 / 237, one actor profile and immutable pinned
Male_Adult_01 source model and male animation archive. Plan and original
captions are not rewritten or smoke-truncated. Independent guard reconstructs
both context bindings from their original adjacent captions.

## Visual sample budget

Only 12 native 1080x1920 JPEG raster calls:
- Walk: global 0, 74, 75, 150 (both sides of original caption camera edge).
- Wave: 151, 193, 236 (original start, middle, end).
- Sit: 237, 295, 324, 325, 354 (standing start, descent, the authored sit
  to idle source seam at local 87 and 88, final seat idle).

The existing representative scheduler's world/shot boundaries are retained.
Two walking interior samples are exchanged for the reviewed sit source seam.
Every one of the 355 original state ticks is obtained from the real native
page without drawing a raster at unsampled times. Walking and wave replay
the actual native source clip and its support corrections in monotonic ticks;
sit evaluates every original authored pose against real sole and deformable
chair geometry. No full-video raster loop, ffmpeg or concatenation.

Each world checks original source identity/setup metadata and actual contact
bounds; walking cumulative contact drift/slip audit, wave cumulative contact
summary recomputed from all native ticks, sit adjacent pose and pad-contact
continuity including authored 87/88 seam. Raster rows additionally use the
existing route camera/actual pose contracts and must match their original
native state tick. Each actual raster is followed by the existing native
low-resolution depth-mask probe. It must identify the same actor, source
world and original world-local frame, with actor silhouette >=200 pixels
and visibility >=0.90. Per-sample measured counts and ratio are persisted
and independently checked; a failed threshold is held with its actual
measurement artifact rather than silently lowered. This is extra diagnostic
mask rendering, not additional user-visible raster frames. The independent lightweight artifact audit reconstructs the
fixed plan and sample schedule, checks 12 distinct actual JPEGs, all original
native tick rows, exact source hashes and actor ledger. Bounds, image and
row hashes, frame IDs, world identities, metadata and missing/extra/duplicate
artifacts are all validated.

**Scope:** Same actor, same woodland layout and explicit context binding
across separate authored action cuts. No claim of uninterrupted walk-to-wave
or wave-to-sit root trajectory, physical pose seam, full-raster continuity,
or a general-purpose physics/text-to-video solution. No camera/frame claim
for unrendered state ticks. Only this currently fixed synthetic story.

## Local checks

```sh
cd motion
python -m unittest discover -s tests -p 'test_representative_native_context.py'
python three/representative_native_context.py plan output/context-input
```

Once exact source assets/browser are available, non-raster-only proof:
```sh
python three/representative_native_context.py ticks-only output/context-input output/context-ticks
python three/representative_native_context.py audit-ticks output/context-ticks output/context-ticks-audit.json
```

This produces a separate tick-only receipt/manifest and cannot pass the
full-raster audit. Test suite uses prior actual source fixtures and explicit
mock scheduling; mocks are not new native motion/raster evidence.

During isolated development an actual Chromium tick-only replay completed all
355 native state calls across 151 walking, 86 waving and 118 sitting ticks;
an independent local audit of that on-disk artifact confirmed identical actor
ID 7c2ad2331c2e5a37, model SHA
3573078d5b3dbb76eb9f3ea17f702324b0df018bacf182680bde04884ea1c183 and animation SHA
a561be52345e83d78f624c2ddc633feffb0c569a84cb0c4675c9666564dca887,
plan ID 7178861c198d0569b508b3825764dacc0f4a190d9c24778dc3eddcf2bc5e8243.
Zero actual rasters were requested in that check. This is actual state/source
evidence only; public raster artifact and visual inspection still need to
occur separately.
