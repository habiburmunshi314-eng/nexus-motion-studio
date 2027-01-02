# Independent NEXUS cloth batch

Purpose: scene-level fabric animation (awnings/banner curtains/linen/sails). No locomotion or vehicle use, no copyrighted assets imported. Source only; this standalone research has not been integrated.

## Repositories inspected
- **Three.js official r124**: [commit 670b1e9e85356d98efa4c702e93c85dd52f01e1e](https://github.com/mrdoob/three.js/tree/670b1e9e85356d98efa4c702e93c85dd52f01e1e), MIT. Exact license SHA256 b53cfcb10e8642d82814dc14de5b4ea363300aa6a2de35f0669b33cd7d3f5c39. [examples/webgl_animation_cloth.html](https://github.com/mrdoob/three.js/blob/670b1e9e85356d98efa4c702e93c85dd52f01e1e/examples/webgl_animation_cloth.html) SHA256 9a33671886ad7d9c42b4e72575c20909794f5378b6d81b9b2e22e3633a8d6d14. Primary reference: Verlet integration, distance constraints, triangle-normal wind and collisions.
- **cybertiwari/Cloth-Simulation** [bd5a201651df3d728d6736d9d5c6c3f4018bbc9d](https://github.com/cybertiwari/Cloth-Simulation/tree/bd5a201651df3d728d6736d9d5c6c3f4018bbc9d), MIT license SHA256 fc89706b3a2f7501f720917162c4afdb4ab386f3c71a0d516d29c75f6251ed8e. Source assets/app.js SHA256 cf98a45708d07579238f8d38e08deb70b93a255ccbd352d07a5acc68860f0a76. Nearly same algorithm as official Three.js old example; no additional code or assets imported.
- **wgrzeszczak/cloth-simulation** [197bf585cad8bb22fcf56d0f793a2f3b98ab7870](https://github.com/wgrzeszczak/cloth-simulation/tree/197bf585cad8bb22fcf56d0f793a2f3b98ab7870), MIT license SHA256 b750f4dd1a58167cffd6cbfacf37201d245d7a35b9a5bf39b69147f9015667fb. Fixed time step accumulator src/app/physics.ts SHA256 035e0efc8599e59d7ea137977d37a2dcc9063a1d55b5fc839eb539810af3643a. 2D demo only. No source imported.
- **subprotocol/verlet-js** [3293d409aafe3adfd56811849b9168cb84599c28](https://github.com/subprotocol/verlet-js/tree/3293d409aafe3adfd56811849b9168cb84599c28), MIT-format license SHA256 23fa9417a2b493e8a0277a0c8cde4dbf83e10bb1180c06b073b4b31950e7f278. lib/constraint.js SHA256 e12cc183584606dcc1f0bc01729704bd2efc685384736d84acc209839c5925fe. General 2D pinned/distance constraints. No code/assets imported.
- **RobertoLovece/Cloth** (9f35601c364d470738fc4e312806604fe9efa6df): held, no license in tree; do not use code or bundled fabric textures.
- **ziworkslab/cloth-simulation-proto** (f4a8e1ac4b9e78cc9f03fbb492567cd102b6b713): held, no license in tree; do not use code or generated fabrics.

## Original adaptation
`cloth_motion.mjs` is a dependency-free deterministic 3D PBD implementation, 120 Hz; fixed pin row, shear and approximate bending constraints with rest-distance correction, triangle-normal gust force, gravity, damped Verlet, optional sphere/ground projection. Uses no external clock, RNG, image, model, or audio. Access positions in meters and triangles to update a Three.js BufferGeometry each frame. Seek monotonically by physics ticks (4 steps per 30fps frame). For independent shard replay instantiate identical config and seek from zero.

Limitations: one pinned rectangular panel, no tearing, no self-collision, no true garment skinning, no stress engineering. Preview environment is only a small proof rig, not production scenic quality. Sphere collision verifies vertices, not triangle-surface nonpenetration. Use primarily on hanging fabric in backgrounds/courtyards/market stands; avoid flags on moving characters until a separately verified multi-anchor/character collision route.

Renderer adapter: `cloth_mesh.mjs` accepts existing Three.js namespace plus caller-supplied material and physics options, returning mesh and deterministic frame seek; use existing approved NEXUS textile material. Each seek reports geometry error from actual Float32BufferAttribute positions vs the Float64 physics state; normal and bounds refresh every frame. At 30fps, four 120Hz substeps are processed. Instantiate fresh mesh with same config before shard start; seek to frame offset to preserve continuity. Avoid changing character/world scale for a physical mesh after creation.

Example:
```js
const cloth = createFabricMesh(THREE, { seed: shotSeed, width: 2.4, height: 1.65, top: 2.7, wind: 7 }, approvedFabricMaterial);
buildingGroup.add(cloth.mesh);
cloth.seekFrame(frameOffset + frame);
```

Test: `node cloth_motion.test.mjs`; standalone proof `CHROMIUM_PATH=/tmp/chromium python cloth_proof.py` from this research directory. All frames original procedural proof scenery and fabric weave.
