# Dormant F01 motion candidate

Exact fixed female adult F01, woodland layout 671492, dry daylight, single
shared world. 152 ticks at 30FPS (approach 0–28, stop 29–81, left turn
82–151). This candidate does not register a planner/production route or
authorize other actions, cast, locations, or scripts. No chair/table/door
or generic motion claim.

Pinned MIT Microsoft Rocketbox upstream commit
0943055db6ec570bcef9f2c8b41c9e5467c808f9, Three GLB conversion release
v0.3.1 at f0203b991d1ec3267fd05284efdf3f16c5f256f5; retain existing notices.
F01 model SHA 7babb8654de360c819570a4e0ebf81484e23e81b00811f5ecd22917986fa83e7,
female motion SHA 325d452b39c233d428043fa6ba1b9a17338217e5a92532fdf411c66e390c2a76,
existing CC0 environment exact pins. Model actual 8732 triangles, 80 bones,
5563 skinned vertices, distinct female face/body/hair/clothes.
Researchers had checked Rocketbox, KinemIQ/Quaternius and avatar-studio;
only exact Rocketbox native F01 motion chosen.

Previous 12 actual 432x768 previews inspected; no new raster in current
rerun. Current shared cast/prop/environment/transitive source snapshot
verified exact complete 152 rows, 6 seeks and metadata equality with
approved prior proof (canonical SHA cae396e72383c07a25dda053c0edc1f87885b9bcc2ec2f913d910fdfb33378dd).
29 source/vendor files and 11 assets bound in candidate manifest.
The correction of stale inherited top actor comment leaves every
executable byte unchanged.

Authored right turn rejected because 54mm contact skating. F01 left turn
passes with bounded anatomical IK toe lift up to 35mm stop/right foot,
20mm turn/left foot. Actual foot evidence: 10,387 common vertex contacts,
P95 1.35mm/tick, max22.41mm/tick, min13 contact vertices.
Actual mesh bounds and static measured environment AABB clearance
throughout all 152 ticks, no penetration; conservative nearby foliage box
collision screening, not general self/crowd collision simulation.
Approach 1.422m, actual pelvis heading turns +89.998°. Largest source
toe swing 17.095cm/tick and 0.4924rad/tick during liftoff, explicitly not
planted slip. Two authored seams <0.193mm world joint position difference.
Background visually modest, not high-end forest.

After existing vendor/assets provisioning (exact F01 avatar and female
animation package plus rocky trail, aerial grass and Tevy trees), run:

    python motion/three/verify_native_female_approach.py --output /tmp/f01-world.json.gz

Optional explicit Chromium executable via --chromium. Python dependencies
Playwright (with Chromium) and numpy. Fixed local page, all network except
loopback/blob/data aborted. Verifies source closure before native load,
actual asset byte integrity via existing source loaders, exact canonical
native state equality, deterministic seek and no raster. Independent
current source rerun passed with portable named page, using 0 new rasters.
No production routing/smoke workflow supplied.
