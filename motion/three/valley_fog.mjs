// NEXUS original WebGL exponential density integration for Y-up local atmosphere.
// Concept reference: THREE.js MIT height fog node src/nodes/fog/Fog.js (r187);
// this uses a line integral with floor density + exponential vertical decay,
// unlike the reference height-threshold shader. No external assets.
export const fogParams=Object.freeze({density:0.0028,scaleHeight:55,aerial:0.00175,floorY:0});
export function opticalDepth(cameraY,pointY,distance,p=fogParams){
 if(![cameraY,pointY,distance,p.density,p.scaleHeight,p.aerial,p.floorY].every(Number.isFinite)||distance<0||p.density<0||p.aerial<0||p.scaleHeight<=0)throw Error('Invalid atmosphere');
 const a=Math.max(-2,Math.min(8,(cameraY-p.floorY)/p.scaleHeight));
 const b=Math.max(-2,Math.min(8,(pointY-p.floorY)/p.scaleHeight));
 const lo=Math.min(a,b),d=Math.abs(a-b);
 const avg=Math.exp(-lo)*(d<1e-4?1-d*.5:(1-Math.exp(-d))/d);
 return p.density*distance*avg*(1-Math.exp(-distance/19))+(p.aerial*distance)**2;
}
export const fogFactor=(...args)=>1-Math.exp(-opticalDepth(...args));
export function patchValleyFog(material,p=fogParams,blend={value:1}){
 if(!material?.isMaterial||!(material.isMeshStandardMaterial||material.isMeshPhysicalMaterial)||material.fog===false)return false;
 if(!blend||!Number.isFinite(blend.value)||blend.value<0||blend.value>1)throw Error('Invalid fog blend');
 if(material.userData.nexusValleyFog)return true;
 const prior=material.onBeforeCompile, priorKey=material.customProgramCacheKey?.bind(material),key=priorKey?.()||'';
 material.userData.nexusValleyFog=true;
 material.onBeforeCompile=function(shader,renderer){
  prior?.call(this,shader,renderer);
  if(!shader.vertexShader.includes('#include <fog_vertex>')||!shader.fragmentShader.includes('#include <fog_fragment>'))throw Error('Material lacks stock fog hooks');
  shader.uniforms.nexusAtmosphere={value:[p.density,p.scaleHeight,p.aerial,p.floorY]};
  shader.uniforms.nexusFogBlend=blend;
  shader.vertexShader=shader.vertexShader.replace('#include <fog_pars_vertex>','#include <fog_pars_vertex>\n#ifdef USE_FOG\nvarying vec3 nexusFogView;\nvarying float nexusFogEndpoint;\n#endif')
   .replace('#include <fog_vertex>','#include <fog_vertex>\n#ifdef USE_FOG\nnexusFogView=mvPosition.xyz;\nnexusFogEndpoint=cameraPosition.y+dot(viewMatrix[1].xyz,mvPosition.xyz);\n#endif');
  shader.fragmentShader=shader.fragmentShader.replace('#include <fog_pars_fragment>','#include <fog_pars_fragment>\n#ifdef USE_FOG\nvarying vec3 nexusFogView;\nvarying float nexusFogEndpoint;\nuniform vec4 nexusAtmosphere;\nuniform float nexusFogBlend;\n#endif')
   .replace('#include <fog_fragment>',`#ifdef USE_FOG
     float lensD=length(nexusFogView);
     float a=clamp((cameraPosition.y-nexusAtmosphere.w)/nexusAtmosphere.y,-2.,8.);
     float b=clamp((nexusFogEndpoint-nexusAtmosphere.w)/nexusAtmosphere.y,-2.,8.);
     float d=abs(a-b);
     float meanDensity=exp(-min(a,b))*((d<.0001)?1.-d*.5:(1.-exp(-d))/d);
     float od=nexusAtmosphere.x*lensD*meanDensity*(1.-exp(-lensD/19.0))+pow(nexusAtmosphere.z*lensD,2.);
     float vf=1.-exp(-od);
     #ifdef FOG_EXP2
       float stock=1.-exp(-fogDensity*fogDensity*vFogDepth*vFogDepth);
     #else
       float stock=smoothstep(fogNear,fogFar,vFogDepth);
     #endif
     gl_FragColor.rgb=mix(gl_FragColor.rgb,fogColor,mix(stock,clamp(vf,0.,1.),nexusFogBlend));
   #endif`);
 };
 material.customProgramCacheKey=()=>key+':nexus-valley-fog-optin-v2';
 material.needsUpdate=true;
 return true;
}

/** Apply after terrain, props and forest are built; skip custom sky/depth shaders.
 * Return the shared uniform, so A/B or mist fades never trigger recompile.
 * Only call from an explicitly selected dry/mist scenic route. */
export function applyValleyFogToScene(scene,p=fogParams,blend={value:1}){
 const seen=new Set();let meshes=0,materials=0;
 scene.traverse(o=>{if(!o.isMesh)return;let changed=false;for(const m of Array.isArray(o.material)?o.material:[o.material]){if(!m||seen.has(m))continue;seen.add(m);if(patchValleyFog(m,p,blend)){materials++;changed=true;}}if(changed)meshes++;});
 return {blend,materials,firstSeenMeshes:meshes};
}
