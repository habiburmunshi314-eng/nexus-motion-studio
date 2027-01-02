# Dormant historic timber joinery — geometry-only pass, visual hold

This original geometry/specification component solves the floating diagonal issue from held seed2140. It is not a physical structural analysis, not joinery manufacturing instructions, not a native renderer or production route. It emits connected post/rail/knee-brace polygon/extruded mesh specifications only when exact source rail endpoints, openings and trims permit real bearing. No expensive CAD package, code, model, texture or media imported.

## Source audit and provenance
COMPAS Timber MIT, Gramazio Kohler Research ETH Zurich, exact f3e71347083feab0dd0827e3fa47284199891c9b: JointCandidate (information-only element pair and location), TStepJoint (alignment compatibility), demo candidate promotion. Build123-Timber MIT, contributors, exact dd80c7a76a79db6fb93c81b23887c22f2b7a2382: named Element/Joint/TimberFrame assembly, brace-tenon angled receiving-member shoulder, barn framed bay organization. Original NEXUS code uses only conceptual pair-coordinate geometry/contact verification, not these upstream definitions, fabrication features or CAD runtime. Exact MIT licenses copied here. All inspected upstream byte SHA256 hashes, exact commits and paths in source_manifest.json. No upstream source copied or executed. Existing NEXUS history_data_lab, history_facade_data_lab and history_density_lab notices and pins remain necessary.

## Real geometry
Existing authoritative story rail trim polygons reused as references only (not duplicate rendered rails). End posts flush with rail terminal edges, posts attach to exact top/bottom rail boundaries. Each diagonal attaches to post plus rail at measurable common boundary, physically clipped to the clear bay. New member opening clearance >=.035m; nonanchor trim clearance >=.012m. Shape interiors do not overlap within frame or across stories. All new members have two real joined ends, entire graph connected; source rail terminal ranges supported by physical post contacts. Each new member is independently triangulated/extruded into positive signed-volume manifold spec; contact depth area >=.0045m². Source rail references depth exact. These geometric bearing areas are not engineering load capacities. Face-level sections which cannot satisfy any constraint are held, never filled with decorative floating beams.

## Two actual expanded historical plans tested
Seed2140: 64/64 accepted sections, 13 buildings, 231 posts, 220 braces, 902 actual 3D contact-area checks, 116 unique rails, 451 extruded manifold mesh specs, 5,412 triangles, 8,118 manifold edge checks; min opening clearance .11722m, trim .01884m.
Seed2141: 64/64 sections, 14 buildings, 242 posts, 243 braces, 970 contact checks, 120 unique rails, 485 mesh specs, 5,820 triangles, 8,730 edge checks; min opening .09922m, trim .01422m.
Both four seeded angle families (38°,45°,52°,60°), min true boundary length .10969655m, min 3D interface bearing area .00987269m². No orphan graph, no overlapping new geometry or opening obstruction. Visual remains HOLD; no actual raster or production change. Frames consume authoritative generated data; do not force all buildings into half-timbered style.

Reproduce from exact prior history_native_lab prepare_native_input.py (source pin ce64fa9e0eecb9f6428a790ea2957656382e70f420987fc500c08dd4cfaddbf1), after independent density pass, using existing CPython 3.12.16 / Shapely 2.2.0 pinned sibling dependencies:
    python timber_graph.py --input <generated-native-input.json> --out <new-isolated-json> --lab-only
    python test_joinery.py <seed2140-generated-input.json> <seed2141-generated-input.json>
No fixture binaries or generated mesh files bundled. Held seed prior visuals are not rerendered.
