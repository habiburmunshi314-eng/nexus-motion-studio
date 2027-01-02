# HOLD — dormant historic geometry variants

Source-only geometry/material refinement on seed2140. It is not a route, renderer, production integration, finished style or visual approval. Existing one native raster is held; do not rerender it.

Four deterministic building families use same authoritative wall apertures and exact metric road topology: stone base/plaster upper, timber/plaster, full stone, lime plaster. More roof color/tone variation and half-hip geometry within source roof envelope. Diagonal timber strips sit only in solid panel rectangles with reserved openings/trim; they were visibly disconnected, so **decorative accents only, not load-bearing structural fachwerk**. Candidate source still held. Original sky/cloud shader and existing CC0 baked sky SH, plus exact MIT textured fir LOD2 native source, on distance placement outside town roads. Latest single-trail far ground cover not compatible with town road union; it is not imported.

street_props.py is independent *planning only*. With no script permission it emits nothing. Explicitly permitted awnings/planters are tested against all road/plaza widths with >=0.35m clearance and other buildings/props. No prop code is enabled in native scene or rendered.

## Evidence
Original seed2140 deterministic source: 64.81% unique frontage over 26.65m connected route, 17 buildings. One 1280x720 raster: 129 draw calls, 205,234 tris. Native geometry preflight passed 1,739 wall panels, 1,502 trim shapes, 167 decorative diagonals, 68 area checks, 17 doors/239 windows, 40 roof polygon faces, 2,304 aperture rays, 424 actual ground support rays, 1,098 metric UV edges max 2.18e-14, 285 source-backed fir roots (0 error; 47,880 triangles), 60 camera positions; best two each see five actual street-facing entrances. Visual **HOLD**: improved material variety/sky, oversized irregular masonry, disconnected accents, bare brown hill wall, repetitive window forms, empty street; not premium.

Actual held pilot SHA256 9d85559642bd99282d8efe078c7987fabcb3b451f5e4c4c5449d4afb74a4803f; original geometry metrics SHA256 3f38565d03ae7f5b6b90d1d40941cb8c21ac88606662f5e41d6f7d6ec0b06cc3; source-generated input SHA256 edd4e064b3ebfeb020a99b168d6ca779d23e1771274da07f8da99f4e917bbea6. No generated images, maps, models, fixtures, or renderer bundled.

## Reproduction without raster
Generate data/maps using exact sibling history_native_lab/prepare_native_input.py on a valid new seed with passing density, e.g. isolated seed2140 data for test only. The exact previously regenerated input/metrics are held separately. Stage native_preflight.html, three local .mjs sources, exact Three.js 0.187.0 npm two build files, exact NEXUS sibling natural_fir_stands.mjs, woodland_daylight.mjs, full pinned vendor/vegetation-fir source, and generated native_input.json/maps under a disposable preview directory. The explicit import map is defined in native_preflight.html, exact dependency bytes pinned in dependency_manifest.json; see NOTICE.md and license files. Run:
    node variants.test.mjs <native_input.json>
    python test_street_props.py <native_input.json>
    CHROMIUM_PATH=<existing-pinned-browser> LD_LIBRARY_PATH=<its-libraries> python verify_geometry.py --preview-dir <staged-preview> --metrics <new-json>
All geometry-only; browser verifies three missing-opt-in negatives before running. Prior pinned CPython/Shapely from sibling requirements. Native preflight checks actual Three meshes, not screenshot-based claim. No raster function in package.
