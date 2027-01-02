/** Original no-trail material lab only, no original attachTerrainSurface bypass. */
import {MACRO_LAYERS,validateNoTrailWorld,validatedMacroStats} from './script_world_macro_guard.mjs';
export function attachScriptWorldMacroMaterial(T,{world,terrain,textures,statistics,receipt,mode}){
 if(mode!=='script-world-no-trail-material-lab-preview')throw Error('Dormant no-trail world material only');
 const geometry=validateNoTrailWorld(T,world,terrain),stats=validatedMacroStats(statistics,receipt);
 const mat=new T.MeshStandardMaterial({roughness:1,color:0xffffff,metalness:0});mat.name='script-world-no-trail-not-premium';mat.userData={qualityHold:true,productionEligible:false,pathMode:'none'};
 const uniforms={nxWorldCover:{value:world.vegetation_cover},nxWorldSeed:{value:(world.seed%65521)/997}};
 MACRO_LAYERS.forEach((l,i)=>{for(const [key,tag] of [['diff','D'],['normal','N'],['rough','R']]){const t=textures?.[l]?.[key];if(!t?.isTexture)throw Error('Missing exact texture '+l+':'+key);t.wrapS=t.wrapT=T.RepeatWrapping;t.colorSpace=key==='diff'?T.SRGBColorSpace:T.NoColorSpace;t.anisotropy=2;t.needsUpdate=true;uniforms['nxWorld'+tag+i]={value:t}}uniforms['nxWorldMean'+i]={value:new T.Vector3(...stats[i].linearMean)};uniforms['nxWorldRange'+i]={value:new T.Vector2(...stats[i].blockLuminanceRatioP10P90)};});
 mat.onBeforeCompile=shader=>{
 Object.assign(shader.uniforms,uniforms);
 shader.vertexShader=shader.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 nxWorldPos,nxWorldNormal;').replace('#include <begin_vertex>','#include <begin_vertex>\nnxWorldPos=(modelMatrix*vec4(transformed,1.)).xyz;nxWorldNormal=normalize(mat3(modelMatrix)*normal);');
 const defs=MACRO_LAYERS.map((_,i)=>`uniform sampler2D nxWorldD${i},nxWorldN${i},nxWorldR${i}; uniform vec3 nxWorldMean${i};uniform vec2 nxWorldRange${i};`).join('\n');
 shader.fragmentShader=shader.fragmentShader.replace('#include <common>',`#include <common>
 varying vec3 nxWorldPos,nxWorldNormal;uniform float nxWorldCover,nxWorldSeed;
 ${defs}
 float nxwHash(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7))+nxWorldSeed)*43758.5453);}
 float nxwNoise(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(nxwHash(i),nxwHash(i+vec2(1,0)),f.x),mix(nxwHash(i+vec2(0,1)),nxwHash(i+vec2(1,1)),f.x),f.y);}
 vec3 nxwWeights(vec3 p,vec3 n){float rock=smoothstep(.13,.53,1.-clamp(n.y,0.,1.));float nxHabitat=.65*nxwNoise(p.xz*.022)+.35*nxwNoise(p.xz*.093+21.);float green=smoothstep(.22,.78,clamp(nxHabitat*.65+nxWorldCover*.55-.08,0.,1.))*(1.-rock);return vec3(1.-rock-green,green,rock);}
 vec4 nxwTex(sampler2D tex,vec2 uv,vec2 dx,vec2 dy){return textureGrad(tex,uv,dx,dy);}
 vec3 nxwMacro(vec3 mean,vec2 range,float f){return mean*mix(range.x,range.y,f);}
 vec3 nxwRock(vec3 p,vec3 n,vec3 dx,vec3 dy){vec3 w=pow(abs(n),vec3(4.));w/=max(.0001,w.x+w.y+w.z);return nxwTex(nxWorldD2,p.zy,dx.zy,dy.zy).rgb*w.x+nxwTex(nxWorldD2,p.xz,dx.xz,dy.xz).rgb*w.y+nxwTex(nxWorldD2,p.xy,dx.xy,dy.xy).rgb*w.z;}
 `);
 shader.fragmentShader=shader.fragmentShader.replace('#include <map_fragment>',`
 vec3 wp=nxWorldPos,wn=normalize(nxWorldNormal),wdx=dFdx(wp),wdy=dFdy(wp),ww=nxwWeights(wp,wn);
 float nxDist=length(cameraPosition-wp),farMix=smoothstep(90.,260.,nxDist);
 float nxMacro=.65*nxwNoise(wp.xz*.013)+.35*nxwNoise(wp.xz*.043+41.);
 vec3 avg=ww.x*nxwMacro(nxWorldMean0,nxWorldRange0,nxMacro)+ww.y*nxwMacro(nxWorldMean1,nxWorldRange1,1.-nxMacro)+ww.z*nxwMacro(nxWorldMean2,nxWorldRange2,nxMacro);
 vec3 nxCol=avg,nxNormal=vec3(0,0,1);float nxRough=.92;
 if(farMix<.999){vec3 nc=vec3(0),nn=vec3(0);float nr=0.;
 vec2 a=wp.xz/2.4,ax=wdx.xz/2.4,ay=wdy.xz/2.4,b=wp.xz/1.4,bx=wdx.xz/1.4,by=wdy.xz/1.4,c=wp.xz/4.,cx=wdx.xz/4.,cy=wdy.xz/4.;
 if(ww.x>.0005){nc+=ww.x*nxwTex(nxWorldD0,a,ax,ay).rgb;nn+=ww.x*(nxwTex(nxWorldN0,a,ax,ay).xyz*2.-1.);nr+=ww.x*nxwTex(nxWorldR0,a,ax,ay).g;}
 if(ww.y>.0005){nc+=ww.y*nxwTex(nxWorldD1,b,bx,by).rgb;nn+=ww.y*(nxwTex(nxWorldN1,b,bx,by).xyz*2.-1.);nr+=ww.y*nxwTex(nxWorldR1,b,bx,by).g;}
 if(ww.z>.0005){vec3 rc=nxwTex(nxWorldD2,c,cx,cy).rgb;if(wn.y<.65)rc=nxwRock(wp/4.,wn,wdx/4.,wdy/4.);nc+=ww.z*rc;nn+=ww.z*(nxwTex(nxWorldN2,c,cx,cy).xyz*2.-1.);nr+=ww.z*nxwTex(nxWorldR2,c,cx,cy).g;}
 nxCol=mix(nc,avg,farMix);nxNormal=normalize(mix(nn,vec3(0.,0.,1.),farMix));nxRough=mix(clamp(nr,.12,1.),.92,farMix);}
 diffuseColor.rgb*=nxCol;
 `);
 shader.fragmentShader=shader.fragmentShader.replace('#include <roughnessmap_fragment>','#include <roughnessmap_fragment>\nroughnessFactor*=nxRough;');
 shader.fragmentShader=shader.fragmentShader.replace('#include <normal_fragment_maps>',`
 #include <normal_fragment_maps>
 vec3 wt=normalize(vec3(1,0,0)-wn*wn.x+vec3(0,0,.00001)),wb=normalize(cross(wt,wn));
 vec3 worldN=normalize(wn+(wt*nxNormal.x+wb*nxNormal.y)*.52*smoothstep(.35,.72,wn.y)*(1.-farMix));
 normal=normalize(mat3(viewMatrix)*worldN);
 `);
 };
 mat.customProgramCacheKey=()=> 'nexus-script-world-no-trail-macro-v1';
 const old=terrain.meshes.map(m=>m.material);terrain.meshes.forEach(m=>{m.material=mat});
 return {material:mat,geometry,qualityHold:true,productionEligible:false,pathMode:'none',dispose(){terrain.meshes.forEach((m,i)=>{if(m.material===mat)m.material=old[i]});mat.dispose()}};
}
