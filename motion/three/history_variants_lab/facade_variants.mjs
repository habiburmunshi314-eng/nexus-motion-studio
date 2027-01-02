/** Original dormant history material/architecture variation. No external assets. */
const req=(q,m)=>{if(!q)throw Error(m)};
function hash(s){let h=2166136261;for(const ch of s)h=Math.imul(h^ch.charCodeAt(0),16777619);return h>>>0}
export function variantProfile(seed,id,stories){
 req(Number.isInteger(seed)&&typeof id==='string'&&[1,2,3].includes(stories),'Invalid historic identity');
 const n=hash(seed+':'+id),family=['stoneBase','timberBase','stoneFull','plasterLime'][n%4];
 return {family,wallTint:[0xd2c1a3,0xe9e0cc,0xb4b098,0xdbccaf,0xd2d4c4,0xead2b5][(n>>>4)%6],stoneTint:[0xbcb1a1,0xaba99c,0xc3b6a2][(n>>>8)%3],trimTint:[0x8b654b,0x795137,0x9d7956,0x6e6251][(n>>>11)%4],roofType:stories>1&&((n>>>13)%3===0)?'halfHip':'gable',roofVariant:(n>>>16)%3,awning:false,key:n};
}
export function splitStructuralPanel(rect,baseHeight,family){
 const level=family==='stoneFull'?'stone':family==='plasterLime'?'plaster':null;
 if(level)return [{...rect,finish:level}];
 const lower=family==='stoneBase'?'stone':'plaster',upper='plaster';
 if(rect.y1<=baseHeight)return [{...rect,finish:lower}];if(rect.y0>=baseHeight)return [{...rect,finish:upper}];
 return [{...rect,y1:baseHeight,finish:lower},{...rect,y0:baseHeight,finish:upper}];
}
const area=r=>(r.x1-r.x0)*(r.y1-r.y0);
const overlaps=(a,b)=>Math.min(a.x1,b.x1)-Math.max(a.x0,b.x0)>1e-8&&Math.min(a.y1,b.y1)-Math.max(a.y0,b.y0)>1e-8;
export function structuralFinishes(f,plot,profile){
 const split=f.wall_panels.flatMap(r=>splitStructuralPanel(r,Math.min(plot.height,plot.floorHeight),profile.family));let expected=f.wall_panels.reduce((n,r)=>n+area(r),0),now=split.reduce((n,r)=>n+area(r),0);
 req(Math.abs(expected-now)<1e-7,'Structural panel area altered');for(const c of split)for(const o of f.preexisting_openings)req(!overlaps(c,o),'Structural aperture blocked');return split;
}
export function timberBraces(f,plot,profile){
 if(!['timberBase','stoneBase'].includes(profile.family)||plot.stories<2)return [];
 // Fit authentic straight braces into connected solid rectangular panels only.
 // Keep a clearance margin from all pre-existing trim/apertures; no decoration floats over holes.
 const occupied=[...f.preexisting_openings,...f.trim.map(t=>t.rect)];
 const rows=[];for(const r of f.wall_panels){const lo=Math.max(r.y0,plot.floorHeight+.17),hi=r.y1;
  if(r.x1-r.x0<.45||hi-lo<.45)continue;
  const width=r.x1-r.x0,height=hi-lo,margin=.105;
  // Prefer longer wall piers, and avoid overfilling small cells.
  if(width<.75&&height<.80)continue;
  const a={x0:r.x0+margin,x1:r.x1-margin,y0:lo+margin,y1:hi-margin};
  if(a.x1-a.x0<.25||a.y1-a.y0<.25||occupied.some(q=>overlaps(a,q)))continue;
  const flip=(hash(profile.key+':'+f.side+':'+r.x0+':'+r.y0)&1)===1;
  rows.push({...a,flip,depth:.055,width:.09});
  occupied.push(a);
  if(rows.length>=12)break;
 }
 for(const r of rows)for(const o of [...f.preexisting_openings,...f.trim.map(t=>t.rect)])req(!overlaps(r,o),'Brace crosses structural opening or trim');
 return rows;
}
export function roofVariant(plot,roof,profile){
 const w=plot.width/2,d=plot.depth/2,e=roof.overhang_m,h=plot.height,r=roof.ridge_m,eh=roof.eave_m;
 if(profile.roofType==='gable')return {verts:roof.vertices_local,faces:roof.faces,gables:[[-w,h,-d],[w,h,-d],[0,r,-d],[-w,h,d],[w,h,d],[0,r,d]],gableFaces:[[0,1,2],[3,4,5]],edges:[[0,1],[1,4],[0,3],[4,5],[3,2],[2,5]]};
 const cut=Math.min(d*.30,.72),top=h+(r-h)*.62,x=w*.38;
 // Half-hip roof: truncate each gable to trapezoidal end wall. Slope and height retain source envelope.
 const verts=[[-w-e,eh,-d-e],[w+e,eh,-d-e],[-w-e,eh,d+e],[w+e,eh,d+e],[-x,top,-d-e],[x,top,-d-e],[-x,top,d+e],[x,top,d+e],[0,r,-d+cut],[0,r,d-cut]];
 const faces=[[0,4,8,9,6,2],[1,3,7,9,8,5],[4,5,8],[6,9,7]];
 const t=e/(e+cut),gx=x*(1-t),gy=top+(r-top)*t;const gables=[[-w,h,-d],[w,h,-d],[gx,gy,-d],[-gx,gy,-d],[-w,h,d],[w,h,d],[gx,gy,d],[-gx,gy,d]];
 const gableFaces=[[0,1,2,3],[4,5,6,7]];
 return {verts,faces,gables,gableFaces,edges:[[0,4],[4,5],[5,1],[2,6],[6,7],[7,3],[0,2],[1,3],[8,9]]};
}
