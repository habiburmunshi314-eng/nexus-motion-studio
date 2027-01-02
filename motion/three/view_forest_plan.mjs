/** Original NEXUS world-anchored shot-visible canopy planner. The exact
 * Apache 2.0 blue-noise sampler is adapted in view_forest_sources.
 * Camera-independent world placements, shot-frustum-dependent render subset,
 * and frozen per-shot geometry tier for timeline/shard determinism.
 */
import {poissonDisk} from './view_forest_sources/poisson.mjs';
import {hash} from './view_forest_sources/random.mjs';
const cap=(v,a,b)=>Math.max(a,Math.min(b,v));
const unit=(i,j,k)=>hash(i,j,k)/4294967296;
const species=['Kapok','Wild Fig','Açaí Palm'];
const defaults={xmin:-220,xmax:220,zmin:-510,zmax:25};
export function buildCanopyPlan({THREE:T,seed,surface,trail,views,bounds=defaults,exclude=()=>false,density=.91,tileSize=64,spacing=10.6,maxTrees=780,heroCap=18,midCap=32,fernCap=110,footRatios=[.23,.17,.06],protectedRoutes=[],protectedAreas=[],seat=()=>({sink:.035})}){
 if(typeof seat!=='function'||!Array.isArray(protectedAreas)||protectedAreas.length>64||protectedAreas.some(a=>!Array.isArray(a.center)||a.center.length!==2||a.center.some(n=>!Number.isFinite(n))||!Number.isFinite(a.radius)||a.radius<.25)||!Array.isArray(footRatios)||footRatios.length!==3||footRatios.some(n=>!Number.isFinite(n)||n<0||n>.5)||!Array.isArray(protectedRoutes)||protectedRoutes.length>16||protectedRoutes.some(r=>!Array.isArray(r.points)||r.points.length<2||r.points.length>100||!Number.isFinite(r.clearance)||r.clearance<.25||r.points.some(p=>!Array.isArray(p)||p.length!==2||p.some(n=>!Number.isFinite(n))))||!Number.isInteger(seed)||seed<0||seed>0xffffffff||typeof surface!=='function'||typeof trail!=='function'||typeof exclude!=='function'||!Array.isArray(views)||!views.length||views.length>40||!Object.values(bounds).every(Number.isFinite)||bounds.xmax-bounds.xmin>600||bounds.zmax-bounds.zmin>600||bounds.xmax<=bounds.xmin||bounds.zmax<=bounds.zmin||tileSize!==64||spacing<7||spacing>20||density<.2||density>1||!Number.isInteger(maxTrees)||maxTrees<20||maxTrees>1400||!Number.isInteger(heroCap)||heroCap<4||heroCap>24||!Number.isInteger(midCap)||midCap<0||midCap>36||!Number.isInteger(fernCap)||fernCap<0||fernCap>128)throw Error('Invalid forest plan contract');
 const cameras=views.map(v=>{
  if(!v.eye||!v.target||v.eye.length!==3||v.target.length!==3||![...v.eye,...v.target,v.fov,v.aspect].every(Number.isFinite)||v.fov<30||v.fov>85||v.aspect<.4||v.aspect>2.1)throw Error('Invalid forest camera');
  const c=new T.PerspectiveCamera(v.fov,v.aspect,.1,1000);c.position.set(...v.eye);c.lookAt(...v.target);c.updateMatrixWorld(true);
  const f=new T.Frustum().setFromProjectionMatrix(new T.Matrix4().multiplyMatrices(c.projectionMatrix,c.matrixWorldInverse));
  return {c,f,eye:c.position.clone(),target:new T.Vector3(...v.target)};
 });
 const p3=new T.Vector3(),sphere=new T.Sphere(),rows=[],all=[],tileCounts={};let rootRejected=0;
 function score(x,y,z,h,r=h*.65){let score=0,dist=Infinity,near=Infinity; sphere.center.set(x,y+h*.54,z);sphere.radius=r+1;
  for(const {c,f,eye} of cameras){const d=eye.distanceTo(sphere.center);near=Math.min(near,Math.hypot(x-eye.x,z-eye.z));if(!f.intersectsSphere(sphere))continue;dist=Math.min(dist,d);score=Math.max(score,r/Math.max(1,d)*c.projectionMatrix.elements[5]);}return{score,dist,near};
 }
 function safe(x,z,r){
  const near=protectedAreas.some(a=>Math.hypot(x-a.center[0],z-a.center[1])<r+a.radius)||protectedRoutes.some(route=>route.points.slice(1).some((b,i)=>{const a=route.points[i],dx=b[0]-a[0],dz=b[1]-a[1],k=cap(((x-a[0])*dx+(z-a[1])*dz)/(dx*dx+dz*dz||1),0,1);return Math.hypot(x-a[0]-k*dx,z-a[1]-k*dz)<r+route.clearance;}));
  return !near&&Math.abs(x-trail(z))>r+1.15&&!exclude(x,z,r);
 }
 const source=(x,z)=>{try{return surface(x,z)}catch{return NaN}};
 for(let ti=Math.floor(bounds.xmin/tileSize);ti<Math.ceil(bounds.xmax/tileSize);ti++)for(let tj=Math.floor(bounds.zmin/tileSize);tj<Math.ceil(bounds.zmax/tileSize);tj++){
  const points=poissonDisk(ti*tileSize,tj*tileSize,tileSize,spacing,seed),tile=ti+':'+tj;tileCounts[tile]=0;
  for(let j=0;j<points.length;j+=3){let x=points[j],z=points[j+1];if(x<bounds.xmin||x>bounds.xmax||z<bounds.zmin||z>bounds.zmax)continue;
   const i=Math.round(x*100),k=Math.round(z*100),r=points[j+2],y=source(x,z),slope=Math.hypot(source(x+1,z)-source(x-1,z),source(x,z+1)-source(x,z-1))/2;
   if(!Number.isFinite(y)||!Number.isFinite(slope)||slope>1.05||r>density*(1-.24*slope)||y>166)continue;
   const type=unit(i,k,seed+33)<(.16+.38*cap((slope-.18)/.65,0,1))?2:unit(i,k,seed+17)<.52?0:1,h=(type===2?13:24)*(.7+.48*unit(i,k,seed+66)),foot=Math.max(.55,footRatios[type]*h*1.06);
   if(!safe(x,z,foot))continue;
   const key=i+':'+k,placement={id:key,x,y,z,height:h,foot,species:species[type],model:type,tile,yaw:unit(i,k,seed+81)*Math.PI*2,tone:.80+.18*unit(i,k,seed+107),rank:unit(i,k,seed+133),slope};
   const contact=seat(placement);if(!contact){rootRejected++;continue;}Object.assign(placement,contact);all.push(placement);const q=score(x,y,z,h);if(q.score>.009)rows.push({...placement,...q});tileCounts[tile]++;
  }
 }
 // Round-robin across cells in each projected-distance tier; avoid one
 // nearby crowded cell consuming every far skyline placement. Priority only
 // controls visibility subset, never canonical points or their locations.
 const tiers=[rows.filter(r=>r.dist<65),rows.filter(r=>r.dist>=65&&r.dist<170),rows.filter(r=>r.dist>=170)];
 const selected=[],limits=[.23,.35,.42].map(f=>Math.floor(maxTrees*f));
 for(let t=0;t<3;t++){
  const cells=new Map();for(const r of tiers[t]){let a=cells.get(r.tile)??[];a.push(r);cells.set(r.tile,a)}
  for(const a of cells.values())a.sort((a,b)=>b.score-a.score||a.id.localeCompare(b.id));
  let q=[...cells.values()].sort((a,b)=>b[0].score-a[0].score||a[0].tile.localeCompare(b[0].tile)),count=0;
  while(q.length&&count<limits[t]){const tail=[];for(const a of q){if(count>=limits[t])break;selected.push({...a.shift(),tier:t});count++;if(a.length)tail.push(a)}q=tail;}
 }
 const hero=new Set(selected.filter(r=>r.near<45&&r.score>.13&&r.sink<=.45).sort((a,b)=>b.score-a.score||a.id.localeCompare(b.id)).slice(0,heroCap).map(q=>q.id));
 const mid=new Set(selected.filter(r=>!hero.has(r.id)&&r.dist<150&&r.score>.055&&r.sink<=Math.min(1.35,r.height*.065)).sort((a,b)=>b.score-a.score||a.id.localeCompare(b.id)).slice(0,midCap).map(r=>r.id));
 selected.forEach(r=>r.geometry=hero.has(r.id)?'mesh':mid.has(r.id)?'mid':'impostor');
 // Cheap actual fern cards at visible forest edges, not in the road or
 // on slopes/trunks. Every x/z generated by a separate seamless world grid.
 const ferns=[];
 const nearBounds={xmin:-95,xmax:95,zmin:-142,zmax:24};
 for(let ti=-3;ti<=2;ti++)for(let tj=-5;tj<=0;tj++){
  const pts=poissonDisk(ti*32,tj*32,32,3.0,(seed^0x9af3)>>>0);
  for(let i=0;i<pts.length;i+=3){let x=pts[i],z=pts[i+1],y=source(x,z);if(x<nearBounds.xmin||x>nearBounds.xmax||z<nearBounds.zmin||z>nearBounds.zmax||!Number.isFinite(y)||!safe(x,z,.75)||all.some(p=>Math.hypot(p.x-x,p.z-z)<p.foot+.45))continue;
   const h=.65+.50*pts[i+2],q=score(x,y,z,h,1.2);if(q.score<.007||q.near>95)continue;ferns.push({id:'fern:'+Math.round(x*100)+':'+Math.round(z*100),x,y,z,height:h,foot:.8,species:'Boston Fern',model:3,tile:ti+':'+tj,yaw:pts[i+2]*6.283,tone:.85+.13*pts[i+2],...q,tier:0,geometry:'mesh',sink:.035});
  }
 }
 ferns.sort((a,b)=>b.score-a.score||a.id.localeCompare(b.id));const under=ferns.slice(0,fernCap);const leafy=under.filter(r=>r.near<32).slice(0,20);for(const r of leafy){r.species='Split Leaf Philodendron';r.model=4;r.height=1.35+r.tone*.63;}selected.push(...under);
 return {rows:selected,all,tileCounts,counts:{all:all.length,rootRejected,visible:rows.length,tiers:tiers.map(a=>a.length),selected:selected.length,hero:hero.size,mid:mid.size,ferns:Math.min(ferns.length,fernCap),philodendron:leafy.length}};
}
