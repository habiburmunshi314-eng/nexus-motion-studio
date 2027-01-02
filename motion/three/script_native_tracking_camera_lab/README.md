# Dormant grounded tracking camera — actual geometry PASS, no raster

Original script and all source motion/identity/pose/caption clocks unchanged. Current prior 30.5mm minimal fixed/dolly camera remains immutable in refined_camera_receipt.json.txt (SHA3615fda3...). This optional tracking proposal is distinct: full source actor bound to same actual script-generated terrain, smooth constant-speed camera path along measured source endpoints, bounded front-side oblique camera offset and independently solved common fixed lens/height. Uses actual precise skin AABBs for 121 ticks; candidate grid evaluates 54 bounded camera configurations, 46 pass. AABB arrays and all 121 chosen camera samples are preserved in receipt.

Chosen 4m distance, 40° front-side oblique, 1.8m ground-relative eye, 36mm lens. Full-actor vertical frame coverage 48.40–51.53% rather than old22.67–34.92%, min margin0.4437, speed1.0201m/s, acceleration0.2833m/s², angular speed0.00285rad/s. Actual camera ground clearance1.8m, terrain-only sightline clearance ≥0.949m. Seamless tracking across original cut tick60, no jump or lens change. Camera stable path deviates from actual source position max5.12cm; character motion itself unchanged. All exact 121 actual poses and sole metrics were rerun using existing pinned assets and matched prior source proof byte-for-byte. No occlusion claims for trees, props, or crowds. No visual/premium grade, no raster or full render, no remote changes.

The candidate algorithm's named maxTerrainOcclusionClearance field is used as a lower bound on the actual measured terrain sightline clearance (0.1m), not an upper cap. Terrain occlusion checks sample only three vertical body targets, not complete silhouette.

## Reproduce
Known isolated Chromium, exact existing two MIT Rocketbox GLBs, pinned Three.js 0.187 package with build/ and examples/ and repo dependency pins (included inert), Python Playwright. No assets included:
```
python run.py --browser /path/to/isolated/chromium --assets /path/to/pinned/glbs --three /path/to/pinned/three --repo /path/to/nexus_repo
node --test tracking_camera.test.mjs
```
Runner writes fresh geometry and tracking_receipt.json; source-only tests read the pinned prior actual_tracking_receipt.json.txt (no raster or rerun). No raster code used. The API accepts exact source-bound walk-only route and actual geometry, fails closed for other actor, turn, malformed/tampered receipts, wrong bounds, unsupported path curvature, absent actual terrain sampler. It is not general cinematic camera generation; later forest world collision/occlusion needs actual integration proof.
