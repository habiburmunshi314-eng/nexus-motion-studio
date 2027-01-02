/** Original dormant alpine material enhancement: exact existing CC0 macro-map guard remains authoritative.
 * No added textures or geometry. A second rotated diffuse sample breaks repeated identical tile patterns. */
import {attachScriptWorldMacroMaterial} from './script_world_macro_material.mjs';
export function attachAlpinePanoramaMaterial(T,{world,terrain,textures,statistics,receipt,mode}){
 if(mode!=='script-world-alpine-material-lab'||world.biome!=='mountains'||world.seed!==1001454887)throw Error('HOLD exact alpine lab material mode');
 const base=attachScriptWorldMacroMaterial(T,{world,terrain,textures,statistics,receipt,mode:'script-world-no-trail-material-lab-preview'}),mat=base.material,prior=mat.onBeforeCompile;
 mat.name='alpine-layered-ground-no-trail-lab-not-premium';mat.onBeforeCompile=shader=>{prior(shader);
  const old='vec3 nxwWeights(vec3 p,vec3 n){float rock=smoothstep(.13,.53,1.-clamp(n.y,0.,1.));float nxHabitat=.65*nxwNoise(p.xz*.022)+.35*nxwNoise(p.xz*.093+21.);float green=smoothstep(.22,.78,clamp(nxHabitat*.65+nxWorldCover*.55-.08,0.,1.))*(1.-rock);return vec3(1.-rock-green,green,rock);}';
  const patch='vec3 nxwWeights(vec3 p,vec3 n){float grade=1.-clamp(n.y,0.,1.);float macro=.58*nxwNoise(p.xz*.011)+.42*nxwNoise(p.xz*.045+21.);float altitude=smoothstep(35.,145.,p.y);float rock=smoothstep(.035,.26,grade)*(.75+.25*macro)+altitude*(.55+.18*macro)*(1.-smoothstep(.035,.26,grade));rock=clamp(rock,0.,1.);float green=(1.-rock)*smoothstep(.30,.69,macro*.8+nxWorldCover*.80)*(1.-.52*altitude);return vec3(1.-rock-green,green,rock);}';
  if(!shader.fragmentShader.includes(old))throw Error('HOLD exact base macro shader recipe missing');shader.fragmentShader=shader.fragmentShader.replace(old,patch);
  const tex='vec4 nxwTex(sampler2D tex,vec2 uv,vec2 dx,vec2 dy){return textureGrad(tex,uv,dx,dy);}';if(!shader.fragmentShader.includes(tex))throw Error('HOLD exact source macro sampling contract');
  shader.fragmentShader=shader.fragmentShader.replace(tex,tex+'\nvec3 nxwAlpineDiffuse(sampler2D tex,vec2 uv,vec2 dx,vec2 dy,float blend){mat2 rot=mat2(.8,.6,-.6,.8);vec3 a=textureGrad(tex,uv,dx,dy).rgb,b=textureGrad(tex,rot*uv+vec2(.381,.731),rot*dx,rot*dy).rgb;return mix(a,b,blend); }');
  for(const [before,after] of [['nxwTex(nxWorldD0,a,ax,ay).rgb','nxwAlpineDiffuse(nxWorldD0,a,ax,ay,smoothstep(.18,.82,nxwNoise(wp.xz*.14)))'],['nxwTex(nxWorldD1,b,bx,by).rgb','nxwAlpineDiffuse(nxWorldD1,b,bx,by,smoothstep(.16,.84,nxwNoise(wp.xz*.17+13.)))'],['nxwTex(nxWorldD2,c,cx,cy).rgb','nxwAlpineDiffuse(nxWorldD2,c,cx,cy,smoothstep(.16,.84,nxwNoise(wp.xz*.09+27.)))']]){if(!shader.fragmentShader.includes(before))throw Error('HOLD diffuse source contract changed');shader.fragmentShader=shader.fragmentShader.replace(before,after);}
 };mat.customProgramCacheKey=()=> 'nexus-alpine-panorama-material-v1';return {...base,qualityHold:true,atmosphere:{fogExp2Density:.00083,nearOpacity:1-Math.exp(-((.00083*20)**2)),far900Opacity:1-Math.exp(-((.00083*900)**2))}};
}
