# Dormant reduced-order current on actual local script stream

Original illustrative current kinematics, not computational fluid dynamics,
real natural river discharge estimation, navigation advice or rendered quality.
Consumes only the previously validated actual local stream mesh and its
actual terrain triangles; no water geometry or model changed. Every one of 73
cross sections measures five actual water-to-bed ray depths (365 true probes),
trapezoidally integrates width/depth area, and approximates wetted perimeter
from the sampled bed and end depths. Uses a bounded constant discharge Q and
uniform-channel empirical Manning SI estimate with chosen roughness and actual
slope; caps speed on a conservative subcritical Froude condition. The water
surface is illustrative and does not verify real boundary conditions or
far hydrological connection. Mathematical context: USGS *Hydraulic Principles*
(https://pubs.usgs.gov/of/1996/0226/report.pdf#page=15) and *Slope-Area
Measurement* (https://pubs.usgs.gov/pp/1617/report.pdf#page=60), which discuss
empirical uniform/gradually varied flow assumptions. Existing NEXUS river
current component provides the constant-discharge conceptual workflow; no
external code or material imported.

Deterministic seeded surface markers move along actual channel center arc
at bounded v=Q/A, fixed 30fps, lateral station held. Each actual marker samples
the visible water triangle for its Y. Markers exiting downstream remove
permanently, no restart/teleport. This is not fluid or wave coupling, and no
actual rendered marker or material generated. `renderAuthorized:false` and
`fluidSimulationVerified:false` always.

Three tests against pinned Three.js 0.187 and actual generated stream.
100.0742m centerline, 73 sections, 365 exact depth probes, approximate
Q5.9113m³/s, v1.381866m/s, max Froude.52733, max numerical Q error8.88e-16,
2,904 actual water intersections over 121 frames/24 markers, max increment
.0460622m. All actual marker Z and height decrease; repeated samples deterministic;
water coordinates byte-equal; small reach 720 ticks proves downstream exits
without respawn. No real-world hydrology or premium quality claimed.

Run `node --test motion/three/procedural_world_water_lab/current.test.mjs`
with existing exact Three 0.187 vendor module (optional NEXUS_THREE_MODULE).
Exact existing stream source SHA256 f14b36490a5098d3f04384750efae220fabe898f2ce13d42f5f33dc48e7efb75,
lab commit 73ab520a066b66da20cfab3ec916affff0c1d320. No renderer, remote
service, new models, textures or binary assets included.
