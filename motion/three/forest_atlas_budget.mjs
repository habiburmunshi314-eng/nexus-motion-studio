/** Original NEXUS data-only atlas quality advisory. No renderer/scene route. */
const MIB=1024*1024, TILES=[128,192,256,384,512], GRID=5;
const finite=Number.isFinite, v3=v=>Array.isArray(v)&&v.length===3&&v.every(finite);
const dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0), sub=(a,b)=>a.map((x,i)=>x-b[i]);
const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
const norm=a=>{const n=Math.hypot(...a);if(n<1e-8)throw Error('Degenerate camera');return a.map(x=>x/n)};
/** Matches actual native source bake: centre of bounds and maximum source vertex radius, before atlas padding. */
export function measureSourceBounds(models){
 if(!Array.isArray(models)||models.length!==3)throw Error('Exactly three native source models required');
 return models.map(model=>{
  const b=model?.bounds;if(!b?.min||!b?.max)throw Error('Native model bounds missing');
  const lo=[b.min.x,b.min.y,b.min.z],hi=[b.max.x,b.max.y,b.max.z];if(!v3(lo)||!v3(hi)||hi.some((x,i)=>x<lo[i])||hi[1]<=lo[1])throw Error('Invalid source bounds');
  const center=lo.map((x,i)=>(x+hi[i])/2);let radius=0,vertices=0;
  for(const m of model.children??[]){const g=m.geometry,a=g?.attributes?.position;if(!g?.index?.count||!a?.count)continue;
   for(let i=0;i<a.count;i++){const p=[a.getX(i),a.getY(i),a.getZ(i)];if(!v3(p))throw Error('Nonfinite source geometry');radius=Math.max(radius,Math.hypot(...sub(p,center)));vertices++;}}
  if(!vertices||!finite(radius)||radius<=0)throw Error('Native source geometry missing');
  return {center,base:lo[1],height:hi[1]-lo[1],radius,vertices};
 });
}
function cameraBasis(v){if(!v3(v.eye)||!v3(v.target)||!finite(v.fov)||v.fov<30||v.fov>85||!finite(v.aspect)||v.aspect<.4||v.aspect>2.1)throw Error('Invalid preview camera');const f=norm(sub(v.target,v.eye)),r=norm(cross(f,[0,1,0])),u=cross(r,f),ty=Math.tan(v.fov*Math.PI/360);return {eye:v.eye,f,r,u,ty,tx:ty*v.aspect};}
function projected(row,b,c,H,W){
 const s=row.height/b.height, yaw=row.yaw,co=Math.cos(yaw),si=Math.sin(yaw),[x,y,z]=b.center;
 const p=[row.x+s*(co*x+si*z),row.y+(y-b.base)*s-row.sink,row.z+s*(-si*x+co*z)], d=sub(p,c.eye),X=dot(d,c.r),Y=dot(d,c.u),Z=dot(d,c.f),R=b.radius*s;
 if(Z+R<=.1)return 0;
 // Conservative projected bounding cube enclosing actual source sphere; no fake clipping of visible pixel bounds.
 if(Math.abs(X)>Math.max(0,Z)*c.tx+R*Math.hypot(1,c.tx)||Math.abs(Y)>Math.max(0,Z)*c.ty+R*Math.hypot(1,c.ty))return 0;
 if(Z-R<=.1)return Infinity;
 let xmin=Infinity,xmax=-Infinity,ymin=Infinity,ymax=-Infinity;
 for(const k of [-1,1])for(const i of [-1,1])for(const j of [-1,1]){const z1=Z+k*R,px=(X+i*R)/z1/c.tx*W/2,py=(Y+j*R)/z1/c.ty*H/2;xmin=Math.min(xmin,px);xmax=Math.max(xmax,px);ymin=Math.min(ymin,py);ymax=Math.max(ymax,py)}
 return Math.max(xmax-xmin,ymax-ymin);
}
/** Exact persistent bytes for 3 native source tree species, 5x5 views, two RGBA8 maps. Scratch target reused sequentially. */
export function atlasBytes(tiles){if(!Array.isArray(tiles)||tiles.length!==3||tiles.some(t=>!TILES.includes(t)))throw Error('Invalid atlas tiles');return tiles.reduce((n,t)=>n+GRID*GRID*t*t*8,0);}
export function adviseForestAtlas({rows,sourceBounds,views,heightPx=1920,maxMiB=72,padding=4,supersample=1,maxTextureSize=4096,mode}){
 if(mode!=='atlas-data-lab-preview')throw Error('Dormant atlas data advisory only');
 if(!Array.isArray(rows)||rows.length>3000||!Array.isArray(sourceBounds)||sourceBounds.length!==3||sourceBounds.some(b=>!v3(b?.center)||!finite(b.base)||!finite(b.height)||b.height<=0||!finite(b.radius)||b.radius<=0||!Number.isInteger(b.vertices)||b.vertices<1)||!Array.isArray(views)||!views.length||views.length>40||!Number.isInteger(heightPx)||heightPx<240||heightPx>4320||!finite(maxMiB)||maxMiB<1||maxMiB>256||!Number.isInteger(padding)||padding<2||padding>12||![1,2].includes(supersample)||!Number.isInteger(maxTextureSize)||maxTextureSize<640)throw Error('Invalid atlas data contract');
 const cams=views.map(cameraBasis),demands=[[],[],[]];
 for(const r of rows){if(r.geometry!=='impostor')continue;if(!Number.isInteger(r.model)||r.model<0||r.model>2||![r.x,r.y,r.z,r.height,r.yaw,r.sink].every(finite)||r.height<=0||r.sink<0)throw Error('Invalid impostor row');
  const px=Math.max(...cams.map((c,i)=>projected(r,sourceBounds[r.model],c,heightPx,heightPx*views[i].aspect)));
  if(px>0)demands[r.model].push({id:r.id,px});
 }
 const stats=tiles=>demands.map((a,i)=>{const usable=tiles[i]-padding*2,under=a.filter(r=>r.px>usable);return {species:i,visible:a.length,under:under.length,unbounded:a.filter(r=>!finite(r.px)).length,maxPx:a.length?Math.max(...a.map(q=>q.px)):0,tile:tiles[i],usableTexels:usable,maxShortfall:under.length?Math.max(...under.map(r=>r.px-usable)):0}});
 let best=null;
 for(const a of TILES)for(const b of TILES)for(const c of TILES){const tiles=[a,b,c],persistentBytes=atlasBytes(tiles),scratchBytes=12*(Math.max(...tiles)*supersample)**2,peakBytes=persistentBytes+scratchBytes;if(Math.max(...tiles)*GRID>maxTextureSize||Math.max(...tiles)*supersample>maxTextureSize||peakBytes>maxMiB*MIB)continue;
  const species=stats(tiles),under=species.reduce((n,s)=>n+s.under,0),deficit=species.reduce((n,s)=>n+Math.min(1e12,s.maxShortfall),0),rank=[under,deficit,peakBytes];
  if(!best||rank.some((x,i)=>rank.slice(0,i).every((v,j)=>v===best.rank[j])&&x<best.rank[i]))best={tiles,persistentBytes,scratchBytes,peakBytes,species,under,rank};
 }
 const baseline=stats([128,128,128]);
 return {mode,qualityHold:true,productionEligible:false,visualVerification:'HOLD_NATIVE_RENDER_REQUIRED',status:!best?'HOLD_MEMORY_BUDGET':!demands.some(a=>a.length)?'HOLD_NO_VISIBLE_IMPOSTORS':best.under?'HOLD_UNDERSAMPLED':'DATA_RESOLUTION_ADEQUATE_ONLY',baseline,best:best?{...best,rank:undefined}:null};
}
