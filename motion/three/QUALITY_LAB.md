# NEXUS quality lab (not main)

## Read first — verified status as of 2027-01-02

- NEXUS is a separate project from Content Factory. Main is not a testing workspace. Do not run historical diagnostic workflows for a new script or create one workflow per small test; use the existing bounded lab testing route/local tests. Never overwrite earlier verified source/pose receipts or approved outputs.
- Goal: user supplies a new script; automatically plan distinct consistent characters, world, physically grounded action, and scene-specific camera. Full general-purpose premium script-to-video is **not** proven yet. Current evidence is three distinct exact script-driven native diagnostics, not a full video or all scene types.
- Cedar M01 modern woodland technical proof: [source and receipts](script_native_combined_cedar_lab/README.md), commit `78ddaf5367e5dde1e9616c7061db79705dc2e435`. Verified actual 121 source pose ticks, 10 representative 1080x1920 native frames, exact actor/camera, physical sole/terrain and vegetation collision checks, native atlas and shader. Premium scenery HOLD. Density/far/LOD source is commit `7548be8d5ccf21959471840b13fba27db67c4ebd`.
- Kapok F01 tropical technical proof: [source and receipts](script_native_combined_kapok_lab/README.md), commit `a8de5456f1fa1c5cd0434404445ada139294b1cd`. Distinct character, 121 corrected pose ticks, 721 rooted native understory plants, 10 actual native 1080x1920 frames, atlas/shader and skin/terrain/vegetation checks passed. Premium scenic composition and lighting remain HOLD. Tropical environment source commit `b535c7776c069b86bad7cb9ed1ab486c25a455f9`.
- Alpine M12 modern mountain valley technical proof: [exact source and receipts](script_native_alpine_combined_lab/README.md), commit `299192fd336b87a687cd47554147dd0ded86ff4a`. Third distinct actor, 121 actual poses and 10 native 1080x1920 sample frames; skin/terrain, rooted grass/rock and camera checks passed. Premium scenery HOLD. Scenic terrain and camera source [here](script_native_mountain_preflight_lab/README.md).
- Fourth fictional medieval market: [script binding](history_script_binding_lab/README.md), `e650701e40092a9ea28043afd68b48baf8c92149`; exact original busy script, preserved world seed, 20 buildings, connected 25.81m route, one explicit awning and 12 safe crowd slots. Opt-in reviewed road sequence only. Data-only PASS; native cast/wardrobe/gait and rendered world HOLD. The exact committed receipt and fixture allow the generated data to be reproduced without rendering.
- Do not rerender any prior diagnostic simply to prove it again. Actual frame hash receipts are committed; source-only lab commits do not include binary models, textures or PNGs. Local scratch may be reset, so an absent image is not proof that a new rerender is needed. For new script use the exact reusable world/cast/terrain/physics gates, require genuine scene match and review 10–15 representative actual frames only. Unsupported actions/worlds/crowds stay HOLD instead of fake geometry. Keep user-facing NEXUS independent from MIND UNTIED/UNKNOWN DETECTIVE.
- Next work: fourth native historical environment and era-appropriate cast, fifth distinct tropical highland script with better near/mid/far scenery and future actor binding. Do not label technical visual checks as cinematic quality; full actual output is still pending.

## Earlier technical lab details (historical context)
# NEXUS quality lab (not main)
This optional renderer consumes the existing story planner's output and
produces a native 1080×1920 30fps H.264 MP4 with Hinglish captions and generated
SFX only. The existing main workflow is untouched.

The current renderer intentionally supports only dry daytime/twilight
forest or mountain scenes, and refuses unsupported settings/actions or crowds.
It uses the existing deterministic story-specific actor profile and location
seed, so a camera change does not regenerate the identity or world. 3D terrain,
trees, grass, moving character, animated wind, shadows and rocks are rendered
directly rather than as a flat background plate. Equipment and environment
classes beyond these have not yet passed.

The actor's gait is a medium/wide-shot procedural visualization, not the separate
terrain IK controller; faces, hair, shoes, sufficiently natural tree silhouettes,
lighting and forest density still need improvement before production promotion.
Crowd and independent terrain locomotion adapters have separate component proofs
and are not yet selected by this lab renderer.

See surface_provenance.json and THIRD_PARTY_NOTICES.md for provenance.
The proof workflow is public, branch-only and deliberately runs two unrelated
stories. quality_manifest.json records shot identity, scene keys, frames,
duration, runtime and pixel motion. The proof remains lab-only even if tests pass.

## Public native proof (2027-01-02)

Run 53215363306, commit 13929a82cf750c41200f4a6a229acc1d4e552d81, both
jobs completed. Independently downloaded artifact SHA-256 verified, decoded all
150 + 139 frames, native 1080x1920 H.264 30 fps, SFX-only AAC matching duration,
different actor IDs across stories, constant within each story. Render cost
~1750s for ~5s footage per job. Contact sheets show stylized trees, walking and
grass, not photoreal cinema, so neither speed nor quality is production-approved.
The later 25.1% triangle reduction grass-tile benchmark retained identical pixels
at 540x960; it was not part of that exact run.

The independent human proof workflow evaluates actual generated, fully clothed
adult rigs with an immutable per-script profile, no external animation clips,
and real terrain locomotion. It does not alter the main renderer or imply
production approval. Inspect warnings, contact measurements, clothing and facial
quality from the output before any renderer integration.

The first public human proof 53221298817 created all five medium-detail clothed
GLBs from exact pinned CC0 data. Its gait gate correctly rejected the five
source ToeBase pivots (0.069–0.075 x leg length). The artifact's exact five
GLBs were reused locally; toe pivots were calibrated toward the existing
Toe_End, preserving tip position and rest skinned vertices (max change
<0.0000001 m), with no controller warnings. Five walkers each moved 3.18–3.38 m
and produced five footstep events in 90 fixed 30fps simulation frames.
Actual sampled planted-shoe mesh minimum terrain gap measured -0.0089 to
+0.0021 m. Medium detail still does not constitute photoreal close-up quality;
the next proof varies hair and facial morphs, warms from bind pose and
checks direct mesh ground contact. This is lab-only.

Frame sharding keeps original frame and camera interpolation ranges and
per-world offsets; joining verifies the plan hash, exact frame range, stream
size, frame rate, complete decode and one continuous generated SFX track.
A synthetic 12-frame native H.264 test exposed B-frame concat metadata drift;
the corrected no-B-frame encoding and 30000 time base now passes exact 30fps
mux tests, pending actual native scene shard validation.

Night Street MIT procedural city source was rendered at six actual 540x960
camera stations, then two different layout seeds at four sampled walker
positions over 3 virtual seconds. Both sampled trajectories moved ~4.05 m
without reported collision and about 63% of pixels changed by >12 by the final
sample; 22.3% differed at the same initial camera across the two seeds.
The fixed-step film adapter is for a modern quiet street at golden hour only.
There are no walking characters or moving cars in this candidate; street and
car placements remain fixed while building/prop variation changes with seed.
The source audio is disabled prior to mounting the renderer.

The exact city film adapter also produced six consecutive rendered frames
with clock 1/30 s per frame, seed preserved, accelerating from rest to 1.029 m/s,
with zero browser errors and no reported collisions. This proves the narrow
POV component, not a complete actor/crowd/traffic city backend.

Round 2 public run 53222376639 passed all five actual clothed models with
new deterministic facial morphs, distinct hair/shoe choices and settled
initial idle. Verified five footstep events per actor over 90 frames,
3.196–3.378 m travel and planted shoe minimum-gap magnitude <=0.005072 m
(sampled), no page errors. The public native parallel render proof
53222376723 produced a decoded 1080x1920 30 fps H264 12-frame file with the
correct 0.4s AAC duration; the inside-shot partition (frame 7) is continuous.

The new optional grounded cast renderer combines two of those exact actual
CC0 models with the displayed seeded forest/mountain terrain, raycasting
visible near-ground meshes rather than approximating the floor. Four sampled
frames over 90 simulation ticks per story: same immutable model SHA across
camera views, two distinct model SHAs, 5 footsteps each, more than 3.2 m
of travel, sampled planted shoe gap <=0.023 m, zero page errors.
Optional full-surround terrain adds distant hills and foliage behind the
actor when the camera faces toward the initial direction; nearby ground and
path are unchanged. The face receives a soft local fill light. The illustrated
quality remains visibly synthetic. All new render logic is lab-only and
explicitly selected using NEXUS_CAST_BACKEND=grounded; no silent fallback.
The native combined proof workflow generates immutable GLBs from actual
planned script profiles, then renders 30 native frames across two shots.

