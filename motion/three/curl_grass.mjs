import * as THREE from 'three';
/** Adapted from MIT GrassSystemThreeJS src/grass.js, exact b236b2a38d9f35daa2ddc7b0152544b10e635d0c, copyright 2026 mohamedachrefelouafi. Full source notice in licenses/GrassSystemThreeJS-LICENSE. NEXUS adaptation: explicit seeded, triangle-rooted points, no external textures, GPU field displacement or imported noise. */
function random(seed){let s=seed>>>0;return()=>{s=(s+0x6D2B79F5)>>>0;let z=s;z=Math.imul(z^(z>>>15),z|1);z^=z+Math.imul(z^(z>>>7),z|61);return ((z^(z>>>14))>>>0)/4294967296;}}

/** Deterministic actual-source curved blades from explicit exact-grid roots. */
export function createCurlGrass({
  points,seed,sharedUniforms,windUniforms,sunLight,segments=4,
}) {
  if(!(points instanceof Float32Array)||points.length%4||points.length<4||points.length>800000||!Number.isInteger(seed)||!Number.isInteger(segments)||segments<3||segments>5)throw Error('Invalid deterministic grass roots');
  const maxCount=points.length/4,r=random(seed);
  /* -- Blade base geometry: a vertical strip, x∈[-0.5,0.5], y∈[0,1] ---------- */
  const positions = [];
  const normals = [];
  const indices = [];
  for (let j = 0; j <= segments; j++) {
    const t = j / segments;
    positions.push(-0.5, t, 0, 0.5, t, 0);
    normals.push(0, 0, 1, 0, 0, 1); // overwritten in the shader
    if (j < segments) {
      const a = j * 2;
      indices.push(a, a + 1, a + 3, a, a + 3, a + 2);
    }
  }

  const geometry = new THREE.InstancedBufferGeometry();
  geometry.setAttribute(
    'position',
    new THREE.Float32BufferAttribute(positions, 3)
  );
  geometry.setAttribute('normal', new THREE.Float32BufferAttribute(normals, 3));
  geometry.setIndex(indices);

  /* -- Per-instance attributes ---------------------------------------------- */
  const iPos = new Float32Array(maxCount * 2);
  const iYaw = new Float32Array(maxCount);
  const iHeight = new Float32Array(maxCount);
  const iWidth = new Float32Array(maxCount);
  const iPhase = new Float32Array(maxCount);
  const iCurlVar = new Float32Array(maxCount);
  const iColorVar = new Float32Array(maxCount);

  const iGround = new Float32Array(maxCount);
  for (let i = 0; i < maxCount; i++) {
    const j=i*4; if(!Array.from(points.subarray(j,j+4)).every(Number.isFinite)||points[j+3]<=0)throw Error("Invalid root");
    iPos[i * 2] = points[j];iGround[i]=points[j+1];iPos[i * 2 + 1] = points[j+2];
    iYaw[i] = r() * Math.PI * 2;
    iHeight[i] = (0.72 + r() * 0.56)*points[i*4+3];
    iWidth[i] = 0.8 + r() * 0.5;
    iPhase[i] = r() * Math.PI * 2;
    iCurlVar[i] = 0.6 + r() * 0.8;
    iColorVar[i] = r();
  }
  geometry.setAttribute('iPos', new THREE.InstancedBufferAttribute(iPos, 2));
  geometry.setAttribute('iGround',new THREE.InstancedBufferAttribute(iGround,1));
  geometry.setAttribute('iYaw', new THREE.InstancedBufferAttribute(iYaw, 1));
  geometry.setAttribute('iHeight', new THREE.InstancedBufferAttribute(iHeight, 1));
  geometry.setAttribute('iWidth', new THREE.InstancedBufferAttribute(iWidth, 1));
  geometry.setAttribute('iPhase', new THREE.InstancedBufferAttribute(iPhase, 1));
  geometry.setAttribute('iCurlVar', new THREE.InstancedBufferAttribute(iCurlVar, 1));
  geometry.setAttribute('iColorVar', new THREE.InstancedBufferAttribute(iColorVar, 1));
  geometry.instanceCount = maxCount;
  // The blades are placed in world space inside the shader; give a generous
  // bounding sphere so the field is never frustum-culled away.
  geometry.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1000);

  /* -- Look / animation uniforms -------------------------------------------- */
  const uniforms = {
    uTime: sharedUniforms.uTime,
    // --- Blade look ----------------------------------------------------------
    uCurl: { value: .95 }, // resting tip bend (radians)
    uHeight: { value: .31 }, // blade length (world units)
    uWidth: { value: .030 }, // blade width (world units)
    uColorBase: { value: new THREE.Color(0x405526) }, // shaded base
    uColorTip: { value: new THREE.Color(0x8ca84e) }, // sunlit tip
    uColorVarAmt: { value: 0.31 }, // per-blade brightness scatter
    uTranslucency: { value: 0.43 }, // backlight glow through the blade
    uSunDir: { value: new THREE.Vector3(1, 1, 1).normalize() },
    uCameraPos: { value: new THREE.Vector3() },
  };

  const material = new THREE.MeshStandardMaterial({
    color: 0xffffff,
    roughness: 0.47,
    metalness: 0.0,
    side: THREE.DoubleSide,
  });

  material.onBeforeCompile = (shader) => {
    Object.assign(shader.uniforms, uniforms, windUniforms);

    /* ---- Vertex: instancing + terrain snap + curl + wind ----------------- */
    shader.vertexShader = shader.vertexShader
      .replace(
        '#include <common>',
        /* glsl */ `#include <common>
        attribute vec2  iPos;
        attribute float iGround;
        attribute float iYaw;
        attribute float iHeight;
        attribute float iWidth;
        attribute float iPhase;
        attribute float iCurlVar;
        attribute float iColorVar;

        uniform float uCurl;
        uniform float uHeight;
        uniform float uWidth;
        uniform vec2  uWindDir;
        uniform float uWindStrength;
        uniform float uWindSpeed;
        uniform float uWindScale;
        uniform float uGust;
        uniform float uTime;

        varying float vT;
        varying float vColorVar;
        varying vec3  vGrassWorld;

        // filled by computeBlade(), reused by both the normal and position stages
        vec3 gPos;
        vec3 gNrm;

        void computeBlade() {
          float t    = position.y;                 // 0 (base) .. 1 (tip)
          float side = position.x;                 // -0.5 .. 0.5

          // Outside the mask the blade collapses (zero height & width -> no area).
          float mask = 1.0; // host filtered roots, no independent GPU field
          float h = uHeight * iHeight * mask;
          float w = uWidth * iWidth * (1.0 - t) * (0.7 + 0.3 * (1.0 - t)) * mask;

          // Resting curl as a circular arc of total angle A (exact, stable A→0).
          float A = uCurl * iCurlVar;
          float yA, zA, Tc, Ts;
          if (abs(A) > 0.001) {
            yA = h * sin(A * t) / A;
            zA = h * (1.0 - cos(A * t)) / A;
            Tc = cos(A * t); Ts = sin(A * t);
          } else {
            yA = h * t; zA = 0.0; Tc = 1.0; Ts = 0.0;
          }
          vec3 pLocal = vec3(side * w, yA, zA);
          vec3 nLocal = vec3(0.0, -Ts, Tc);        // blade-face normal along arc

          // Yaw the blade around Y by its per-instance heading.
          float cy = cos(iYaw), sy = sin(iYaw);
          vec3 pR = vec3(pLocal.x * cy + pLocal.z * sy, pLocal.y,
                        -pLocal.x * sy + pLocal.z * cy);
          vec3 nR = vec3(nLocal.x * cy + nLocal.z * sy, nLocal.y,
                        -nLocal.x * sy + nLocal.z * cy);

          // Coherent wind: a shared travelling gust + fine per-blade flutter,
          // pushing the blade along the wind direction, strongest at the tip.
          float gph = dot(iPos, uWindDir) * uWindScale + uTime * uWindSpeed + iPhase;
          float gust = sin(gph) * 0.6 + sin(gph * 0.5 + 1.7) * 0.4;
          float flutter = sin(uTime * 8.0 + iPhase * 3.0) * 0.15 * uGust;
          float sway = (gust + flutter) * uWindStrength;
          vec2 windOff = uWindDir * sway * (t * t);

          float gy = iGround;          // snap base to the terrain
          gPos = vec3(iPos.x + pR.x + windOff.x,
                      gy + pR.y,
                      iPos.y + pR.z + windOff.y);
          gNrm = normalize(nR);
          vT = t;
          vColorVar = iColorVar;
          vGrassWorld = gPos;
        }
        `
      )
      .replace(
        '#include <beginnormal_vertex>',
        `computeBlade();\n  vec3 objectNormal = gNrm;`
      )
      .replace('#include <begin_vertex>', `vec3 transformed = gPos;`);

    /* ---- Fragment: gradient blades + base AO + backlight translucency ----- */
    shader.fragmentShader = shader.fragmentShader
      .replace(
        '#include <common>',
        /* glsl */ `#include <common>
        uniform vec3  uColorBase;
        uniform vec3  uColorTip;
        uniform float uColorVarAmt;
        uniform float uTranslucency;
        uniform vec3  uSunDir;
        uniform vec3  uCameraPos;
        varying float vT;
        varying float vColorVar;
        varying vec3  vGrassWorld;
        `
      )
      .replace(
        '#include <color_fragment>',
        /* glsl */ `#include <color_fragment>
        vec3 gcol = mix(uColorBase, uColorTip, vT);
        gcol *= mix(1.0 - uColorVarAmt, 1.0 + uColorVarAmt, vColorVar);
        gcol *= mix(0.5, 1.0, smoothstep(0.0, 0.35, vT)); // base occlusion
        diffuseColor.rgb = gcol;
        `
      )
      .replace(
        '#include <emissivemap_fragment>',
        /* glsl */ `#include <emissivemap_fragment>
        vec3 Vd = normalize(uCameraPos - vGrassWorld);
        float back = pow(clamp(dot(-Vd, normalize(uSunDir)), 0.0, 1.0), 2.0);
        totalEmissiveRadiance += uColorTip * back * uTranslucency * vT;
        `
      );
  };
  material.customProgramCacheKey = () => 'nexus-curl-roots-v1';

  const mesh = new THREE.Mesh(geometry, material);
  mesh.frustumCulled = false;
  mesh.castShadow = false; // thin blades: skip the shadow pass for performance
  mesh.receiveShadow = true;

  return {
    mesh,
    material,
    uniforms,
    maxCount,
    setDensity(d) {
      geometry.instanceCount = Math.floor(maxCount * THREE.MathUtils.clamp(d, 0, 1));
    },
    update(cameraPos) {
      uniforms.uCameraPos.value.copy(cameraPos);
      uniforms.uSunDir.value.copy(sunLight.position).normalize();
    },
  };
}
