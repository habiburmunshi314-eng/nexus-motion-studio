# Dormant river current component

Physics-only source for a gentle fictional freshwater stream. No route,
scene renderer, visual asset or production activation. The candidate visual
environment was explicitly held for low quality after four native pilot
images; it is **not** included here.

Original reduced-order constant-discharge channel (Q=1.10 m³/s), cross-section
profile and small prescribed zero-mean surface waves, with exact triangular
interpolation and downstream marker advection. These are illustrative
kinematics, not CFD, storm/flood, or navigational prediction. Caller must use
a code-owned bounded uint32 scene seed and the model's fixed native tick
range; future scene adapter must measure actual rendered water/terrain/foam
and perspective with a separately approved detailed environment.

Source research informed concepts only, no external source code or media copied:
- askalice/threejs-worldgen bccac76b2ff038ca6e98fc974207e9eb6ecba26b,
  Apache-2.0, water documentation/hydrology ideas.
- Glavin001/IsenFlow bdc083a94ad1085b8f889d1229b6e7fd9d153921,
  MIT, virtual-pipe / heightfield concepts.
- LeanEntropy/cozywater a7cc1da2ec42f9e1604051644cf22134d9c54974,
  MIT, CPU current / shared water surface concepts.
- Unclear license sources held, no imported binaries or visual assets.

Exact source SHA-256:
`4bf4a287ef572929d360111eac96b9298e5ef378d50633737cb0a568197f6a7e`.
Run `node motion/three/river_model.test.mjs`: six seeds, 720 ticks and
100 markers per seed (432,000 downstream steps), fresh split replay;
positive depth and bank clearance, bounded subcritical flow and discharge.
No numerical pass provides visual approval.