The Fjord Flight geometry-only WebGL candidate uses pinned MIT civilian
seaplane model geometry, hinged control surfaces, and source cinematic
kinematic flight. Six actual 540x960 samples over 75 fixed ticks (2.5 s)
showed 115.69 m forward displacement at 47 m/s, bank/pitch/prop and control
surface changes, center clearance >=35.49 m, no browser errors, and exact
repeat-frame state equality. Three camera angles frame the entire plane.
Source geometry is detailed, but simplified cliff/water/sky world remains
illustrated, not premium. This is not aerodynamic or collision validation,
nor approval for the upstream WebGPU world, which failed on software GPU.
No source audio is imported. To reproduce: provision standard dependencies
using prepare_quality.py, then prepare_seaplane.py and seaplane_proof.py.
Isolated lab candidate, not connected to the script planner or production.

Public grounded native proof run 53224904969 passed two distinct planned
forest/mountain scripts, exactly 30 frames per 1080x1920 H.264 file and
1-second original SFX-only tracks, full decoding. Same exact GLB digest
across two cuts of each story, actor digests distinct across separate stories.
Native sampled sole error <=0.00255 m, 1 footstep in each 1-second proof,
moving-pixel percentages 21–50%. Render cost remains high (322 s and 592 s
for 30 frames), and actor/environment quality remains stylized.

Grounded crowd lab uses genuinely distinct immutable source characters,
bounded non-wrapping lanes, broad trail geometry, per-simulated-frame
center-spacing gates and actual planted sole checks at displayed samples.
Seven distinct existing CC0 models on separate paths, all travelled
>=2.47 m and made 5 footsteps over 90 ticks, sampled planted shoe gap <=
0.02684 m and min actor center spacing >=1.84288 m at every tick. Four real
render samples inspected; framing corrected after a tree occluded a camera.
Not a dense crowd/people collision simulator, only a bounded dry broad path.
The new public workflow tests 32 genuinely unique script-derived model
profiles, changing the terrain seed/biome and color/appearance from the
actual script; only supported forest/mountain routes are accepted.

32-person public sample run 53228203304 rendered 32 distinct actual
generated meshes, all made five footsteps, minimum center spacing 1.843 m.
However the actual planted right-shoe error reached 0.05433 m, violating
the 0.035 m gate. This is a failed quality proof, not an approved crowd.
The bounded actual-sole correction uses the pinned source TwoBoneIK,
preserves ankle orientation and limb lengths, restores the unmodified
simulation pose before advancing time; it never increases the threshold.
Seeded staggered routes and variable walking speeds remove the strict grid.
Seven actual distinct models were rerendered with this correction:
max planted shoe gap 0.00890 m, min center spacing 1.797 m, minimum
2.502 m of travel, five footsteps each, all four views passed.
The 32-person exact public rerun must independently prove the same gate.

Bay Ride is an explicitly stylized painted-coast candidate. Source WebGL
original generated scenery (shore, pier, hillside buildings, lighthouse,
day/night) was actually rendered. Original cinematic boat capture was too
close in vertical aspect and timed out the first screenshot; direct fixed
clock capture with wide three-angle framing corrected this. Clean sparse
pinned source provision, no source score file, exact patched main source hash
bb99ef94d67037d718af5f8ace41a940f7cf97fa641b02276cab717daea7d05d.
Six actual WebGL samples over 2.5 s at 540x960, 19.893 m travel at 7.82–8.06
m/s, source water height span 0.4185 m, pitch/roll and visible wake changed.
No audio/score, no UI, no visible source rider. This is the source's scripted
course and buoyancy response, not an arbitrary navigation/collision proof.
The vessel is deliberately unoccupied in this geometry/environment test.
Source fixed geography and painterly style are not photoreal or universal.
Run prepare_bay.py then bay_proof.py; isolated lab component only.

Glass House world-only MIT candidate: original baked daylight architecture
and procedural furniture with ocean outside, three room kinds (kitchen,
gallery, hall), added original seed-dependent ceramics, books, fruit and plant
plus coherent decor schemes and tabletop arrangement. Two actual initial
seed proofs and a revised full eight-view proof (seed 761) passed. Revised
fixed-camera curtain/ocean changed 4.42% pixels over one second; camera
clearance >=0.537 m at sampled views, no errors. Revised cool scheme and
rearranged props visibly differ from the first warm scheme (67.94% of pixels
changed on same kitchen camera vs first proof); architecture remains fixed.
Native 3-frame script-driven kitchen proof (before broad scheme addition)
produced decoded 1080x1920 30 fps, original procedural SFX and actual camera
dolly, with 44.22% moving pixels. New mixed route automatically selects exact
verified modern adult outdoor or unoccupied coastal daylight interior; the
planner carries whole-sentence coastal interior semantics through caption
splits. Unsupported interiors/characters/crowds/night fail closed, not
random forest filler. Original production remains separate. Mixed public
three-cut proof will verify exact model identity across a room cut, original
world clock and output encoding. Cross-shard join now rejects route/range or
model digest changes. No claim of arbitrary whole-story generation yet.

### Native crowd, mixed route and fictional celestial proof
- Public 32-person source-cast crowd proof: actual distinct GLBs, sampled
  planted sole max .008712 m, min spacing 1.651 m, five footsteps.
- Public mixed forest / coastal kitchen / forest proof 53229526320:
  native 1080x1920, 30 fps, 18 frames, fully decoded. Same actual actor
  GLB SHA across forest cuts, walking position continuous, planted sole max
  .003305 m; native moving-pixel averages 37.909/27.617/65.02%.
- Pinned ProceduralPlanets: 16 actual frames across four invented celestial
  presets; no pending objects, fully framed ringed planet, fictional moon
  orbit; changing-pixel fractions .328769/.123721/.231071/.160365.
  Script-driven 6-frame native 1080p proof fully decoded; explicit fictional
  label, no real-world astronomical identity claims, no sound in vacuum.
- Script-selected crowd route with optional consistent lead: local native
  three-frame proof with six other distinct people, min center spacing
  1.63455 m, planted sole max .001651 m; exact roster and lead hashes.
  Visual design remains stylized; not final production approval.
- Reusable lab-only automatic script workflow: branch script.txt or manual
  input, full planned duration unless explicit smoke override. A single
  immutable actor/crowd roster is shared by all native shards. Exact range,
  world-clock, actor and roster hashes, route and frame evidence checked
  before concat; only original procedural SFX. Public five-route proof
  scheduled. Unsupported scene combinations fail closed.

### Full-duration gait regression and bounded correction
Public multi-route 15-frame smoke 53231799652 passed and the 0.5 s native
1080x1920, 30 fps H.264/AAC output decoded completely. Same exact lead GLB
SHA across two walking cuts and the 33-person crowd; crowd spacing 1.410 m,
planted max gap .002453 m, correct world clock resumed after the cut.
Public real-duration 408-frame attempt 53233703521 exposed a regression in
late gait: three crowd shards and one single-actor shard rejected large
visible shoe errors. Reproduced with the exact original 33-actor GLBs and
the identical near-terrain triangulation: planted ankle target unreachable
at frame 60 and raw gaps up to .188662 m at frame 96. Do not label that
video passed. A shorter, ordinary walking stride, staggered background
starts and bounded planted-foot IK now apply to all walking casts. Shared
pinned static triangle detector avoids rebuilding the same ground tree for
each actor. At frame zero independently compare its actual floor hit to
Three.js mesh raycast (<10 micrometre difference); all gap thresholds remain
unchanged. Exact previous 33-actor roster, all 97 continuous simulation
frames: max actual corrected shoe gap .008998 m, min spacing 1.408625 m,
175 actual contacts, 110 bounded corrections, raw max .026353 m, no errors.
Exact previous single lead, all 150 continuous frames: max .008758 m,
9 contacts, 5 corrections, raw max .014150 m, no errors.
The recovery workflow keeps the original plan/roster and reuses unchanged
161 verified interior/planet frames, rendering 247 changed actor frames.
Full recovery not approved until actual complete native video passes.

### Wardrobe quality audit
The pinned MakeHuman base system assets contain actual cloth folds, seams
and original diffuse/normal maps. Four high-detail full-outfit actor samples
visually pass (jacket, striped shirt, dark denim on two different bodies).
Three separate CC0 top/pants combinations from MakeHuman shirts01/pants01
were tested but rejected visually for skin/garment clipping; white tee
held for source logo. Do not silently approve or use those held variants.
Keep existing automated roster unchanged until separate wardrobe route is
tested against the corrected motion and actual terrain. No source media
or audio imported.

The final fitted-wardrobe follow-up also passed a fifth distinct adult
profile (same source jacket fitted to the female body); five distinct
actual high-detail GLBs, 20 actual sample frames, five footsteps each,
max sampled sole gap .004975 m, no browser errors. All five selected
full-system outfits have no visible logo and no obvious clipping in those
sample views. The three held layered combos and white branded shirt are
not in the opt-in wardrobe chooser. This is a candidate, not the default
story roster yet; actual native terrain integration remains to test.

