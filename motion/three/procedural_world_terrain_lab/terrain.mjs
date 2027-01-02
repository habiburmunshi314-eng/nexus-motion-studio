/** Original dormant script-world terrain topology adapter. Uses existing seeded
 * NEXUS noise source, not a fixed ready scene. No trees, water, props, actor,
 * render route, materials/visual approval. */
import {landscapeField} from '../landscape.mjs';
const check=(ok,msg)=>{if(!ok)throw Error(msg)};
const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
const smooth=x=>{const t=clamp(x);return t*t*(3-2*t)};
const biomeMap={temperate_forest:'forest',tropical_forest:'forest',mountains:'mountain',grassland:'meadow'};
const enumValue=(v,x)=>x.includes(v);
const span=(a,b,n,ease=false)=>Array.from({length:n+1},(_,i)=>i===0?a:i===n?b:a+(b-a)*(ease?(i/n)**1.7:i/n));
function validate(w){
 check(w&&typeof w.id==='string'&&/^[a-z][a-z0-9_-]{0,63}$/.test(w.id)&&Number.isInteger(w.seed)&&w.seed>=0&&w.seed<=0xffffffff&&Object.hasOwn(biomeMap,w.biome)&&Number.isFinite(w.extent_m)&&w.extent_m>=12&&w.extent_m<=500&&Number.isFinite(w.distance_m)&&w.distance_m>w.extent_m&&w.distance_m<=8000&&Number.isFinite(w.relief_m)&&w.relief_m>=0&&w.relief_m<=500&&Number.isFinite(w.vegetation_cover)&&w.vegetation_cover>=0&&w.vegetation_cover<=1&&enumValue(w.era,['prehistoric','ancient','medieval','early_modern','modern'])&&enumValue(w.sky,['day','overcast','dusk']),'Invalid compiled world');
 check(w.water==='none','HOLD script water generation not bound');check(Array.isArray(w.objects)&&w.objects.length===0,'HOLD script prop generation not bound');
}
function axisSegments(half,distance){const n=72,m=42;return [span(half,distance,m,true).map(x=>-x).reverse(),span(-half,half,n),span(half,distance,m,true)];}
function field(w){const {noise,fbm}=landscapeField(w.seed,biomeMap[w.biome]),half=w.extent_m/2,dist=w.distance_m,relief=w.relief_m;
 const profile={temperate_forest:[.62,.34],tropical_forest:[.80,.44],mountains:[1,.78],grassland:[.39,.12]}[w.biome],theta=(w.seed%997)*Math.PI/499,c=Math.cos(theta),s=Math.sin(theta);
 return (x,z)=>{const r=Math.hypot(x,z),blend=smooth((r-half*.78)/(Math.max(90,half*1.7))),a=(c*x+s*z)/dist,b=(-s*x+c*z)/dist;
  // Root-scale micro-relief remains small; distant relief is driven by the
  // desired world range and source noise, never a painted horizon or seedless background.
  const near=.36*(noise(x*.024,z*.024)-.5)+.11*(fbm(x*.065,z*.065)-.5);
  const hills=fbm(a*5.2+9,b*5.2-13),ridged=1-Math.abs(2*noise(a*8.1-4,b*8.1+17)-1),ridge=Math.pow(clamp(ridged),2.4),broad=noise(a*2.2+55,b*2.2-71);
  const detail=fbm(a*18+41,b*18-8),far=relief*(profile[0]*(.46*hills+.34*broad)+profile[1]*.24*ridge+.045*detail);
  return near*(1-blend*.6)+blend*far;
 };}
/** Builds actual triangles with exact shared boundaries. A single normalized
 * height function covers all nine tiles. Shared normals derive from the same
 * world-space gradient (not independent per-tile normals), and UVs use metres.
 * The caller passes only validated compiled world descriptors. The returned
 * diagnostic material is not a premium material nor a full world renderer. */
