# Scenic valley mist provenance
Original NEXUS WebGL implementation; does not import source assets, media, or TSL implementation.

Reference idea: Aekasha (JarSeal/Kai Forsman, © 2024–2026), Apache-2.0, exact reviewed commit `14540e507422a3e15b6978f22eeadeb15bc0e405`:
- https://github.com/JarSeal/aekasha-js/blob/14540e507422a3e15b6978f22eeadeb15bc0e405/src/_engine/features/fog/FogNode.ts — SHA-256 `aadc94bc5db670fd958b3a2aefeec99847bcead1066ad9dc82dceeb6bfca77a7`. Reference concept: world-coordinate line integral of exponential atmospheric density, with explicit stable limiting case for near-horizontal rays.
- LICENSE SHA-256 `c71d239df91726fc519c6eb72d318ec65820627232b2f796219e87dcf35d0ab4`; NOTICE SHA-256 `211afb5106fbacd8f4e145b1dc0685674c8cd0070917e39bc725ab18ac39db9b`. Copies preserved in licenses/.
- Existing Three.js MIT r187 package, `src/nodes/fog/Fog.js` SHA-256 `9b89b4fadef1559e8187d1bc97546744fb81ff3aeb4b49015f8f312f8c4b7b15`, reference for height-dependent fog factors.

NEXUS candidate uses its own endpoint-symmetric analytic integration, near-distance attenuation, bounded density exponent, additional aerial perspective term, and material-hook-based opt-in preserving existing ground/forest shaders. Already audited existing Tevy CC0 and NEXUS terrain assets remain unchanged. Only explicit daylight mist within the verified actor-free scenic mountain world selects this mode. This feature is a stylized physically motivated atmospheric effect (not full volumetric simulation, precipitation, or universal photoreal weather).

Actual proof: 13 native WebGL preview images at 288×512, two seeds 671492 and 1732887418, six same-camera A/B pairs plus raw clear control. Raw clear and patched clear were pixel-identical. Mist preserved the same geometry, camera, 44 patched surface materials and approximately 6.15–6.27M rendered triangles; 58.6–73.4% of pixels changed by more than two RGB levels, MAE 10.70–12.99/255. Actual tree anchors and terrain rays remained unchanged. Near haze ≈0.26–0.28%, modeled low valley ≈41.4–41.9%, higher peaks ≈22.8–23.2%. No shader/page errors. This is opt-in mist, not a blanket visual quality change.