The native quiet-city bridge has rendered four successive actual native
1080x1920 frames for seed 123, fixed-clock 0..3, no collision; motion
fractions 2.34%, 5.62%, 8.71%. Earlier two-seed smaller renders proved
4.05 m walking movement and seed-dependent detail. The source scene is
modern golden-hour POV only, with stationary vehicles, not visible actors
or crowds. Native second-seed proof and automatic route remain pending.

Native bridge follow-up: both seeds 123/827 now passed all eight consecutive
native 1080x1920 images, fixed clock and no contacts or browser errors;
seed 827 changed-pixel fractions 2.16%, 5.41% and 8.65% (native actual
motion over the first 0.13 s; prior 3-second proof supplies wider travel).
Standalone bridge only, not a general city route.
A late shard seek also exposed that the prior correction was only applied
on rendered sample frames, changing the next skeleton update. The corrected
cast now restores and applies actual sole correction on *every* fixed tick,
even when the caller requests a later frame. The shortened-stride continuous
diagnostic passed; actual native recovery is the final check. Reuse artifact
IDs 18438924096, 18439828246, 18440720435 independently SHA-checked and decoded
60/15/86 frames, all same previous plan. No actor bytes regenerated.
Diagnostic reproduction uses the exact saved roster artifact 18438948144
unpacked into vendor/ara-human/full_repro/ (not in git), pinned dependencies,
then crowd_gait_diagnostic.py and --single for 97/150 ticks.

Actual late native shard [170,172) now passes on the exact previous
33-model roster after the every-tick repair: 2 H.264 1080x1920/30fps
frames decoded, 175 observed contacts, min spacing 1.408625 m, maximum
actual planted sole gap .008029 m, moving pixels 27.215%. Same actor and
roster hashes. Actual render took 237 s in local CPU environment.
The complete 408-frame recovery is a separate public test; no release
approval implied.

### Full recovery SUCCESS, city routing and textured lead
Public recovery 53236022403 completed all eleven changed gait shards and the
final join. Independently downloaded artifact SHA256
2dc917f14c739d8d4c2665b559009b5e06c08098ac6f476fc4169fcdd8da20ac;
output MP4 SHA e054a0e94b4d6f1ab73c5bf0e1485e50d83d5c91f900e70d919fc9e6aed8177e.
Native 1080x1920/30fps H.264 exact 408 frames and AAC exactly 13.6 seconds,
all decoded. Reused all 161 unmodified interior/planet frames. 14 contiguous
ranges; same actor model SHA across grounded/crowd and repeated cuts;
crowd max planted gap .008826m, min spacing 1.408625m, regular lead
max planted gap .005326m. This is a full-duration technical *lab* proof,
not final premium production quality. Main remains unchanged.

The automated lab adds an opt-in high-detail textured full-fit lead.
All background pedestrians remain on the previous medium source wardrobe.
The selected mode is recorded in the immutable plan and checked against
the actual roster/report with exact model digest. Local actual 9-frame
forest/quiet-city/forest script passed decoded 1080p, 30fps, AAC .3s,
same high-detail lead GLB and jacket across both forest cuts, max sampled
sole gap .001710m, city seed 2621242554 fixed clock .1s, zero contacts.
Separate female mountain native late seek [60,63) passed 3 frames,
22.239% changing pixels, 3 contacts, distinct high-detail body/model.
Only the explicit quiet modern empty golden-hour street routes to city;
no people, moving traffic, real landmarks, historical scenery or rain.

### Invented dune environment
Pinned public-domain Glamis dune/detail geometry only; four actual CC0
sand maps. Two revised distinct seeds, eight genuine 540x960 frames,
387200 triangles; camera clearance about 24m, 420 modeled moving dust
points (procedural advection, not full fluid physics), actual seed-dependent
ridge geometry and foreground texture. Movement over 3 seconds exceeds
12m. No browser errors. Actual native script-selected generic desert
3-frame 1080x1920 H.264/AAC .1s decoded: 24.00177m clearance, 3.917%
changed pixels between consecutive frames. No person, real Sahara map,
animal, moving vehicle, rain or night claim. The explicit empty
generic golden-hour desert route fails closed for these.

### Standalone civilian vehicle dynamics (not yet automatic)
A pinned original procedural sandrail model and four-wheel suspension,
steer and spin implementation from the same public-domain dunes source.
A new nonuniform exact triangle-grid sampler uses the *same Float32
vertices and triangles* as the visible terrain; two actual geometry
tests pass and six sampled independent mesh raycasts agree to 2.05e-14m.
Actual six 540x960 frames over four seconds, three camera angles,
with far surrounding procedural dune layers: forward path 26.8m,
maximum speed 11.38m/s, all four wheel contacts at every sample, no hull
contact, actual sampled tire sink at most .076m, meaningful wheel spin,
steer and suspension variation. First attempt failed due to auto reverse
during settling; manual neutral settling then forward gear corrected the
physics. New proof rejects backwards motion, excessive sink, missing
wheel contacts, and hull contact. No driver, decorative ruts, external
models, proprietary footage or audio. This is a reusable technical
component, not a premium cinematic vehicle shot or full vehicle route.

### Public native textured cast, city and dunes proof passed
Run 53237873402 completed plan, roster, all five shard renders and join.
Downloaded artifact SHA256
0e1d8a4f8141833a4a4c6c0699a87046f893db85b72c172f06e773c0676bbb78;
MP4 SHA c252e260eaa30d90c772fb756746d5a0f48832d97cd72ec5df698bbdc4168044.
Independent full decode: 1080x1920, H.264, 30fps, 15 frames, exact .5s AAC.
Same high-detail lead model SHA 962ed5166e14ae8c08843aabd5e59a5889d18e6ba4bbfc23ca757f56e380b3e9
across solo, 32-background-person crowd, and later solo. Same fitted
male_casualsuit03 outfit; min crowd spacing 1.537m, max sole gap .002862m,
no contacts. Actual city seed 3210947693, .1s world clock, zero contacts;
dune seed 1379742504, 24.024m clearance. All five decoded images viewed.
Enable high-detail civilian lead by default on lab script push and manually
dispatched lab jobs; old known recovery proof retains the false workflow-call default
for comparability. This is route/cast continuity proof, *not* a 40-second
premium quality or performance approval. City native software render
cost is still high (205.93s for three frames including setup).

### Standalone water/caustic and falling-water component
An original MIT fictional lagoon with procedural wave response, light
caustics, waterfall spray, analytical water depth and sailboat motion from
the pinned Water World source. No original audio or logo, no source app.
Four actual 540x960 images in two fixed camera views over three seconds.
Same-camera motion 29.33%/30.11% pixels above 12 intensity levels;
boat travel 3.086m and 3.747m; water depth exceeds 1m at both boats; actual
wave height range .0331m. This is not a full naval or fluid simulation.
Water and light behavior are useful; the fixed pavilion/rock/vegetation
art is stylized and is HELD for general realistic narrative use. The
component is available for further isolated integration, not an automatic
route or premium environment. No claims of a real location.

### Real running and walk/run/walk continuity
The existing pinned MIT procedural human locomotion includes actual
running dynamics and flight phases. Its `moveTo(run:true)` only targets
jog speed; the first actual proof confirmed ~2.52 m/s, so the bounded
trail controller now explicitly commands source speed/heading (3.60 m/s
run, 1.25 m/s walk) with corridor enforcement. Correct shallow terrain
penetration in all fast-gait phases with visible-mesh two-bone IK while
preserving the underlying simulation state; fail on >14 mm penetration.
No new motion downloads or baked pose approximations.
Actual same high-detail lead model 962ed5166e14ae8c08843aabd5e59a5889d18e6ba4bbfc23ca757f56e380b3e9:
121 continuous fixed ticks, 9.535m travel, 3.60m/s peak, 10 contacts,
25 observed flight ticks, max planted shoe gap 8.96mm, no browser errors.
Separate 210 continuous fixed ticks walk→run→walk: 14.314m travel,
3.60m/s peak and 1.25m/s final, 17 contacts, 35 flight ticks, actual
max planted gap 8.87mm, minimum all-phase sole gap -8.97mm, trail
offset <=20.11mm. Eight actual frames at 540x960, same actor and
scene; viewed proof, no errors. Running is deliberately restricted to
solo adult dry forest/mountain trails, 8 seconds per world. No crowd
running, jump/sit, other terrains or premium-quality claim.
The planner now recognizes explicit Roman Hinglish running verbs and
attaches an immutable world-clock gait track across the original walk,
run and later walk; late shard seeks replay it. Per-shard checks verify
actual gait, speeds, ground, trail and identity. Earlier no-run public
plan inputs remain bit-for-bit unchanged. 26 Python and 27 JS tests pass.
A separate full public female-lead 236-frame script proof is required
to verify end-to-end native output and shard joins before wider use.

