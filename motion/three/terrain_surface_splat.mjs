/** Original NEXUS WebGL terrain material research adapter. Existing audited CC0 textures only.
 * No geometry, displacement, route or camera changes; dormant opt-in.
 */
export const SURFACE_LAYERS=['forest_floor','aerial_grass_rock','rocky_trail','rocky_terrain'];
const clamp=x=>Math.max(0,Math.min(1,x)),smooth=(a,b,x)=>{const t=clamp((x-a)/(b-a));return t*t*(3-2*t)};
export function terrainSurfaceWeights({x,z,up,trailX,patch,edgeNoise,trailHalfWidth=1.05}){
 if(![x,z,up,trailX,patch,edgeNoise,trailHalfWidth].every(Number.isFinite)||up<0||up>1||patch<0||patch>1||edgeNoise<0||edgeNoise>1||trailHalfWidth<.8||trailHalfWidth>4.7)throw Error('Invalid terrain weights');
 const d=Math.abs(x-trailX),ed=trailHalfWidth+(.3*(edgeNoise-.5)),path=1-smooth(ed-.28,ed+.44,d),rock=smooth(.15,.52,1-up),grass=smooth(.32,.72,patch)*(1-rock),outside=1-path;
 return [outside*(1-rock-grass),outside*grass,path,outside*rock];
}
export function createTerrainSurfaceMaterial(T,{textures,pathPhase,trailHalfWidth=1.05,mode}){
 if(mode!=='terrain-surface-lab-preview')throw Error('Dormant terrain splat only');
 if(!Array.isArray(pathPhase)||pathPhase.length!==2||pathPhase.some(n=>!Number.isFinite(n))||!Number.isFinite(trailHalfWidth)||trailHalfWidth<.8||trailHalfWidth>4.7)throw Error('Invalid path geometry phase');
 for(const layer of SURFACE_LAYERS)for(const key of ['diff','normal','rough'])if(!textures?.[layer]?.[key]?.isTexture)throw Error('Missing audited surface '+layer+':'+key);
 const material=new T.MeshStandardMaterial({roughness:1,metalness:0,color:0xffffff,vertexColors:false});
 material.name='nexus-dormant-terrain-surface';material.userData={qualityHold:true,productionEligible:false,sourceOnlyLab:true};
 const uni={nexusSplatPhase:{value:new T.Vector2(...pathPhase)},nexusSplatHalfWidth:{value:trailHalfWidth}};
 SURFACE_LAYERS.forEach((layer,i)=>{for(const [k,tag] of [['diff','D'],['normal','N'],['rough','R']]){let t=textures[layer][k]; t.wrapS=t.wrapT=T.RepeatWrapping;t.colorSpace=k==='diff'?T.SRGBColorSpace:T.NoColorSpace;t.anisotropy=2;t.needsUpdate=true;uni['nexusSplat'+tag+i]={value:t}}});
 material.onBeforeCompile=shader=>{
  Object.assign(shader.uniforms,uni);
  shader.vertexShader=shader.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 nexusSplatPos; varying vec3 nexusSplatNormal;').replace('#include <begin_vertex>','#include <begin_vertex>\nnexusSplatPos=(modelMatrix*vec4(transformed,1.)).xyz; nexusSplatNormal=normalize(mat3(modelMatrix)*normal);');
  const samplers=SURFACE_LAYERS.map((_,i)=>['D','N','R'].map(k=>'uniform sampler2D nexusSplat'+k+i+';').join(' ')).join('\n');
  const helper=`
 varying vec3 nexusSplatPos; varying vec3 nexusSplatNormal;
 uniform vec2 nexusSplatPhase; uniform float nexusSplatHalfWidth;
 ${samplers}
 float nxhash(vec2 q){return fract(sin(dot(q,vec2(127.1,311.7)))*43758.5453);}
 float nxnoise(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.0-2.0*f);return mix(mix(nxhash(i),nxhash(i+vec2(1.,0.)),f.x),mix(nxhash(i+vec2(0.,1.)),nxhash(i+vec2(1.)),f.x),f.y);}
 vec4 nxweights(vec3 p,vec3 n){float cx=.56*sin(p.z*.073+nexusSplatPhase.x)+.26*sin(p.z*.039+nexusSplatPhase.y);
 float ed=nexusSplatHalfWidth+.3*(nxnoise(p.xz*2.2)-.5);
 float path=1.-smoothstep(ed-.28,ed+.44,abs(p.x-cx));
 float rock=smoothstep(.15,.52,1.-clamp(n.y,0.,1.));
 float nxPatch=.65*nxnoise(p.xz*.12)+.35*nxnoise(p.xz*.43+17.);
 float grass=smoothstep(.32,.72,nxPatch)*(1.-rock);
 return vec4((1.-path)*(1.-rock-grass),(1.-path)*grass,path,(1.-path)*rock);}
 // Explicit gradients calculated before nonuniform branches keep mip selection stable.
 vec4 nxtex(sampler2D t,vec2 uv,vec2 dx,vec2 dy){return textureGrad(t,uv,dx,dy);}
 vec3 nxRockColor(vec3 p,vec3 n,vec3 dx,vec3 dy){
  vec3 w=pow(abs(n),vec3(4.));w/=max(.0001,w.x+w.y+w.z);
  vec3 a=nxtex(nexusSplatD3,p.zy,dx.zy,dy.zy).rgb,b=nxtex(nexusSplatD3,p.xz,dx.xz,dy.xz).rgb,c=nxtex(nexusSplatD3,p.xy,dx.xy,dy.xy).rgb;
  return a*w.x+b*w.y+c*w.z;
 }
 `;
  shader.fragmentShader=shader.fragmentShader.replace('#include <common>','#include <common>\n'+helper);
  shader.fragmentShader=shader.fragmentShader.replace('#include <map_fragment>',`
 vec3 nxp=nexusSplatPos, nxn=normalize(nexusSplatNormal), nxdx=dFdx(nxp), nxdy=dFdy(nxp);
 vec4 nxw=nxweights(nxp,nxn);
 vec2 nu0=nxp.xz/2.4,nu1=nxp.xz/3.2,nu2=nxp.xz/2.0,nu3=nxp.xz/4.0;
 vec2 dx0=nxdx.xz/2.4,dy0=nxdy.xz/2.4,dx1=nxdx.xz/3.2,dy1=nxdy.xz/3.2,dx2=nxdx.xz/2.,dy2=nxdy.xz/2.,dx3=nxdx.xz/4.,dy3=nxdy.xz/4.;
 float nxd=length(cameraPosition-nxp),nxfar=smoothstep(75.,155.,nxd);
 float nxmacro=.83+.34*nxnoise(nxp.xz*.049)+.10*(nxnoise(nxp.xz*.012+33.)-.5);
 // Far layer averages are artistic linear estimates, not sampled colour claims; far noise avoids repeated near-scale patterns.
 vec3 nxavg=nxw.x*vec3(.145,.092,.05)+nxw.y*vec3(.125,.16,.075)+nxw.z*vec3(.21,.17,.115)+nxw.w*vec3(.16,.165,.15);
 vec3 nxcolor=nxavg*nxmacro; vec3 nxmapN=vec3(0.,0.,1.); float nxrough=.92;
 if(nxfar<.999){
  vec3 nc=vec3(0.); vec3 nn=vec3(0.); float nr=0.;
  if(nxw.x>.0005){nc+=nxw.x*nxtex(nexusSplatD0,nu0,dx0,dy0).rgb;nn+=nxw.x*(nxtex(nexusSplatN0,nu0,dx0,dy0).xyz*2.-1.);nr+=nxw.x*nxtex(nexusSplatR0,nu0,dx0,dy0).g;}
  if(nxw.y>.0005){nc+=nxw.y*nxtex(nexusSplatD1,nu1,dx1,dy1).rgb;nn+=nxw.y*(nxtex(nexusSplatN1,nu1,dx1,dy1).xyz*2.-1.);nr+=nxw.y*nxtex(nexusSplatR1,nu1,dx1,dy1).g;}
  if(nxw.z>.0005){nc+=nxw.z*nxtex(nexusSplatD2,nu2,dx2,dy2).rgb;nn+=nxw.z*(nxtex(nexusSplatN2,nu2,dx2,dy2).xyz*2.-1.);nr+=nxw.z*nxtex(nexusSplatR2,nu2,dx2,dy2).g;}
  if(nxw.w>.0005){vec3 rc=nxtex(nexusSplatD3,nu3,dx3,dy3).rgb;if(nxn.y<.65)rc=nxRockColor(nxp/4.,nxn,nxdx/4.,nxdy/4.);nc+=nxw.w*rc;nn+=nxw.w*(nxtex(nexusSplatN3,nu3,dx3,dy3).xyz*2.-1.);nr+=nxw.w*nxtex(nexusSplatR3,nu3,dx3,dy3).g;}
  nxcolor=mix(nc*nxmacro,nxcolor,nxfar);nxmapN=normalize(mix(nn,vec3(0.,0.,1.),nxfar));nxrough=mix(clamp(nr,.12,1.),.92,nxfar);
 }
 diffuseColor.rgb*=nxcolor;
 `);
  shader.fragmentShader=shader.fragmentShader.replace('#include <roughnessmap_fragment>','#include <roughnessmap_fragment>\nroughnessFactor*=nxrough;');
  shader.fragmentShader=shader.fragmentShader.replace('#include <normal_fragment_maps>',`
 #include <normal_fragment_maps>
 // Planar tangent basis projected onto actual terrain normal, fade where slope projection changes.
 vec3 nxt=normalize(vec3(1.,0.,0.)-nxn*nxn.x+vec3(0.,0.,.00001));vec3 nxb=normalize(cross(nxt,nxn));
 float nxstrength=.55*smoothstep(.35,.72,nxn.y)*(1.-nxfar);
 vec3 nxworldNormal=normalize(nxn+(nxt*nxmapN.x+nxb*nxmapN.y)*nxstrength);
 normal=normalize(mat3(viewMatrix)*nxworldNormal);
 `);
 };
 material.customProgramCacheKey=()=> 'nexus-terrain-surface-lab-v1';
 return material;
}
export function attachTerrainSurface(T,{meshes,textures,pathPhase,trailHalfWidth,mode}){
 if(mode!=='terrain-surface-lab-preview'||!Array.isArray(meshes)||!meshes.length||meshes.some(m=>!m?.isMesh||!m.geometry?.index||!m.userData?.nexusGrid))throw Error('Only actual indexed terrain mesh lab preview');
 // Source world-coordinate geometry: reject arbitrary transforms/non-uniform scaling.
 const id=new T.Matrix4();
 for(const m of meshes){m.updateMatrixWorld(true);if(m.matrixWorld.elements.some((v,i)=>Math.abs(v-id.elements[i])>1e-9))throw Error('Terrain world geometry transform unsupported')}
 const mat=createTerrainSurfaceMaterial(T,{textures,pathPhase,trailHalfWidth,mode}),old=meshes.map(m=>m.material);
 meshes.forEach(m=>{m.material=mat});return {material:mat,qualityHold:true,productionEligible:false,dispose(){meshes.forEach((m,i)=>{if(m.material===mat)m.material=old[i]});mat.dispose()}};
}
