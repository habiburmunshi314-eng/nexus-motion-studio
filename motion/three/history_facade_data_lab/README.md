# Dormant historic facade / metric-road data lab

Source-only analytic prototype. No native renderer, sky/forest, texture assets, visuals, production route or runtime import. All camera/density acceptance remains HOLD.

Inputs are deterministic historical-organic-v2 medieval_europe plans from the prior dormant history_data_lab. The adapter computes the authoritative street-facing edge from the actual nearest street/camera reference and verifies a clear entrance route. It prefers the original planned outward direction, but if that edge is geometrically invalid it chooses an aligned clear secondary edge BEFORE creating new opening data. If explicit preexisting intervals are provided to compile_facades, they are never moved or regenerated; mismatched entrances cause failure instead. The source window-offset rule and historic fachwerk profile produce candidate intervals only when none supplied. The adapter then emits closed wall panel rectangles partitioned around these intervals, analytic aperture samples, real-scale jamb/sill/lintel/threshold detail volumes outside intervals, and shallow open shutters, story beams, corner posts and plinths wherever they fit without blocking any opening. No overlay-wall source from OSM used; no antennas or modern signage. This is geometry/specification data, NOT a claim of actual rendered or native mesh acceptance.

Source notices:
- Apache-2.0 OSM Building Grammar @ 81f1b50eae048645b2e620056a7cb2c84709bcfa: exact bundled config.py, grammar.py, german historical config JSON; source verify before import.
- Apache-2.0 ThreeJS Worldgen @ bccac76b2ff038ca6e98fc974207e9eb6ecba26b (city & props package notices), coordinate convention and physical cobble dimensions adapted to original Python math, not WebGPU runtime or assets.
- MIT Facade-crafter @ a66ba67e0eb1c7df62cb2c3977622481a46c07d8 source detail/metric geometry ideas only, no source texture or scene assets.
- Hard-pinned source manifest sha 635b698f3708dc933cb1439907d23c02fe9660ccaa5940ff962886d1d7b74a69. Exact source file blob/SHA hashes and notices retained; imported source hashes verified before executing. No external asset/data download.

Road data: metric across/along cumulative station metadata and global XZ phase for corner/junction continuity. Actual unified planar paved footprint from road-width union plus plaza, constrained Delaunay triangles whose area matches union, no overlaps/gaps, 0.14m × 0.12m cobble spacing, 0.012m joints, 1.12 × .96m repeated tile phase. 1.5m actor corridor tested against building footprints. No pavement/terrain Y-drape or actual moving character test; planar data only.

Reproduce in isolated CPython 3.12.16 with Shapely 2.2.0 plus sibling history_data_lab dependencies for tests:
    python facade_data.py --plan <prior-plan.json> --out <new-data.json>
    python tests/test_facade_data_lab.py -v
HISTORY_PLAN_LAB can point to the separately packaged prior dormant history_data_lab source. Tests regenerate five real plan seeds 2137..2141 without rendering.

Verified five seed data results: 66 buildings across 5 plans; all four sides nonblank; 9,261 analytic aperture samples; 6,029 nonintersecting trim/detail rectangles incl 963 shutters, 472 story beams, 330 plinths, 148 corner posts; minimum entrance normal alignment 0.8787536; 1,810 unified pavement triangles; 6,310 metric UV derivatives, max relative error 2.82e-14; 3,876 UV/phase checks. Five standalone tests passed, including deterministic plan reproduction, preserving explicit intervals, source/manifest tamper and unsafe input negatives. Visual/dense route still HOLD: measured best local segment coverage across seeds only 27.4–37.1%, not 60–85%; all-road lower bound 8.9–10.4%. This matches earlier sparse scene; the adapter exposes need for a separate constrained infill/street-width planning iteration before any render.

No production or shared branch edits. No generated files, binaries, live route, or render in this patch.