### Higher detail CC0 tree and fern kit (isolated quality proof)
Tevy public catalog has many assets but only the 13 exact pinned v1
vegetation GLBs are approved here. All bytes, source model triangle counts,
wind vertex attributes and model axes were independently checked. KTX2 and
Meshopt decode locally; no web assets requested during render. Three tree
species and two fern species with fixed mesh LODs, actual textured bark,
opaque/cutout leaf clusters, shadow and wind motion. Actual rooted terrain
raycasts corrected the far analytic mesh error (up to .512m); roots are
placed .025m into the displayed surface, not hovering. 228 trees (28/54/146
LOD0/1/2) and 34 ferns, 2,841,934 vegetation triangles, 3,515,586 actual
wind vertices. Four genuine 540x960 frames, two fixed-camera frames
48.62% changing pixels >10 levels, no browser errors. Compared with the
older low-poly foliage, the near canopy, trunk texture and undergrowth
improved materially; distant terrain still not photoreal. The more
expensive renderer remains a candidate until native character integration
is verified. No automatic selection yet.

Historical environment candidate check: the MIT Cheoma village source at
53b7f56b9c62cc8ff21bb87d680c22714f35ac73 was rendered at two seeds, then
retested with detailed vegetation, CC0 ground/wood/plaster maps and
camera framing. Its roofs are structurally detailed, but flat walls,
weak near/far terrain art and stylized vegetation remained visibly below
the requested quality. HELD, no source code or art imported into NEXUS.
The newer CC0 Tevy Adobe House, Medieval Tavern and Jungle Stepped Temple
assets are shortlisted only, not yet approved or used as historical facts.

The strengthened side-valley forest proof renders 287 actual trees and 35
ferns (27/114/146 tree LODs), 3,644,934 vegetation triangles and
4,542,877 wind vertices; fixed-camera moving pixels 48.951%, no errors.
Native late 1080×1920 30fps range [118,121) on a separately generated
female lead a3ba3205c8a3e774068aa3a1addab9e8e576fdb2b658d32c0fb3a65ddcb7b93e:
282 trees, 38 ferns, 3,521,336 vegetation triangles, exact root placement
2.5cm below the actual terrain, max planted shoe gap .008512m, all-phase
minimum -.008891m, run speed 3.209–3.310m/s and one visible flight tick.
Three native frames independently decoded; MP4 SHA256
5660a244c418088ef6b656588dc93753fa6b2bcc1fee13411e720fc091d17515.
Actual source-only textured forest selectable as an opt-in lab setting for
solo adult forest routes; original light renderer remains default. Dense
canopy and textured individual plants pass; side-valley distant density,
faces/hair and overall premium visual quality still need further work.
A later front camera experiment showed a sparse valley and was rejected;
retained the tested side-quarter composition above. 27 Python/27 JS
tests pass; no-run and no-opt-in prior plans retain identical hash.

### Historical site module — verified standalone, 2027-01-02 09:11 IST
- Individually licensed Tevy CC0 `medieval-tavern` v1 LOD0: SHA256 `eacbbf1f97fcd8111c21b5fca435f688729f4ae4ecedb7d625a4d8c7d3e01b67`, 1,669,356 bytes, 22,492 actual triangles, 15.220 × 12.572 × 12.315 m. Pin/provisioner verifies exact source; no other buildings imported.
- Original site-level pad and continuous ground spur, no floating building, no extra overlay plane. 81 raycasts in actual rendered footprint at y=1.10000002 m, mesh base y=1.082 m, 0.018 m embed. Seeded trees cleared from pad and camera corridor; near grass, middle woodland and far hills, PBR texture and sunlight/shadow. Two different seeds (29164322/92164322), six actual 540×960 WebGL images, 298/297 trees, 23/21 ferns, 24,000 grass clusters, fixed-camera pixel change 15.5693%, no page/console errors. Two view revisions rejected for blocked camera/absent site path. Scope: generic fictional temperate medieval tavern exterior only, not real named history and not actor route, not premium full movie.
- `CHROMIUM_PATH=/tmp/chromium python historical_site_proof.py` exact individual pin + six frames pass; `node --test *.test.mjs` 30 pass, `python -m unittest discover -s tests` 27 pass. Unapproved adobe and temple prototypes remain outside source integration.

### Full public gait and sampled camera clearance — 2027-01-02 09:49 IST
- Public run 53241129750 all six shards and join SUCCESS, verified ZIP SHA256 `1f4aaea9313f1a0b5e00354fb38a5fa2d54ec953d096a924651128f2c0fa7f40`, output SHA256 `5da8736106e4d7130483054f502a6f3f1c5b142ac35c11bf1e6fcc5591d12f1d`; complete FFmpeg decode, 236 1080×1920/30 frames, 7.866667s H264/7.866s AAC original SFX. Exact same female GLB in every shard, walk→run→walk peak 3.6m/s/final1.25m/s, 31 flight frames, max actual planted shoe gap 0.008629m, min all-phase gap -0.008890m. **Visual sample found foliage obscuring final walking camera**, so this is locomotion proof, not approved final look.
- Fixed camera track stays inside ≤2.25m trail offset; near mature trees/Tevy close anchors moved beyond 8.5/9m for gait worlds only. Tevy positive-Z infill adds front-camera background: actual 392 trees/42 ferns, 4.209M triangles and 5.247M animated wind vertices, 10 sampled actual frames in both old grove and new CC0 kit. Actual 15 final native frames [221,236) re-rendered, all 15 visually inspected and clear (MP4 SHA256 `0cf509340d2bce5728d16a5c1e07dfe707451365a5adf8ac02f7553d211fe540`).
- Actual depth-buffer silhouette visibility diagnostic renders the world depth with its real shader/alpha masks then compares visible/isolated actor silhouette. Controlled real WebGL panel blocked 47.06%, clear 100%; six actual sampled frames on each forest variant all 100%. Production gait renderer checks first/middle/last of each shard range, requires >=90% visible, records samples; native [233,236) all three 100% using the actual gate, MP4 SHA256 `74e5a33871c228ac0cfa2627e763c66dd3bf3329c3e731f72a5e231195cda5ce`. New gait plans carry clearance-v1, joins reject missing/invalid sampled evidence; old immutable plan still validates, no-run plan behavior unchanged. Sampled quality gate, not universal full-frame collision guarantee. Actor likeness/hair/forest floor quality remains non-premium.

### Original seeded historical street — 2027-01-02 09:50 IST
- Reused already pinned MIT Roamwright generic building kit and procedural material/texture API (source exact commit 06a78a1d). Verified 196 loaded generic source modules and 4 source notices; no demo-world geography/assets used. For each seed 8 different timber/masonry house models, 4 actual barrel props, procedurally weathered stone/plaster/wood/roof tiles, cobble shader and softened road edge, grounded forest and mountains. Flat initial materials rejected; source building materials improved; black road from missing vertex colors corrected, then softened edges. Avoided broad props registry; specific civilian barrel module only.
- Actual 6 WebGL frames at 540×960, repeated seeds 671492 and 191492, distinct house type layouts; 32 footprint terrain raycasts each, max actual door error 2.39e-8m, min house separation 3.129/3.409m, min door clearance 3.857/3.859m, barrel bottom error 7.11e-15m. Fixed-camera changed pixels 20.0916%, no browser errors. Generic stylized old-town environment, not historically accurate named site; no character/crowd/indoor/night claim.
- Added bounded automatic historical route only for an explicit fictional, empty medieval street daylight clause (e.g. "Subah kalpanik khaali madhyakaleen shehar ki gali."). Plan defines exact layout and uses the prior licensed tree/pinned generic building source, 15-frame shard bound and 120-frame world bound, caption "KALPANIK DRISHYA." Refuses named-as-real or actor/crowd/unsupported lighting substitution. Actual script-derived native seed 2871008522, plan ID `dc700d2505957349b8eb9e7db39537d86ddeb9ea118544df91cce37abafb9e66`, 3 frames exact 1080×1920/30, native H264 fully decoded, join contract validation, SHA256 `585df3026a97570fdf431cf779c956847dd6a5d831cf79fd510c084030b77b82`; min house gap 2.788m, clearance4.005m, 32 exact footprints, initial/end camera positions z8/7.98. 29 Python and 31 JS tests pass. Public smoke still to verify.

