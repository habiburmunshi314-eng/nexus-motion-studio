/** Strict independent actual script-world terrain binding. No original guard bypass. */
const finite=Number.isFinite,clamp=x=>Math.max(0,Math.min(1,x)),smooth=(a,b,x)=>{const t=clamp((x-a)/(b-a));return t*t*(3-2*t)};
export function noTrailWeights({up,patch,cover}){if(![up,patch,cover].every(finite)||[up,patch,cover].some(n=>n<0||n>1))throw Error('Invalid no-trail weights');const rock=smooth(.13,.53,1-up),green=smooth(.22,.78,clamp(patch*.65+cover*.55-.08))*(1-rock);return [1-rock-green,green,rock];}
export function validateNoTrailWorld(T,w,t){
 if(!w||['path','trail','paths','trails','route','routes'].some(k=>Object.hasOwn(w,k)))throw Error('HOLD declared trail/route needs actual binding');
 if(!['temperate_forest','tropical_forest','grassland','mountains'].includes(w.biome)||!finite(w.vegetation_cover)||w.vegetation_cover<0||w.vegetation_cover>1||t?.status!=='actual_geometry_only_not_visual'||t.visualVerified!==false||t.renderAuthorized!==false||t.binding?.worldId!==w.id||t.binding.seed!==w.seed||t.binding.terrain!==t.meshes||!Array.isArray(t.meshes)||t.meshes.length!==9||t.stats?.maxSeamPositionError!==0||t.stats?.maxSeamNormalError!==0)throw Error('HOLD requires actual nine-tile script-world terrain');
 const id=new T.Matrix4(),regions=new Set(),seams=new Map();let vertices=0,triangles=0,seamVertices=0;
 for(const m of t.meshes){m.updateMatrixWorld(true);const u=m.userData,r=u?.region,p=m.geometry?.attributes?.position,n=m.geometry?.attributes?.normal,ix=m.geometry?.index;
 if(!m.isMesh||u?.labOnly!==true||u.worldId!==w.id||u.seed!==w.seed||!Array.isArray(r)||r.length!==2||r.some(x=>!Number.isInteger(x)||x<0||x>2)||!p||!n||!ix||p.count!==n.count||ix.count%3||m.matrixWorld.elements.some((v,i)=>Math.abs(v-id.elements[i])>1e-10)||u.nexusGrid!==undefined)throw Error('Invalid actual terrain geometry/identity');
 if(regions.has(r.join(':')))throw Error('Duplicate region');regions.add(r.join(':'));vertices+=p.count;triangles+=ix.count/3;
 for(let i=0;i<p.count;i++){const q=[p.getX(i),p.getY(i),p.getZ(i)],a=[n.getX(i),n.getY(i),n.getZ(i)];if(!q.every(finite)||!a.every(finite)||Math.abs(Math.hypot(...a)-1)>.0001)throw Error('Invalid terrain position/normal');const k=q[0]+':'+q[2],v=[...q,...a],old=seams.get(k);if(old){seamVertices++;if(old.some((a,i)=>a!==v[i]))throw Error('Actual terrain seam disagreement')}else seams.set(k,v)}
 for(let i=0;i<ix.count;i++){const k=ix.getX(i);if(!Number.isInteger(k)||k<0||k>=p.count)throw Error('Invalid terrain index')}
 }
 if(vertices!==t.stats.vertices||triangles!==t.stats.triangles||seamVertices!==t.stats.seamVertices||triangles>60000||vertices>35000)throw Error('Actual world topology mismatch');return {vertices,triangles,seamVertices};
}
export const MACRO_LAYERS=['forest_floor','ambientcg_grass002','rocky_terrain'];
export function validatedMacroStats(stats,receipt){
 if(!Array.isArray(stats?.layers)||!Array.isArray(receipt))throw Error('Missing sampled CC0 macro statistics');
 const q=MACRO_LAYERS.map(layer=>{const s=stats.layers.find(x=>x.layer===layer),r=receipt.find(x=>x.asset===layer&&x.file.endsWith('_Diffuse.jpg'));if(!s||!r||r.license!=='CC0'||s.diffSha256!==r.sha256||!Array.isArray(s.linearMean)||s.linearMean.length!==3||s.linearMean.some(n=>!finite(n)||n<0||n>1)||!Array.isArray(s.blockLuminanceRatioP10P90)||s.blockLuminanceRatioP10P90.length!==2||s.blockLuminanceRatioP10P90.some(n=>!finite(n)||n<=0||n>3)||s.blockLuminanceRatioP10P90[0]>1||s.blockLuminanceRatioP10P90[1]<1||s.samplePixels!==1048576||s.blockSizePixels!==64)throw Error('Missing exact measured macro source '+layer);return s});
 if(q[1].linearMean[1]<=q[1].linearMean[0])throw Error('HOLD measured vegetation material not green-dominant');return q;
}
