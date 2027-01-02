# Generic civilian historic wood cart: source and narrow proof

Exact source pins: `carriage_pins.json`, `carriage_wood_pins.json`.
Grab3D Arabian Horse rigged (CC0-1.0) 300,000 triangles and 53 joints,
publisher discloses AI-assisted base mesh/texture and automatic rig/clips.
The original source Walk clip is **not used**: weighted hoof vertices float
up to ~0.37m and have incompatible source slip speeds. Original deterministic
four-beat fixed animation table has 84 unique poses at 60Hz with .62m/s
straight travel, 1.4s walk period, .66 stance duty and .17m smooth swing.
Source bone translation lengths retained; local pitch joints solve actual
source weighted sole locations and preserve hoof orientation. This is a
bounded visual locomotion controller, not a biomechanical/force or pulling
simulation certification. Original authorship of the correction and rig
transform table is NEXUS adaptation, not an imported new gait clip.

Grab3D Horse Cart CC0-1.0, exact 15,232 tris; authored separate left/right
wheel hubs radius .62m around local X, fixed body/shaft alignment. Source
wood cart is lightweight originally stylized; retained shape, exact geometry
and cargo. Six welded-disconnected parked support-stand components removed
(648 of 8,128 original body triangles), preserve 3,376 body wood triangles
and 4,104 other body triangles plus exact wheel/crate/tailboard meshes.
Original UV mapping adapts wood to exact CC0 Poly Haven Fine Grained Wood
by Rob Tuytel (albedo/normal/rough actual provider MD5 plus SHA256 pins).
No imported music or sound.

Measured source shaft section: radius .045557284m, tug ring inner .047m,
clearance .001442716m, 40 actual retained triangle section points each side;
actual centers ±.432, .8505, -.06 remain attached. Separate original fitted
leather breast collar, girth, tugs and head halter; real actual model
attachment, no driver or reins operator. No named event, person, recurring
story cast, dynamic force/collision or broad animal biomechanics claim.

Full-fit camera verifies all exact animated subject bbox corners within .86
NDC. Actual verified tree/fern/trunk InstancedMesh geometry transformed per
instance; expand by .35m for wind; reject any projected continuous swept
source mesh AABB crossing subject frame before far depth, or lens within
source bound. Conservative visibility gate, not pixel-perfect triangle
visibility certification; verified visual samples remain necessary. Existing
shared Tevy forest source manifest 9efe74b541dc68232b029e750013d83c7160960683712d536103670c41c89525.
Maximum 151 continuous frames, generic quiet dry daylight wooded dirt road
only, no mixed story route, no arbitrary animal/vehicle behavior.

V6 background adaptation: reuse already verified original road_extension.mjs
curved roadside grade/triangulated terrain interpolation. Original central
98m dirt collision plane/gait/wheel contact unchanged. Extend from z=+24
and -74 by 140m each, 141 rows ×9 cross sections, 2240 triangles per extension,
actual zero-height join row and continuous same dirt-source UV mapping.
Independent seed substream adds 110 low-LOD grounded hillside trees and 72
distant actual fern models beyond z≥18 or z≤-40 only; no near planted tree
or near-contact geometry replacement. All new instances use the same exact
verified CC0 Tevy source hashes and actual terrain triangle raycast anchoring,
not decorative images. Existing full-fit swept camera remains unchanged.