### Public confirmation + moss forest candidate — 2027-01-02 09:59 IST
- Public historical native smoke 53247428599 all plan/cast/render/join SUCCESS; final artifact18445650918 ZIP SHA256 `c3882f2b2f481d822cb56be312ae02311526dca3a712f564985b0b7bc3bef431`; output SHA256 `cf75e2165b994b326ec037fc61de9ecf5a96bca70697fa2588b043c718028d4c`. Three exact 1080×1920/30 frames, H264/AAC .1s and full decode; same immutable plan ID and actual 8 houses/4 props/32 footprint checks as local route. No production approval implied.
- Added opt-in moss forest for explicitly moss/kaai woodland words in a textured solo adult gait world, consistent across all cuts of the same world. Source exact 3 CC0 Poly Haven Forest Leaves 02 1K PBR maps, validated official API byte size/MD5 and pinned SHA256. Ground material and path blend remain real geometry; 15,000 additional actual instanced grass/understory clusters on the fine terrain grid, no trail obstruction. Independent raycasts at 30 sampled roots: max analytic vs visible terrain error 0.002361m. Tree kit 392 trees/42 ferns/4.209M triangles. Native [233,236) actual selected actor SHA a3ba3205... (manual test variant of exact prior plan), all three depth visibility samples 100%, same sole/actor proof, no errors, H264 1080×1920/30 exact 3 frames fully decoded, SHA256 `52aa64dff1242a5fb4b04ae7d672be37e3fe40466a860a6acf5442dec33a818c`. Four actual 540×960 actor samples (95,161,230,235) clear, fixed camera motion 48.52% on separate forest proof. Mild visual improvement; still non-premium ground/human face. Moss is optional and not substituted for unrelated dry scene.

### Stationary crouch / stand / jump physics — 2027-01-02 10:01 IST
- Source MIT pinned human-locomotion existing rig/controller; original standalone reusable `stationary_actions.mjs` validates immutable bounded civilian action events. Only adult modern-neutral stationary action on independently measured flat actual terrain; no obstacle jump, locomotion blend, crouch-walk, sit, child, crowd or automatic story route yet.
- Raw exact female GLB action candidate proved crouch but failed landing: actual visible shoe penetration min -0.22489m. Rejected. Corrected with source two-bone IK on actual shoe samples (bounded actual applied maximum 0.064692m, allowed correction .075m), restore simulation pose before every fixed tick. New packaged source proof on two distinct exact immutable CC0 actor GLBs (female a3ba3205... seed3325628955 and male 962ed516... seed3074300917), 141 evaluated physics frames each with 8 real source-rendered 540×960 images each. Both crouch .82, hip lowering .27216/.27680m, root jump rise .26125/.26109m, 14 airborne frames each, same identity through all poses, return to ground, all-phase min visible gap -.008966/-.008865m, max planted .008966/.008842m, minimum sampled actor depth visibility .998693/1.0, no errors. Actual 3 consecutive native female landing ticks 106–108 (two airborne, then grounded landing), H264 1080×1920/30, decoded all, SHA256 `889c88704473ecd246dc8df2b866854dc7389c24433c195caae4817efb85c946`, min gaps .15415/.06731/.00801m with 100% visibility each. No music, voice or simulation of harmful actions.
- Source proof and validators added as standalone; no general automatic jump/crouch script route until explicit supported planner and real public output verifies. 30 Python / 32 JS tests pass. Actual quality still stylized/non-premium; body lighting/hair improvement remains.

### Script-derived stationary route and appearance guard — 2027-01-02 10:24 IST
- Narrow lab-only plain-script route: explicit solo adult, dry daylight forest,
  stationary crouch → stand → jump, three semantic caption cuts. Example:
  "Subah sookhe jungle mein ek aadmi jhukta hai, phir seedha khada hota hai,
  phir uchhalta hai." English equivalent and a few Roman Hindi spelling
  variants are supported. The exact parsed story clock is 205 frames
  (97/48/60), events 20/107/155 and one immutable group. Unsupported action,
  child, crowd, wet, moving jump, sitting and arbitrary mixed actions fail
  closed rather than showing ordinary walking. This is not unrestricted story
  understanding. High-detail textured lead mandatory; no one-off scene asset.
- A new 1.83m actor e8caddf21f9e737e exposed the fixed 0.075m IK correction
  bound in the actual sampled forest at -0.0771577m. Isolated plane and
  fine-grid runs did not reproduce that exact discrepancy; no claim they did.
  Height-relative correction limit retains the same proportion 0.075/1.70
  with hard cap 0.085m (actual new profile 0.0807353m), while actual visible
  sole penetration and planted limits remain unchanged. No tolerance is widened
  for final ground contact. Three distinct skinned profiles passed all 205
  ticks on the isolated fine grid (not a cinematic render). Earlier fixed
  standalone source retains its exact default. The earlier full-forest native
  3-frame range [171,174) using prior appearance passed with exact sample
  visibility 1.0; output SHA256
  ffe092ac41d2ccaa7ea6fb5a9236ef2eb899b8045c55063a3b7465669e38a52c.
- Original source hairstyle short03 visibly hid one eye. Six actual
  GLB hairstyles on the same face, front and side 540×720 renders, showed
  short04/short01 clear eyes; old face geometry and cloth preserved. Versioned
  clear-eyes-v1 maps only the problematic style for new stationary stories
  (seed chooses short04/short01), retains previous plans without the flag, and
  uses less glossy skin/hair and modest local fill in this route. No source
  hair distribution or borrowed portrait media. Procedural buzz is a valid
  source paint overlay, not a missing catalog asset.
- The sparse hillside and pine bar-like branch silhouette were rejected.
  Added 46 actual licensed tree instances behind the stationary pad (mostly
  beech and some birch, not front-camera occluders), 9,000 additional rooted
  grass clusters, 18 actual terrain probes max delta 0.001492m. Total 439 trees,
  42 ferns, 5,211,994 vegetation triangles, 6,500,569 actual wind vertices.
  Old gait/moss/historical defaults unchanged. Distant terrain and face
  realism remain stylized/non-premium.
- Final exact script-derived plan
  dd6cbcdffcd45d36ae98290979efad6a87a157b0a6611c379c6ad25fd033b7c2,
  independently generated GLB SHA256
  77cd1be112da3acd54b8299c38d4cc625f8884ea0b28a43a48cd4a11e890d8ba.
  Actual sample render at 0/35/52/127/160/170/178/204 (540×960);
  all 205 sequential physics ticks evaluated, eight real depth visibility
  ratios 1.0, min sampled sole -0.007383m, crouch .82, hip drop .3039m,
  airborne sample root .32118 vs baseline .12m, landing and final ground
  restored. Full-frame contact and final movie remain public-run checks.
- Shard gate checks actual immutable actor digest, 205 complete ticks,
  frame-level crouch/jump/landing/ground data, quantized rig pose signature
  and preceding-boundary fingerprint, actual depth samples, and terrain
  evidence. Landing sound is original generated noise placed at the actual
  first landing tick, not source recording or musical soundtrack. No voice.
- New research candidate: MIT ZyFou/ProceduralTerrains source
  c3c3920fde535384630402187562c27f38deb8e5, exact WebGL peer three 0.185.1.
  Its CPU sample heights approximate GPU terrain rather than exact collision.
  Isolated runtime-only source, no external materials/imagery, attempted
  SwiftShader render; no first frame within two minutes, stopped to conserve
  CPU. HELD; no source/art imported. Consider simplified distant-only shader
  or independent baked terrain next, not an approved physics surface.
- Final appearance native [174,177) three consecutive landing frames and
  independent native [177,178) next-frame shard both passed, exact H264
  1080×1920/30fps with full decode. SHA256 respectively
  c6183fd3570e44f67d35c68c086645ca1aa70d91abfd815bfa9babd9f02cd8df
  and 012a5d6ecd634bc87a6367026b7a8de6ca603a59e98ce1a963203e0a04ab3958.
  All four actual depth samples 1.0, visible planted gap <=0.005964m.
  Independent replay of frame176 matched the prior actual rendered rig
  SHA256 aec78f0cc85ac1af7c10f93cab2fc873b55ce325c934cc96b1c67fd51074a632
  exactly; this verifies a real landing shard boundary, not all future
  transitions. 36 Python / 32 JavaScript tests pass; full public 205-frame
  proof queued by dedicated lab workflow after source-only integration.

### 2027-01-02 — targeted landing replay and adapted curled grass
- Public run 53251083096 completed all eight 205-frame shards, but the
  final join rejected one seam (174→175). The seven-boundary audit found
  six exact matches, one mismatched rig; the old join remains rejected.
  All 205 physics ticks passed ground/crouch/jump checks. Reproduction:
  raw sole heights differed by about 0.02128m and 17 quantized rig
  components differed between rendered sequential and skipped replay.
