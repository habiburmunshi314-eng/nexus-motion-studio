/** Adapted height/slope-based layer concept from MIT THREE.Terrain
 * (Isaac Sukin). Use original PBR shading and existing CC0 maps only. */
export function applyDistantMaterial(T,material,rock){
 if(!rock?.map||!material?.map)throw Error('Missing audited CC0 material maps');
 material.onBeforeCompile=shader=>{
  shader.uniforms.nexusRockColor={value:rock.map};
  shader.vertexShader=shader.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 reliefP;varying vec3 reliefN;').replace('#include <begin_vertex>','#include <begin_vertex>\nreliefP=position;reliefN=normalize(normal);');
  shader.fragmentShader=shader.fragmentShader.replace('#include <common>',`#include <common>
uniform sampler2D nexusRockColor;
varying vec3 reliefP;varying vec3 reliefN;
float reliefHash(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
float reliefNoise(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(reliefHash(i),reliefHash(i+vec2(1.,0.)),f.x),mix(reliefHash(i+vec2(0.,1.)),reliefHash(i+vec2(1.,1.)),f.x),f.y);}
`).replace('#include <map_fragment>',`#include <map_fragment>
vec3 n=normalize(reliefN);
vec3 weights=pow(abs(n),vec3(4.));weights/=max(dot(weights,vec3(1.)),.0001);
vec3 warp=vec3(reliefNoise(reliefP.zy*.019),reliefNoise(reliefP.xz*.017+17.),reliefNoise(reliefP.xy*.021+31.))*9.;
vec3 rp=reliefP+warp;
vec3 rockA=texture2D(nexusRockColor,rp.zy*.039).rgb*weights.x+texture2D(nexusRockColor,rp.xz*.039).rgb*weights.y+texture2D(nexusRockColor,rp.xy*.039).rgb*weights.z;
vec3 rockB=texture2D(nexusRockColor,rp.yz*.061+3.7).rgb*weights.x+texture2D(nexusRockColor,rp.zx*.061+5.3).rgb*weights.y+texture2D(nexusRockColor,rp.yx*.061+7.1).rgb*weights.z;
vec3 exposed=mix(rockA,rockB,.43);
float angle=acos(clamp(abs(n.y),0.,1.));
float mantle=reliefNoise(reliefP.xz*.013)+.27*reliefNoise(reliefP.xz*.055);
float exposedWeight=smoothstep(.25,.66,angle+.10*mantle)*smoothstep(7.,25.,reliefP.y);
float vegetationTone=mix(.73,1.12,smoothstep(.15,1.05,mantle));
vec3 groundColor=diffuseColor.rgb*vegetationTone*vec3(.89,1.04,.83);
diffuseColor.rgb=mix(groundColor,exposed*vec3(.72,.76,.72),exposedWeight*.68);
`);
 };
 material.customProgramCacheKey=()=> 'nexus-far-slope-v1b';
}
