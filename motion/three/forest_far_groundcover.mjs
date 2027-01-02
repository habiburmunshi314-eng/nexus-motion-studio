/** Original NEXUS source-only ground mantle. No displacement, extra meshes,
 * downloaded art, or claim of full tree canopy. Inspired by GroundsJS's
 * world-space plant cover / noise-based soil mask (Apache-2.0 exact source
 * e15331abab63df9a1766f6d3fc99f84ce6c9c867); new implementation from scratch.
 */
import {terrainGridHeight} from './road_extension.mjs';
const clamp=(x,a,b)=>Math.max(a,Math.min(b,x)),mix=(a,b,t)=>a+(b-a)*t;
function smooth(a,b,x){const t=clamp((x-a)/(b-a),0,1);return t*t*(3-2*t);}
function hash(x,z,seed){let h=Math.imul(x|0,0x9e3779b1)^Math.imul(z|0,0x85ebca6b)^seed;h=Math.imul(h^(h>>>16),0x7feb352d);h=Math.imul(h^(h>>>15),0x846ca68b);return ((h^(h>>>16))>>>0)/4294967296}
function noise(x,z,seed){const i=Math.floor(x),j=Math.floor(z);let u=x-i,v=z-j;u=u*u*(3-2*u);v=v*v*(3-2*v);return mix(mix(hash(i,j,seed),hash(i+1,j,seed),u),mix(hash(i,j+1,seed),hash(i+1,j+1,seed),u),v);}
function fbm(x,z,s){return .57*noise(x,z,s)+.29*noise(x*2.12+9,z*2.12-3,s+71)+.14*noise(x*5.17-19,z*5.17+6,s+139);}
function validateBounds(b){if(!b||!['xmin','xmax','zmin','zmax'].every(k=>Number.isFinite(b[k]))||b.xmax<=b.xmin||b.zmax<=b.zmin||b.xmax-b.xmin>900||b.zmax-b.zmin>900)throw Error('Invalid ground mantle bounds');}
function statsAccumulator(){return {count:0,sum:0};}
function add(k,v){k.count++;k.sum+=v;}
const mean=k=>k.count?k.sum/k.count:0;
export function generateFarCover({seed,terrainMeshes,bounds,canonical=[],trail,trailHalfWidth=.8,resolution=256,water=()=>false}){
 validateBounds(bounds);if(!Number.isInteger(seed)||seed<0||seed>0xffffffff||!Array.isArray(terrainMeshes)||terrainMeshes.length===0||typeof trail!=='function'||typeof water!=='function'||!Number.isFinite(trailHalfWidth)||trailHalfWidth<.2||trailHalfWidth>6||![128,192,256,384].includes(resolution)||!Array.isArray(canonical)||canonical.length>5000)throw Error('Invalid far-cover contract');
 const begin=performance.now(),w=resolution,spanX=bounds.xmax-bounds.xmin,spanZ=bounds.zmax-bounds.zmin,dx=spanX/w,dz=spanZ/w,cell=Math.max(dx,dz),data=new Uint8Array(w*w*4),surface=(x,z)=>{try{return terrainGridHeight(terrainMeshes,x,z)}catch{return NaN}};
 const colonies=new Map(),bucket=24;let sources=0;
 for(const r of canonical){if(!Number.isFinite(r.x)||!Number.isFinite(r.z)||!Number.isFinite(r.height)||r.height<2||r.height>60)throw Error('Invalid canonical tree anchor');const id=Math.floor(r.x/bucket)+':'+Math.floor(r.z/bucket);let a=colonies.get(id)??[];a.push({x:r.x,z:r.z,r:clamp(r.height*.49,2,16)});colonies.set(id,a);sources++;}
 function shade(x,z){const i=Math.floor(x/bucket),j=Math.floor(z/bucket);let shade=0;for(let a=i-1;a<=i+1;a++)for(let b=j-1;b<=j+1;b++)for(const p of colonies.get(a+':'+b)??[]){const d=Math.hypot(x-p.x,z-p.z);shade=Math.max(shade,1-smooth(p.r*.32,p.r*1.7,d));}return shade;}
 const stat={low:statsAccumulator(),moderate:statsAccumulator(),steep:statsAccumulator(),trail:statsAccumulator(),woodland:statsAccumulator(),open:statsAccumulator(),water:statsAccumulator(),all:statsAccumulator()};let invalid=0,maxTrail=0,meanAltitude=0;
 const sample=(x,z)=>{const y=surface(x,z),g=Math.hypot(surface(x+1,z)-surface(x-1,z),surface(x,z+1)-surface(x,z-1))/2;
  if(!Number.isFinite(y)||!Number.isFinite(g))return null;
  const sh=shade(x,z),wet=fbm(x*.027,z*.027,seed^0x9327),clump=fbm(x*.18+11,z*.18-9,seed^0x24a9),ridge=1-smooth(.42,1.15,g),alt=1-smooth(120,245,y),gap=Math.abs(x-trail(z)),trailMask=smooth(trailHalfWidth+cell*.78,trailHalfWidth+cell*2.05,gap),wetland=!!water(x,z),cover=wetland?0:clamp((.57+.30*wet+.20*clump+.12*sh)*ridge*alt*trailMask,0,.94);
  // Linear material colors (not baked image/shadows). Damp shade produces
  // broad canopied regions, fine vegetation hue varies with world noise.
  const richness=clamp(.48*wet+.26*clump+.26*sh,0,1),leaf=fbm(x*.49,z*.49,seed^0x7811);
  const c=[mix(.145,.055,richness),mix(.19,.105,richness),mix(.045,.026,richness)].map(v=>v*mix(.85,1.14,leaf));
  return {y,g,sh,gap,cover,c,wetland};
 };
 for(let j=0;j<w;j++)for(let i=0;i<w;i++){let k=(j*w+i)*4,x=bounds.xmin+(i+.5)*dx,z=bounds.zmin+(j+.5)*dz,p=sample(x,z);if(!p){invalid++;continue;}const {g,sh,gap,cover,c,y,wetland}=p;
  for(let a=0;a<3;a++)data[k+a]=Math.round(clamp(c[a],0,1)*255);data[k+3]=Math.round(cover*255);meanAltitude+=y;
  add(stat.all,cover);add(g<.42?stat.low:g<.88?stat.moderate:stat.steep,cover);add(sh>.45?stat.woodland:stat.open,cover);
  if(gap<=trailHalfWidth+cell*.6){add(stat.trail,cover);maxTrail=Math.max(maxTrail,cover)}if(wetland)add(stat.water,cover);
 }
 if(stat.all.count<w*w*.65||stat.low.count<80||stat.moderate.count<25||stat.trail.count<8)throw Error('Insufficient actual ground samples');
 let hashValue=2166136261;for(const x of data)hashValue=Math.imul(hashValue^x,16777619);
 const metrics={resolution:w,bytes:data.byteLength,canonicalAnchors:sources,validSamples:stat.all.count,invalidSamples:invalid,meanAltitude:meanAltitude/stat.all.count,meanCoverage:mean(stat.all),lowSlope:mean(stat.low),moderateSlope:mean(stat.moderate),steepSlope:mean(stat.steep),trailCoverage:mean(stat.trail),maxTrail,woodland:mean(stat.woodland),open:mean(stat.open),waterCoverage:mean(stat.water),sampleCounts:Object.fromEntries(Object.entries(stat).map(([k,v])=>[k,v.count])),layoutHash:(hashValue>>>0).toString(16).padStart(8,'0'),buildMs:performance.now()-begin};
 if(metrics.lowSlope<.4||metrics.steepSlope>.35||metrics.maxTrail>.025||metrics.waterCoverage>.01)throw Error('Cover slope/trail/water gate failed '+JSON.stringify(metrics));
 return {data,bounds:{...bounds},resolution:w,metrics,sample};
}
/** Existing PBR shading and real terrain vertex positions preserved. */
export function attachFarCover(T,{terrainMeshes,walkMeshes,field,strength=.88,mode}){
 if(mode!=='far-groundcover-lab-preview'||!Array.isArray(terrainMeshes)||!Array.isArray(walkMeshes)||!field?.data||!Number.isFinite(strength)||strength<.2||strength>.96)throw Error('Dormant far-groundcover preview only');
 const far=terrainMeshes.filter(m=>!walkMeshes.includes(m));if(!far.length||far.some(m=>!m.material?.isMeshStandardMaterial||!m.geometry?.attributes?.position))throw Error('Expected actual PBR far terrain');
 const tex=new T.DataTexture(field.data,field.resolution,field.resolution,T.RGBAFormat,T.UnsignedByteType);tex.colorSpace=T.NoColorSpace;tex.generateMipmaps=true;tex.minFilter=T.LinearMipmapLinearFilter;tex.magFilter=T.LinearFilter;tex.wrapS=tex.wrapT=T.ClampToEdgeWrapping;tex.needsUpdate=true;
 const materials=new Map(),baseMaterials=new Map();let triangles=0;
 for(const mesh of far){triangles+=(mesh.geometry.index?.count??mesh.geometry.attributes.position.count)/3;const original=mesh.material;let material=materials.get(original);
  if(!material){material=original.clone();const previous=original.onBeforeCompile;const oldKey=original.customProgramCacheKey?.call(original)??'';material.onBeforeCompile=function(shader,renderer){
    previous?.call(original,shader,renderer);shader.uniforms.nexusMantleMap={value:tex};shader.uniforms.nexusMantleBounds={value:new T.Vector4(field.bounds.xmin,field.bounds.zmin,field.bounds.xmax-field.bounds.xmin,field.bounds.zmax-field.bounds.zmin)};shader.uniforms.nexusMantleStrength={value:strength};
    if(!shader.vertexShader.includes('#include <begin_vertex>')||!shader.fragmentShader.includes('#include <color_fragment>'))throw Error('Unexpected native terrain shader closure');
    shader.vertexShader=shader.vertexShader.replace('#include <common>','#include <common>\nvarying vec2 vNexusMantlePos;').replace('#include <begin_vertex>','#include <begin_vertex>\nvNexusMantlePos=(modelMatrix*vec4(position,1.)).xz;');
    shader.fragmentShader=shader.fragmentShader.replace('#include <common>',`#include <common>
varying vec2 vNexusMantlePos;
uniform sampler2D nexusMantleMap;
uniform vec4 nexusMantleBounds;
uniform float nexusMantleStrength;
float nmhash(vec2 p){return fract(sin(dot(p,vec2(125.7,313.9)))*43758.5453);}
float nmnoise(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(nmhash(i),nmhash(i+vec2(1.,0.)),f.x),mix(nmhash(i+vec2(0.,1.)),nmhash(i+vec2(1.,1.)),f.x),f.y);}
`).replace('#include <color_fragment>',`#include <color_fragment>
vec2 ncUv=(vNexusMantlePos-nexusMantleBounds.xy)/nexusMantleBounds.zw;
float ncInside=step(0.,ncUv.x)*step(0.,ncUv.y)*step(ncUv.x,1.)*step(ncUv.y,1.);
vec4 nc=texture2D(nexusMantleMap,clamp(ncUv,0.,1.));
float ncPx=max(length(dFdx(vNexusMantlePos)),length(dFdy(vNexusMantlePos)));
float ncFine=1.-smoothstep(.32,1.5,ncPx);
float ncPatch=nmnoise(vNexusMantlePos*.48);
float ncLeaf=nmnoise(vNexusMantlePos*3.7+21.);
float ncGap=smoothstep(.10,.62,nc.a*1.25-.4*ncPatch);
float ncCover=nc.a*ncInside*(.72+.28*ncGap);
vec3 ncGround=nc.rgb*mix(.72,1.20,ncPatch)*mix(1.,mix(.7,1.25,ncLeaf),ncFine);
diffuseColor.rgb=mix(diffuseColor.rgb,ncGround,ncCover*nexusMantleStrength);
`);
   };material.customProgramCacheKey=()=>oldKey+'|nexus-far-groundcover-v1';material.needsUpdate=true;materials.set(original,material);}
  baseMaterials.set(mesh,original);mesh.material=material;
 }
 return {texture:tex,metrics:{...field.metrics,farMeshes:far.length,unchangedTerrainTriangles:triangles,addedGeometry:0,addedDraws:0,materialClones:materials.size,qualityLabel:'far-groundcover-lab-preview-not-premium'},dispose(){for(const [m,o] of baseMaterials)m.material=o;for(const m of materials.values())m.dispose();tex.dispose();}};
}
/** Scenic-only atmosphere parameter calculator, no implicit scene changes.
 * Three FogExp2 transmittance = exp(-(density*distance)^2). */
export function farFogPlan({referenceDistance=350,transmission=.56,existingDensity=.004}={}){
 if(!Number.isFinite(referenceDistance)||referenceDistance<180||referenceDistance>900||!Number.isFinite(transmission)||transmission<.30||transmission>.70||!Number.isFinite(existingDensity)||existingDensity<.001||existingDensity>.008)throw Error('Invalid atmospheric inputs');
 const density=Math.sqrt(-Math.log(transmission))/referenceDistance;if(density<.001||density>.0045)throw Error('Atmospheric density outside scenic limits');const t=(d,q)=>Math.exp(-q*q*d*d);
 return {density,referenceDistance,transmission,comparison:[100,250,400].map(d=>({distance:d,baseline:t(d,existingDensity),candidate:t(d,density)})),qualityLabel:'candidate-atmosphere-not-render-approved'};
}