- Fix: in full-skinned-v2, refresh the full skinned model matrix at every
  physics tick before sole measurement/IK. This makes skipped and
  displayed ticks identical. Preserve legacy-v1 for immutable older plans;
  version the planner/world key as backdrop-v2. Fourteen real sampled
  frames (10 sequential, four independent replay) at 540×960, evaluating
  all physics ticks without rendering the others: exact boundary pose
  equality, exact same-frame pose across replay, zero quantized mismatch;
  frame174 planted sole gaps .001189/.001116m, correction .079154m within
  .080735m limit, all sampled depth visibility 1.0. No full public rerender
  or joined-video claim.
- Adapted MIT GrassSystemThreeJS circular blade curl, normals and wind
  shader to seeded exact triangle terrain roots and path/actor clearance.
  First sparse proof rejected; adjusted cluster size, subdued colors and
  backdrop placement. Eleven actual comparison samples (five existing
  baseline frames reused, six candidate frames); 263026 blades, 110 tile
  draw groups, 132 independent raycast checks, max error 4.44e-16m,
  foreground clearance .180036m, 55458 backdrop blades. Pose arrays
  unchanged and sampled depth visibility 1.0. Triangle draw cost +0.62%
  on sampled frame0. Improvement is incremental, not premium completion.
- Auto stationary route ground_cover=curl-v1 validated directly on one
  native 1080×1920/30fps H264 actual frame174, full decode, SHA256
  db3558f6da6662f194dac643b099568d929fbbc11d8f23b0bb29ae7dfe2586a9;
  same frame pose digest 12ce838d395c3943d0e290a6bc6c5cec0e266c8c06b00f77d2ad705155daa706,
  actual actor depth ratio 1.0 and exact-root metrics unchanged. Twelve
  total real feature comparison samples including this route proof.
  Old plans without ground_cover remain supported. 37 Python / 34 JS
  tests passed. Source-only quality lab integration; main untouched.

### 2027-01-02 — directed camera motion (targeted proof)
- MIT idea-to-3d cinematic director mechanism adapted into pure shot_camera:
  spherical focus-relative camera pose, eased push/arc/pull and one stable
  offset selected over 13 samples; all shot frames also validated against
  exact rendered terrain triangles and conservative full-body jump envelope.
  No per-frame emergency angle switch, no source actor/media, no mutation
  of physics cast during planning. Strict per-frame Python camera evidence
  and per-shot offset/focus consistency across shards.
- Exact generated plan 19e187e505edcf6ae34d1f036321a6a5960d8f8eb6e7dafb6b69f7301b160dc3
  stationary camera_version=director-v1; legacy plans unchanged. Ten actual
  representative frames 0/35/96/97/127/144/145/160/174/204, 540×960,
  all 10 recorded depth ratios 1.0, full 205 tick physics, exact pose
  equality at five shared baseline frames 0/35/127/174/204. Distances
  push 5.45→4.5m, arc 4.9m (-18→22 degrees), pull 4.55→5.6m. Each
  actual sampled shot selects zero rescue offset; unit test deliberately
  obstructs center and validates stable alternate, all blocked fails closed.
  Full shot contact and visual check pass. Native independent frame127
  H264 1080×1920/30fps one frame, full decode SHA256
  3ecb3650c4a6d3b639e2f2db8abf3999706ca329352965681a4645540d88d039;
  identical preview/native actual camera proof and exact rig pose SHA
  c00a523f003f709154f62d4250d641d68374128e6f998782c39acd2cdfd7769c;
  actual depth visibility 1.0. Eleven total rendered samples. 38 Python
  and 37 JS tests pass; source-only integration, no full movie rerender.

### 2027-01-02 — distant mountain relief and rock-layer surfaces
- Combined thermal erosion flux/apply mechanism (MIT terrain-erosion-simulator)
  and slope/height layering mechanism (MIT THREE.Terrain). Adapted to the
  existing deterministic mountain terrain, leaving the complete near
  collision corridor bit-for-bit unchanged; no alteration to existing
  actors, gait, forest, vehicle or other route. 145×141 CPU grid, 4m spacing,
  12 conservative iterations and an explicit distant-only fade. Seed
  671492: mass error 3.0268e-9, 46590.76 exchanged height units, peak raw
  relief change 13.9365m, 2.2762m max change in seven representative
  far samples, 20 unchanged near-height checks, 27 independent mesh
  raycasts. Far terrain is visual-only; analytic heights are not claimed
  exact between coarse far vertices (sample mismatch max .4406m).
- Five original baseline + five erosion-only comparative views; early
  regular rock tiling rejected, replaced by dual-scale warped triplanar
  slope/height rock blend using existing CC0 maps. Five final actual
  540×960 views; render triangle counts exactly unchanged at matched
  camera. Distant silhouette and rocky slope definition improved; still
  stylized, not top-quality photorealism. Final gate used five baseline,
  five final views and one native render. No full-length rerender.
- Automatic new actor-free dry daylight mountain shots select
  thermal-slope-v1; older plans remain valid, route refuses unsupported
  actor/weather/version combinations and shard validation checks exact
  reported relief fields. Script-derived plan
  8c406e9c0119a043d32c6c5963b05eb3cf489b6225e14b68dd25698eceeb3270,
  different seed 1043709334, native independent frame45 passed full decode
  1080×1920 H264 at 30fps; SHA
  7722a38ca70a96ce46560ec6b9a7bc2fb2b85d265ba8d68c7e1d349d8621ab40,
  mass error 3.0268e-9, peak relief 12.0852m. Existing 38 Python and
  two new route tests passed; 44 local JS tests including isolated vehicle
  and relief experiments passed. Only tested terrain modules included in
  lab source integration; newer car candidate held pending actual proof.

### 2027-01-02 — bounded civilian road motion and coastal wave route
- MIT procedural-city segment marking adaptation + CC0 generic evsedan24
  from standalone pinned Blender generator. Source build twice generated
  identical SHA 0f8b30a486b6885db3a75877b82201471c5306be255e1a7484456ccc5165293b.
  Official binary checksum pinned, one asset artifact transferred to
  independent shards; public runner provisioning is not yet claimed.
  Replaced toy preliminary car; actual four wheels, real turning wheel
  transforms, steering metadata, suspension and raycast vehicle. 120Hz
  fixed physics, deterministic zero steering straight central road route.
  Rendered curved distant extensions with exact triangle interpolation,
  independently raycast at ten points: mesh lift .0449996–.0450001m.
  Outside the 98m flat central collider extensions are scenic only.
  Original 12 brake trial samples, all 151 ticks 4 physical contacts;
  travel 5.8851m, peak 2.7978m/s, final .0679m/s, visual max gap .001711m,
  physical max .002626m. No passenger or driver claim.
- Optimized source glass reflection/alpha instead of costly full-scene
  transmission, source material isolated, native shadow map 1024.
  Ten final actual 540x960 drive samples at a different deterministic
  script seed 3084314759, all 151 simulation ticks four contacts;
  travel 10.4713m, peak 4.0154m/s, visual worst gap .000645m, physical
  .000645m, 6.15–6.45M renderer triangles (earlier transmission
  ~9.65M). Distant road continues around hillside, no abrupt road end.
  Final 10 samples + two independent native views verify route.
  Exact 1080x1920 30fps H264 frame74/75 hashes
  19e610491c162393729116a9b7942b8a601cb1c0f6659065f2396dec1c476b99
  and 851c0848a118bcb1b6ab59f9643e54940372dea86e1bb006910c5bf06dd39481;
  exact previous-pose digest at caption cut (frame74→75) matches.
  Native render times 83.11s (other tests concurrent) and 45.82s.
  This is a real reusable generic exterior drive route, still stylized,
  not premium photorealism or arbitrary driving/stunts.
- MIT water-three-js spectrum / surface-inversion adaptation + original
  coastal scene with licensed CC0 fishing vessel. Trimaran candidate
  rejected visual QA. 12 seeded harmonics, target significant height
  1.3m, nonfolding bounded Gerstner field. Ten final real 540x960
  frames across five seconds; 151 output-state samples from 60Hz
  fixed-step wave-following controller, 8m prescribed travel, max
  heave tracking error .16066m and actual independently raycast
  wave mesh interpolation gap .002411m. 15,105 ocean vertices,
  approx 58,466 triangles total. Original sky, distant island
  geometry, water shading/contact foam; no music/audio. Bounded
  hydrostatic wave-following approximation, not a full CFD or physical
  thrust calculation. Model and water visually checked.
