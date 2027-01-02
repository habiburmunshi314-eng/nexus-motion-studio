# HELD historical native experiment — not a production route

This source-only experiment instantiates seed-specific expanded organic street plans (no fixed ready-made scene). Uses committed NEXUS density source a602e017a3411ac45dd6d9a9feb77699fc15b6fb, exact sibling data source hashes in prepare_native_input.py. Preserve Sketch3D MIT and MedievalVillageKit CC0 notices in history_data_lab and historical facade/worldgen notices in history_facade_data_lab; all 45 512px CC0 textures were regenerated and exact source/output hashes independently checked. Three.js tested exact 0.187.0 (MIT), Chromium 158.0.1 Swiftshader in isolated environment. No upstream new asset bytes bundled.

Material source: MedievalVillageKit 80e0952f6f2b52dcf292c7fbd32fc2be85f9eb01, exact source hashes and CC0 notice retained in sibling. Terrain is new original bounded analytic radial noise; not yet premium. Windows and doors are actual holes in structural wall mesh, with separately recessed intentional physical glazing/door panels. Trim and wall UV are metric; the stone map is irregular masonry repeated via the source metric world phase, not proof of exact 14cm individual setts. Native geometry has no actors, interior furniture or motion.

Seed2141: official infill reports 68.54% frontage on 27.55m connected route, 19 buildings. Actual native preflight: 1,812 wall panels, 1,701 trim instances, 19 doors/269 windows, 38 roof planes, 2,592 wall aperture rays, 430 ground support rays, 1,092 paving UV derivative edges max error 2.78e-14, 60 camera options surveyed, 5 genuine front doors in best pose, 4 in distinct second. Single 1280x720 pilot, 76 draw calls, 169,606 triangles. Geometry passes, visual HOLD: improved density, actual frontages and paving; repetitive stucco gables, dark heavy timber, barren shoulders, weak dark distant relief and flat sky. Native source should NOT be enabled/merged into production. Do not rerender this held seed; improve architecture grammar/sky and vegetation first, then choose new seed.

Reproduction staging (not a request to rerender held seed): generate plan/materials via prepare_native_input.py --work <new-directory>; Python pinned versions in sibling requirements; exact native source, verified Three build files, native_input.json and maps should be placed in a disposable preview subdir, with verify_native.py adjacent. Point CHROMIUM_PATH/LD_LIBRARY_PATH at a pinned isolated browser install. verify_native.py --preview-dir <staged-preview> --metrics <new-json> tests actual scene geometry and the explicit lab-only opt-in negative; package contains no raster or WebGL renderer code. Do not rerun prior held pilot.

Artifacts not bundled: image SHA256 e1862c3a08879775df1ea6f8be08401eb4c27ee1b12ed2d6568c101849385268, source-generated input SHA256 5abc25932533bde0fa1df195d1adc25371342fc6a54f06da14df3056171f34c0, geometry metrics SHA256 b935f96631500670e91be05adc9595c08f1dca33344f89bc506674effb1b1bf1.

Final guarded zero-output-raster geometry verification SHA256
6ac7e60c30147d211436d0c0b19c9c1a69a23840a6c6d0ec8b21b54659795bb6;
native_scene.mjs SHA256 2df99cc5364067417f067dcf1131563f398958a4df39664d89d8beff0c4c0531.
Root independently rechecked observed metric-to-input counts and all 45
source-generated map hashes. Visual HOLD remains authoritative.