export function buildTerrainWorld(T,w,{labOnly=false}={}){
 check(labOnly===true,'Dormant lab only');check(T?.REVISION==='187','Require pinned Three.js 0.187');validate(w);
 const half=w.extent_m/2,axes=axisSegments(half,w.distance_m),raw=field(w);let min=Infinity,max=-Infinity;
 for(const xs of axes)for(const zs of axes)for(const x of xs)for(const z of zs){const y=raw(x,z);check(Number.isFinite(y),'Invalid height');min=Math.min(min,y);max=Math.max(max,y);}
 const scale=w.relief_m===0?0:w.relief_m/(max-min||1),height=(x,z)=>(raw(x,z)-min)*scale;
 const mat=new T.MeshStandardMaterial({color:0x76845d,roughness:1,side:T.FrontSide});mat.name='script-terrain-debug-not-premium';
 const meshes=[],seams=new Map();let triangles=0,vertices=0,seamVertices=0,maxSeamPositionError=0,maxSeamNormalError=0,lo=Infinity,hi=-Infinity,minX=Infinity,maxX=-Infinity,minZ=Infinity,maxZ=-Infinity;
 for(let xi=0;xi<3;xi++)for(let zi=0;zi<3;zi++){const xs=axes[xi],zs=axes[zi],p=[],n=[],uv=[],idx=[];
  for(let j=0;j<zs.length;j++)for(let i=0;i<xs.length;i++){const x=xs[i],z=zs[j],y=height(x,z),e=.20,q=[-(height(x+e,z)-height(x-e,z))/(2*e),1,-(height(x,z+e)-height(x,z-e))/(2*e)],len=Math.hypot(...q),nn=q.map(v=>v/len);
   p.push(x,y,z);n.push(...nn);uv.push(x,z);if(i<xs.length-1&&j<zs.length-1){const a=j*xs.length+i,b=a+1,c=a+xs.length,d=c+1;idx.push(a,c,b,b,c,d);}
  }
  const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setAttribute('normal',new T.Float32BufferAttribute(n,3));g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));g.setIndex(idx);g.computeBoundingBox();g.computeBoundingSphere();
  const mesh=new T.Mesh(g,mat);mesh.name=`script-terrain:${w.id}:${xi}:${zi}`;mesh.userData={worldId:w.id,seed:w.seed,region:[xi,zi],labOnly:true};mesh.receiveShadow=true;mesh.updateMatrixWorld(true);meshes.push(mesh);vertices+=g.attributes.position.count;triangles+=idx.length/3;
  const a=g.attributes.position,v=g.attributes.normal;for(let j=0;j<zs.length;j++)for(let i=0;i<xs.length;i++){const k=j*xs.length+i,x=a.getX(k),y=a.getY(k),z=a.getZ(k);lo=Math.min(lo,y);hi=Math.max(hi,y);minX=Math.min(minX,x);maxX=Math.max(maxX,x);minZ=Math.min(minZ,z);maxZ=Math.max(maxZ,z);if(i===0||j===0||i===xs.length-1||j===zs.length-1){const key=[x,z].join(':'),pos=[x,y,z],normal=[v.getX(k),v.getY(k),v.getZ(k)],prev=seams.get(key);if(prev){seamVertices++;maxSeamPositionError=Math.max(maxSeamPositionError,Math.hypot(...pos.map((q,i)=>q-prev.pos[i])));maxSeamNormalError=Math.max(maxSeamNormalError,Math.hypot(...normal.map((q,i)=>q-prev.normal[i])));}else seams.set(key,{pos,normal});}}
 }
 check(maxSeamPositionError===0&&maxSeamNormalError===0,'Actual tile shared seam mismatch');check(Math.abs((hi-lo)-w.relief_m)<.005,'Actual mesh relief differs from requested world');check(triangles<=60000&&vertices<=35000,'Actual terrain geometry budget exceeded');
 const stats={worldId:w.id,seed:w.seed,biome:w.biome,localExtentM:w.extent_m,farDistanceM:w.distance_m,requestedReliefM:w.relief_m,actualReliefM:hi-lo,actualBounds:{minX,maxX,minZ,maxZ,minY:lo,maxY:hi},triangles,vertices,seamVertices,maxSeamPositionError,maxSeamNormalError};
 return{status:'actual_geometry_only_not_visual',meshes,binding:{worldId:w.id,seed:w.seed,terrain:meshes,props:{},obstacles:[],water:[]},stats,visualVerified:false,renderAuthorized:false};
}