- Different script-derived seed 2290776632 native independent frame
  60/61 both full 1080x1920 H264 30fps, SHA
  39b28ffc76da9ea588065863c921ec289fd8053e27ffbceb8e7d300a9f2e9379
  and e0ff3d5aea5f678c4819f612cefd4966b3b13b257f68eb9489c7509f0d6478cf.
  Predecessor pose digest exact between independently replayed shards,
  max rendered wave support discrepancy .000824m. Native render times
  5.73s and 4.66s. Neither this nor the car route claims arbitrary
  weather, real historical identity, ship sinking, people/driver,
  or universal scene coverage. Old routes remain valid.
- 47 Python and 49 JS tests passed. Script-only narrow routes,
  immutable preparation, per-frame native evidence & cross-shard
  continuity validation. No full-length public video rerender.

### Official Blender vehicle build parity (2027-01-02)

The public-runner generated CC0 sedan SHA-256 92d5e1b8768f5c36b2d72daf867ca59656b71b9cce8e8b1aedf6f8c5ec877a7e differs from the independently verified Debian build only in nine floating-point buffer views and one accessor bound (maximum normal difference < 0.0001; position differences <= 1.2e-7), identical nodes, meshes, materials and texture bytes. Exact artifact from public run 53263195909 re-rendered at ten representative frames and all 151 physics ticks; all ten decoded JPEGs pixel-identical to the prior proof, four contacts every tick, travel 10.47133396 m and max rendered tire gap 0.00064481 m. Only the two exact verified hashes are allowed; a single immutable per-job asset hash must agree across every shard. Unknown output bytes remain rejected. Public native smoke is a separate gate.

### Temperate distant forest stands (2027-01-02)
- Audited MIT SeedThree forest-scatter cell hashing and patch-weighted stands, adapted to the existing WebGL renderer and pinned WeedsJS 3D conifer/oak geometry. No external image, model or billboard. Explicit forested/green dry daylight mountain shots only; barren, snowy and tropical requests do not select this temperate feature.
- Deterministic 6.9 m jittered cells, canopy patch noise and slope/elevation density gates, outside the established trail/near terrain, away from existing tree roots. Each new tree sits on the rendered terrain triangle grid, with independent raycast verification and a bounded 1150-tree/900k-triangle budget. No new actor navigation collision claims; actor-free scenic route only.
- Five actual baseline views plus ten actual new 540×960 views at two seeds 671492/1043709334. 1044/1150 added 3D trees, 506492/560568 triangles, two species, 25/25 actual raycasts, root residual 8.72e-14/1.02e-13 m, near ground unchanged, deterministic layout signatures 452e22ee/3c29b899. Visual comparison shows less bare mid/far hills, with intentional clearings; incremental quality, not photorealism. Geometry budget, seed variety and actual roots pass.
- Native independent full-resolution sample: script “Subah pahaadon par door tak hara bhara nazara hai.” frame 45 (original 108-frame shot clock), 1080×1920 H.264 at 30fps, full decode succeeded, SHA-256 `9263539fdb399dba3cc25b2cd57224bd401ba3a2f6f3f24ba277091d04b4a31e`. Native stand evidence exactly agrees with seed 1043709334 preview; 3 existing rock features unaffected. 50 Python and 51 JavaScript tests passed. No claim of near-hero tree photorealism; distant mesh detail is bounded.

### Aerial mountain camera and textured midground (2027-01-02)
- MIT dollycurve cumulative arc-length and binary inversion, adapted to distinct original push, arc and pull camera paths with independent look targets. Full shot frame clock preserved; speed <= 7.05 m/s, 24 m minimum terrain clearance, independent rendered terrain ray checks. Camera only for explicit scenic/aerial requests within dry daylight actor-free temperate mountains, not walking/character or ground-level requests.
- Existing exact CC0 Tevy tree/fern kit is enabled in the near and middle scene; the far procedural stands start beyond 120 m depth and avoid all textured roots, reducing visibly polygonal nearer trees. No new asset type/source. Three separate seeds 671492 / 1043709334 / 172394831, four rendered poses each (12 actual 540×960 frames, 324 path ticks), each 196 textured trees, 668–785 procedural distant trees, min terrain clearance 29.1812 m, max step 0.233491 m, 24.9667 m distance per 108-frame shot. Independent ray error < 1.3e-13 m. No generalized canopy collision/photorealism guarantee. Visual improvements over untextured aerial, high-poly bounded by explicit scene intent.
- Native independent 1080×1920 silent H.264 30fps shard frames 45 and 46 on same 108-frame script “Subah pahaadon par door tak hara bhara nazara hai.” Same path hash 12340344 and exact stand/texture counts; adjacent actual eye step 0.2333084 m. Native MP4 SHA-256 `04f37e49504a51330d82926c0821393834599118eea97fd74d03327b6d361e10` and `b7e6e3127e7ac5cfe72cb08069248b8aa934cc4416212ed90362f09f336d106f`. Local software native render 58.49 / 53.27 seconds per sampled frame including setup; full performance not established. Plan signals exact CC0 Tevy provisioning and per-frame render/join contracts reject altered path, wrong frames, ground clearance and seam speeds.

### Generic mountain waterfall (2027-01-02)
- MIT Water World gravity-timed layered sheet and independent ballistic drop method, original seeded continuous mountain cliff/basin, upstream feeder, 1,200 falling droplets + 420 ballistic rebound droplets, rippling pool and local foam, exact CC0 Poly Haven Rock 3 textures and four pinned Tevy tree models. V9 geometry chosen over visually worse disconnected scan panels, cylindrical buttresses and broken reflection experiment; none of those held variants are integrated. Current scenic appearance is an illustrative improvement (not yet photoreal).
- Ten representative actual 540×960 frames across two independent seeds, 302 total tick records. Seed 671492 / 1732887418, fall height 18.40 / 18.75 m, gravity flight 1.93682 / 1.95515 sec, impact speed 19.00021 / 19.18007 m/s. 135 vertical ground probes each, min clearance 2.53008 / 2.46000 m, 117 actual front mesh raycasts each, min front gap 1.58018 / 1.58819 m, rim gap .57084 / .58803 m connected by feeder, bowl depth 2.70978 / 2.46000 m. 168 / 155 textured rooted trees, maximum .025 m embed. Independent actual Float32 particle-position error <= 9.537e-7 m, rebound height error <= 2.981e-8 m. No CFD, true reflection, human interaction or named waterfall claim.
- Script-only generic actor-free dry daylight mountain waterfall route; rejects people, tropical/ice/night/storm/named examples when waterfall is explicit. Two independently rendered native 1080×1920 H.264 30fps frames 45 and 46 from the original 86-frame script “Subah pahaadi jungle mein jharna behta hai.” Frame45 pose SHA `7fddebcb5feac124bfd3261611e9804058c3578c81a31552571659fc33cabac0` exactly matches next shard previous pose; frame46 `b1d3a874e26255e48090125c93d9dc9e01fb90d13e8ea4e38c4a1a3575181639`. Native MP4 SHA `ee956c6566f170f1a28c1b75570312238e22a42ce3d8b0cbd09e578714634bcc` / `2e9422da0d9ee6845dc6095f28d34dc4cb8235aa37eace58ff21d695323501b3`. 55 Python and 56 JS tests passed. Original production workflows unchanged.

### Generic mountain steam railway (lab candidate)
A script explicitly requesting a moving civilian steam locomotive in dry daylight mountain scenery can select `steam_rail`, e.g. “Subah pahaadi ghati mein bhaap ki train chalti hai.” The original 60 Hz bounded traction calculation drives ten source model wheelsets, two crank-coupled rods, and an original smoke effect. One continuous rail world is limited to 151 frames. Native output is 1080×1920 at 30 fps; each frame preserves all intervening 60 Hz ticks, and shard joins require the exact previous pose and physical step. Source assets are three immutable CC0 Tevy GLBs, pinned and verified in the renderer; source provenance and MIT notice are in `rail_provenance.json` and `licenses/vibe-train-sim-MIT.txt`. This is a generic illustrative straight-track scene, not a named train, accident, full valve gear, curved rail, braking, or certified railway dynamics. No source footage or music.

### Selective daylight valley mist (lab)
Explicit misty forested mountain panorama wording, e.g. “Subah dhund bhara pahaadi jangal ka nazara hai.”, selects `scenic_mist=valley-density-v1` on the existing verified scenic route. Clear/negated, rain, snow, tropical, actor or incompatible prompts do not receive this shader. The same camera, trees and terrain stay intact. Source provenance `scenic_mist_provenance.md`; 6 A/B pairs plus raw control were actual WebGL renders and clear control is pixel-identical.

