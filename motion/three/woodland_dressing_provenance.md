# Optional dry daylight forest floor scan dressing
Three exact CC0-1.0 assets from Poly Haven, no mixed third-party media:
- https://polyhaven.com/a/rock_moss_set_01 (Kless Gyzen; six actual moss-covered natural rocks)
- https://polyhaven.com/a/dead_tree_trunk_02 (Jenelle van Heerden photography, Rico Cilliers processing; fallen decaying trunk)
- https://polyhaven.com/a/tree_stump_01 (Rob Tuytel; decayed stump and roots)
- CC0 official license https://polyhaven.com/license
Each exact official file URL, byte size, MD5 and SHA-256 is in `woodland_scan_pins.json`. The manifest itself is pinned SHA-256 57876193037b41500a871815725ab4a62f5d1f07a8ae4e674c4aef413d7219b8. Source-only repository; runtime prepares exactly 15 files totaling 10,783,664 bytes, no model binaries checked in. Models retain their original textured PBR color, normal and roughness maps.
Original NEXUS implementation, researched source ideas from:
- https://github.com/reed-soul/SeedRock/tree/ba753d551db27356f650e82af07ba095e4bbd605 (MIT), `src/generator/scatter.js`: per-variant instancing and seeded scattering. No code copied.
- https://github.com/vinhhien112/pine-forest-threejs/tree/128da1ab708567657181c75e704d00cf95764270 (MIT), `src/render/objects/heroDressing.ts`: terrain-grounded logs and rocks. No code copied.
Our adaptation independently matches real scanned mesh ground-line vertices to actual rendered terrain and verifies root positions, conservative placement including mature-tree anchors, terrain probes, grass exclusion and bounded camera clearance. Only the opted-in scan route omits the inherited large stylized SDF boulders; ordinary ground stones and default worlds are unchanged. It uses native procedural forest assets rather than imported external environment code. Does not claim simulated log collisions, erosion, moving trunks, tropical or wet forest support. Explicit dry forest/day, no actor, no crowd, push/arc/pull, and spoken fallen trunk/mossy stones/stump only; generic forest unchanged.
