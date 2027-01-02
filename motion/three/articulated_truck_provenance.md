# Generic civilian articulated transport hauler
Exact CC0 Tevy Articulated Dump Truck v1/lod0 source SHA in
articulated_truck_pins.json: publisher 47,410 submitted source tris,
24,494 unique indexed tris with shared wheel geometry. Six authored wheel
pivots (source exact radius .829999864m), front_frame source hinge,
source steering ram barrel/rod pairs. Source wheel hubs sit .03m below
actual tire radius; raise model body datum .03m to exact physical road.
No operator, payload, dumping, named vehicle/event, weapons or broad
photorealism/simulation claim.

Original independent planar fixed-tick kinematics: 5s at 2.8m/s, 14m
virtual rear tandem center travel, smooth articulation 0→.19rad→0.
Source front axle distance A=1.75m from hinge, rear virtual tandem center
B=3.45m from hinge, half track1.08m. Rear yaw rate
(V sin(gamma) - A gammaDot)/(B cos(gamma)+A) gives no front lateral
instantaneous slip. Six differential tire longitudinal rolling distances
integrate the actual axle motion. Rear rigid tandem virtual midpoint
necessarily has small disclosed lateral scrub (not four-wheel dynamic
force/slip certification). Original source steering ram world axes track
actual base/rod endpoints and maintain actual measured mesh overlap.
Bed/hoist closed, no tipping or loading animation. Actual road contact
is derived from transformed source tire mesh vertices and road ray every
fixed tick; exact source geometry, no fake wheel spin.

Reuse audited shared CC0 terrain textures, Tevy tree/fern manifest exact
SHA 9efe74b541dc68232b029e750013d83c7160960683712d536103670c41c89525,
original curved terrain-following road continuation and actual ground-
anchored forest kit. Wider graded vehicle shoulder requires original
near-LOD distance adaptation and deterministic actual rooted trees beyond
shoulder; no fake scenery. Generic wooded dry daylight transport exterior,
not a quarry/location, not photorealistic, no recurring actor. Representative
camera images full-fit and current-view actual instance-bound clearance
checked, not broad continuous swept visibility certification.
