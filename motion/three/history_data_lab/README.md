# Dormant source-only historical data lab

Not imported, routed, scheduled, or enabled by production. Reproducible data-only components; no visual quality acceptance, scene renderer, generated raster, actor animation, or automated pipeline integration. Keep isolated.

## Source and notices
- MIT: Sketch3D Architecture, commit 7760fe68b9a02a48a41ff8a94c1f235a271e5ea6. Exactly two upstream Python files (streets.py, arch_parts.py) preserved with MIT notice. Original wrapper generates street/plaza geometry and valid street-facing plots; no rendering.
- CC0: MedievalVillageKit, commit 80e0952f6f2b52dcf292c7fbd32fc2be85f9eb01. Exactly two source texture modules (vk_tex.py, vk_texgen.py) with CC0 legal notice. Wrapper extracts function definitions from verified source only, not Blender initialization or upstream filesystem operations. No character or third-party assets used.
- Exact source SHA-256s and notices pinned in source_manifest.json, whose own SHA is hardcoded in source_guard.py. Material inventory and independent prior reproduction hashes in material_expected_manifest.json, also hard-pinned. No actual raster maps included.

## Reproduce in separate lab
Tested Python 3.12.16 and versions in requirements.txt. Install in a separate environment, not production. CLI output directories must be new, inside cwd and not symlinked. Existing output rejected; failures do not publish partial seed plans.

    python plan_history.py --seed 2137 --count 5 --out history-plan-proof
    python prepare_materials.py --out history-material-proof

Material output = 45 exact hash-checked 512×512 PNGs plus metadata JSON. If hashes differ across environments, fail closed; do not update expected hashes to force success. Run tests without generating images:

    python tests/test_history_data_lab.py -v

Optional environment variable HISTORY_PRIOR_MAP_PROOF points to the independently generated prior proof directory; tests inspect existing images, not regenerate.

## Verified data metrics
Five seeds 2137–2141 produced 12–14 varied street-facing plots with at least 0.732m reserved road margin. Seed 2137 JSON SHA-256 reproduced exactly: 2efab025f304608ed1fde63ab39bef64cf350ca9b07048378b00b95adca52c6a. Forty-five texture maps independently reproduced bit-for-bit, source and output hashes. This patch verifies existing map proof without generating new maps. Actual full visual market scene from another isolated trial did not meet quality; its renderer, geometry, camera and terrain are intentionally omitted. Not historic reconstruction or production render acceptance.