### Civilian regional turboprop over a hilly coast (lab candidate)
Explicit generic clear daylight regional turboprop flight above a hilly coast selects `civilian_aircraft`, e.g. "Subah pahaadi samundari tat par regional turboprop udta hai.". The exact CC0 Tevy v1 model has 64,325 triangles and animated authored propeller/control pivots, with original bounded 60 Hz cinematic motion, deterministic 151-frame limit and per-frame actual pose evidence. The three gear assemblies are visually omitted in cruise with source doors closed; no simulated gear folding, cabin, named aircraft, accident, or flight-performance certification. Source pin and license in `turboprop_provenance.json`.

### Historical market fabric (lab)
Explicit fictional empty medieval market in dry daylight with hanging banners or awnings selects contextual `market_cloth` instead of the generic street. Existing audited historical buildings, paving and distant hills plus original stalls and fabric; 12 actual previews across two script-derived seeds, 3,816 stall physics tick checks, 68 anchors and 32 contact feet verified. No crowds, garment, indoor curtain or actual named market claim. Exact scope and proof in `market_cloth_provenance.md`.

### Optional realistic stationary adult gestures (lab)
Verified Rocketbox adult cast: five distinct textured real-proportion models (three male, two female), selected deterministically per script with optional batch exclusion ledger; same compatible actor keeps exact model/animation identity across shots. Only explicit adult waving/talking in a generic dry daylight forest selects this route. Mixed unsupported actions cannot silently switch the same actor to a different rig. 15 actual representative views, ten pose/clip combinations, 1,345 mesh-ground ticks, planted support error ≤9.36mm and exact independent seek. Source gestures/fingers are authored animation; no lip-sync, walking, real likeness, or universal character action claim. Native one-frame 1080p smoke and public exact selected model/animation preparation supported. Source pins and credits in rocketbox_pins.json / notice/. No downloaded binaries committed.

### Held-cup interaction (lab)
An explicit adult already holding/sipping from a cup in a dry daylight woodland selects the verified Rocketbox held-cup clip, e.g. “Subah sookhe jungle mein ek aadmi cup se peeta hai.” Two exact compatible adults (one male, one female); intersection of supported clips prevents changing actor identity mid-story. Original hollow cup/rigid hand attachment, actual deformed hand mesh contact and rim-to-head clearance checked in source motion. 10 contextual actual frames and 182 continuous native source-window contact ticks; independent 12-frame/332-tick calibration also passed. No literal pickup, fluid, or lip-sync claim; see rocketbox_prop_provenance.json.

### Optional distant fir stands (lab)
Explicit generic conifer/fir daylight mountain panorama selects the textured layered LOD2 fir species, leaving near Tevy trees and broadleaf/default unchanged; explicit mist takes priority until combined proof. 12 actual A/B frames across two seeds, same terrain/camera/roots and stand placements, distant stand triangles 22–24% lower. This is measured geometry reduction, not a universal speed or photoreal claim. Source-only deterministic MIT vegetation generator exact pin and proof scope in far_fir_provenance.md.

### Nonrotating Schwarzschild disk (lab)
Explicit generic nonrotating black hole and accretion disk wording selects actual normalized ray-integrated light bending, rather than a painted flat ring or unrelated space clip. 10 actual low-res preview frames, 110 GPU ray probes vs independent CPU reference incl critical capture/escape. Source MIT exact source and notice in schwarzschild_provenance.md; generated starfield and original camera, no external media. Science illustration label, no named black hole imagery or guaranteed astrophysical observation. Space route intentionally silent.

### Closed cabin door knock (lab)
Explicit generic adult woman knocking on a closed woodland cabin door in dry daylight selects the verified stationary Rocketbox action. Two exact female models only, shared identity across all eligible shots and clip capability intersection; 12 actual contextual frames, 190 ticks, actual panel ray contact ≈1mm, door knob clearance >296mm, body clearance >50mm, opposite hand clear >475mm. Original woodland facade/roof/textured wood door; no door opening mechanics, male action, general collision guarantee or lip-sync. Exact source pins and evidence in rocketbox_door_provenance.json.

### Realistic adult woodland walking (lab)
Explicit compatible adult walking on a dry level woodland trail selects authored Rocketbox walk (Male_Adult_01 / Male_Adult_12 / Female_Adult_01). Uses exact source root stride, 30Hz pose/ground ticks and bounded median contact correction, not constant in-place camera motion. 12 actual frames across two layouts, 543 ticks and 17,595 same-contact vertex pairs; P95 measured slip <=.610mm/tick, cumulative contact/root correction bounded (female .333m over 7.6m; male ~.036m over 6.1m), measured source displacement retained. Same actor can perform verified compatible cup/knock/talk/wave shots without a rig swap; incompatible contexts held. No perfect no-slide, slope, arbitrary run or full physics claim. Exact source evidence rocketbox_walk_provenance.json.

### Generic civilian city bus (lab)
Explicit quiet dry daylight urban bus route, generic and actor-free. Exact CC0 Tevy non-step bus, detailed residential/shop/shelter/lamp and beech models pinned. 10 actual rendered samples over 2 seeded city layouts, 602 fixed motion/contact ticks; independent max actual wheel/steer quaternion error 4.22e−8rad, actual tread-ground gap 5e−8m, visual suspension travel ~27.5mm, source steering ~.112rad. Ideal rolling/Ackermann and illustrative spring correction, not certified mechanical simulation; no driver/passengers depicted or named city/incident. Source and asset pins city_bus_pins.json.

### Explicit distinct-source cast batch planning
Optional plan-only workflow `NEXUS - Explicit distinct five-script cast planning` accepts JSON object of up to five script IDs/texts. The actual eligible exact Rocketbox asset IDs and SHA-256 hashes are allocated across the batch, constrained clip sets first, no same-source duplicate, and each script keeps its original actor profile and compatible clip source. The entire batch is held if it cannot allocate distinct verified source assets (e.g. two male cup-only scripts); it never silently recasts. CLI `python -m three.distinct_cast_batch --input scripts.json --output new-dir` from motion/ writes immutable per-story plans and source ledger. This is a planning artifact, not five full video renders, and does not assert uniqueness across unrelated individual jobs with no shared ledger. 21 unit/real planning tests passed.

### Generic civilian ferry candidate
Explicit calm daylight coastal car ferry cruise selects civilian_ferry, e.g. Subah shaant samundari tat par car ferry chalti hai. 151-frame cap, 15-frame native shards, exact CC0 Tevy vessel and existing ocean spectrum; ideal cinematic wave support and authored propeller/radar pivots, not certified marine dynamics. No actual vessel, passengers, loading, docking or weather.

### Generic female cyclist candidate (standalone illustration only)
Explicit quiet dry paved mountain road daylight generic female cyclist selects bicycle, e.g. Subah shaant sookhi pakki pahadi sadak par mahila cyclist chalti hai. One standalone same-world scene only, no story cast/reuse or unique character claim. Exact CC0 rider/bicycle plus shared 13 immutable Tevy tree/fern LODs and actual PBR roadside foliage; original fixed tick rolling and two-bone IK, actual skin contact; no authored cycling clip or physical dynamic balance certification.

### Generic historic wooden horse cart (standalone illustration only)
Exact generic dry daylight woodland dirt-road wooden horse cart selects horse_cart; smoke: Subah shaant sookhi jangli kacchi sadak par lakdi ki ghodagadi chalti. No driver/rider, named event or recurring cast; no collision/force or scientific animal biomechanics claim. Original four-beat source weighted hoof contact controller, separate authored cart X-axis wheel pivots, validated hitch geometry, weathered CC0 timber, curved actual terrain-following dirt road continuation, distal pinned tree/fern dressing, and full-fit swept-source-bound camera. Maximum 151 continuous frames, no mixed scenes.

### Generic civilian articulated construction hauler
Exact standalone dry daylight graded dirt-road turning exterior, smoke: Subah shaant sookhi kacchi sadak par articulated dump truck mudta. No operator, dumping, load, named event, recurring cast or force dynamics certification. Exact CC0 source hinge/wheel/ram parts, original bounded planar articulated steering with differential rolling and disclosed small rear tandem scrub. Actual terrain, road contact and representative full-fit visibility evidence only. Maximum151 continuous frames.

### Generic civilian fixed-trim sailing yacht
Exact daylight calm coastal sailboat cruise, no crew, cloth simulation, tacking, motor, docking, named event, real navigation or CFD. Original linear wind-drive/heel and five wave supports, true source set-only sails, source waterline. Maximum 151 continuous frames; representative full-fit and ray surface evidence.

### Fictional civilian orbital visual illustration
Exact generic civilian satellite around fictional blue planet only. Exaggerated arbitrary scale and time, original visual orbit and decorative spin, fixed authored deployed source shell, fictional procedural planet and constant camera. No real orbital, mission, communication, navigation, targeting, guidance, named spacecraft or operational claim. Maximum151 continuous frames.
