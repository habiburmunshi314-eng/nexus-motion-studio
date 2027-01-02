# Actual ground-only pair review

Exact seed248671, fixed camera/terrain/source assets and renderer settings, only edge microhabitat differs. Ground-only guard active; no elevated or scenic rendering. Two actual 1080×1920 stills verified. First failed chromium wrapper launch produced zero frames; exact isolated Chromium 158.0.8127.0 SHA256 78af8b346e62fd075f14f898754c867a217302095cac0efb5560f9307aff3121 then used successfully. Both glError0 and no JS/console errors; warnings about shadow enum/ReadPixels not errors. No output binaries in source patch.

| Variant | JPG SHA256 | Drawn triangles | Draw calls | Wall seconds | render+GPU finish ms | Native canopy triangles | Shadow triangles |
|---|---|---:|---:|---:|---:|---:|---:|
| base | 0bebbdbd44e7ac00abdc631e21c692ebc238497543dfe861de1ad8feeb16f3a5 | 644358 | 108 | 13.31090390700001 | 780.1000000000931 | 442782 | 85050 |
| edge | bf461095d6ccd165f6d715fcd3f6f2c757050007d35079cb35edb7bef85578a3 | 944366 | 128 | 14.801543283 | 582.3000000000466 | 617360 | 198886 |

Candidate denser near canopy and overhead layering, more continuous forest tunnel shadow, fewer gaps, path centre remains clear. Broad overhead leaves look darker and still show card edges; hazy distant trees, bare/smooth diagnostic vertex-coloured ground, absence of rich terrain/actors do not establish premium cinematic output. Actual draw triangles +46.6%, draws +18.5%, wall time +11.2%; finish measurement single sample not a general speed claim. Native geometry preflight upper bound 625,044 has margin24,956 triangles to 650k; actual ground native count617,360 (not 625,044). This establishes improvement in placement and canopy density, not overall visual quality or phone performance. Keep production/scenic HOLD and helper dormant. No extra raster.

Exact raw per-frame report SHA256 hashes:
- base_248671_report.json: 5927a57b41995658b70f2aa7db45ecc5da79d7385112732a80961aec0df793fb
- edge_248671_report.json: ae0ce0beaeeef02c9e2a21945ace7ada9dca07e752e1746223b7c89bd6c1c64e
