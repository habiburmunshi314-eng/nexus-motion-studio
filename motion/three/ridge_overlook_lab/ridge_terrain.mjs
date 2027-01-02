/** New opt-in, script-seeded ridge formation. Build true 3D topography before
 * plant habitat or a camera is selected. Existing worlds unchanged. */
import {landscapeField} from '../landscape.mjs';
import {buildTerrainWorld} from '../procedural_world_terrain_lab/terrain.mjs';
import {validateNoTrailWorld} from '../script_world_macro_guard.mjs';
import {makeScriptTriangleSampler} from '../script_world_triangle_sampler.mjs';
const clamp=t=>Math.max(0,Math.min(1,t)),smo=t=>{t=clamp(t);return t*t*(3-2*t)},mix=(a,b,t)=>a+(b-a)*t;
export function makeRidgeTerrain(T,plan,{labOnly=false}={}){
 if(!labOnly||plan?.version!=='ridge-overlook-intent-lab-v1'||plan.terrain_profile!=='tropical_ridge_overlook_v1'||plan.render_authorized!==false)throw Error('HOLD explicit opt-in ridge plan needed');
 const c=plan.compiled,ids=Object.keys(c.worlds),w=c.worlds[ids[0]];
 if(ids.length!==1||w.biome!=='tropical_forest'||w.relief_m!==260||w.vegetation_cover!==.83||w.extent_m!==100||w.distance_m!==2600||w.era!=='modern'||w.sky!=='day'||w.water!=='none'||w.objects.length||c.shots.some(s=>s.cast.some(a=>a.actions.some(x=>x.kind!=='walk'||x.start.xz_m.some(v=>Math.abs(v)>8)||x.end.xz_m.some(v=>Math.abs(v)>8)))))throw Error('HOLD unsupported ridge world');
 const base=buildTerrainWorld(T,w,{labOnly:true}),{noise,fbm}=landscapeField(w.seed,'mountain'),D=w.distance_m;
 // A broad, lightly undulating crest with exposed forward slope, not
 // a flat platform. Valleys are cut between connected oblique ridgelines.
 // All terrain and habitat decisions are world-space, not camera-visible deletion.
 const raw=(x,z)=>{
   const micro=.25*(noise(x*.09,z*.09)-.5)+.10*(fbm(x*.17,z*.17)-.5),
       r=Math.hypot(x,z),warp=35*Math.sin(x*.008+(w.seed%311)*.013)+24*(fbm(x*.009,z*.01)-.5),
       decline=smo((z-15)/(150+12*Math.cos(x*.015))),sideDrop=smo((Math.abs(x)-18)/140),
       near=143-112*Math.max(decline,sideDrop)+micro,
       u=z+warp,band=(center,width)=>Math.exp(-Math.pow((u-center)/width,2)),
       folded=1-Math.abs(2*noise(x*.014,z*.012)-1),hills=fbm(x*.005+11,z*.004-19),
       ridge1=band(310,115)*(60+45*folded+35*hills),
       ridge2=band(700,215)*(108+64*folded+27*hills),
       ridge3=band(1420,330)*(120+76*folded+38*hills),
       ridge4=band(2200,490)*(128+72*folded+48*hills),
       rear=(z<0?92*smo((-z-35)/200)*(.7+.3*hills):0),
       valley=15+26*hills+8*fbm(x*.021,z*.022);
   const distant=valley+Math.max(ridge1,ridge2,ridge3,ridge4,rear);
   return mix(near,distant,smo((r-42)/180));
 };
 // Rebuild a single normalized height function on all exact tile boundaries.
 let lo=Infinity,hi=-Infinity;for(const m of base.meshes){const p=m.geometry.attributes.position;for(let i=0;i<p.count;i++){const y=raw(p.getX(i),p.getZ(i));lo=Math.min(lo,y);hi=Math.max(hi,y)}}
 const height=(x,z)=>(raw(x,z)-lo)*w.relief_m/(hi-lo);
 let min=Infinity,max=-Infinity;
 for(const m of base.meshes){const g=m.geometry,p=g.attributes.position,n=g.attributes.normal;for(let i=0;i<p.count;i++){const x=p.getX(i),z=p.getZ(i),y=height(x,z),
   dx=(height(x+.5,z)-height(x-.5,z)),dz=(height(x,z+.5)-height(x,z-.5)),len=Math.hypot(dx,1,dz);
   p.setY(i,y);n.setXYZ(i,-dx/len,1/len,-dz/len);min=Math.min(min,p.getY(i));max=Math.max(max,p.getY(i));}
   p.needsUpdate=true;n.needsUpdate=true;g.computeBoundingBox();g.computeBoundingSphere();m.updateMatrixWorld(true);
 }
 base.stats.actualBounds.minY=min;base.stats.actualBounds.maxY=max;base.stats.actualReliefM=max-min;
 const topo=validateNoTrailWorld(T,w,base),surface=makeScriptTriangleSampler(T,w,base).at;
 let roots=0,maxRouteSlope=0,maxRouteStep=0;let prev=null;
 for(let k=0;k<=c.total_ticks;k++){
   const sh=c.shots.find(s=>k>=s.start_tick&&k<s.end_tick)||c.shots.at(-1),a=sh.cast[0].actions[0],f=clamp((k-sh.start_tick-a.start_tick)/a.ticks),
   x=mix(a.start.xz_m[0],a.end.xz_m[0],f),z=mix(a.start.xz_m[1],a.end.xz_m[1],f),y=surface(x,z);
   maxRouteSlope=Math.max(maxRouteSlope,Math.hypot(surface(x+.25,z)-surface(x-.25,z),surface(x,z+.25)-surface(x,z-.25))/.5);
   if(prev!==null)maxRouteStep=Math.max(maxRouteStep,Math.abs(y-prev));prev=y;roots++;
 }
 const ray=new T.Raycaster(new T.Vector3(),new T.Vector3(0,-1,0));let rayErr=0,rayCount=0;
 for(const [a,b] of [[-30,30],[-2000,2000]])for(let i=0;i<=10;i++)for(let j=0;j<=10;j++){const x=mix(a,b,i/10),z=mix(a,b,j/10);ray.ray.origin.set(x,1000,z);const hit=ray.intersectObjects(base.meshes,false)[0];if(!hit)throw Error('Terrain hole');rayErr=Math.max(rayErr,Math.abs(hit.point.y-surface(x,z)));rayCount++;}
 // Physically exposed steep/rocky crest and drop; future vegetation chooses
 // habitat from terrain, not from a camera-dependent mask.
 const crestY=surface(0,0),forwardValleyY=surface(0,180),drop=crestY-forwardValleyY;
 const stats={...topo,seed:w.seed,roots,maxRouteSlope,maxRouteStep,rayErr,rayCount,actualRelief:max-min,crestY,forwardValleyY,drop,
   geometryPass:Math.abs(max-min-w.relief_m)<.005&&roots===c.total_ticks+1&&maxRouteSlope<.15&&maxRouteStep<.02&&rayErr<.002&&drop>=65,
   visualHold:true,renderAuthorized:false};
 return {terrain:base,world:w,stats,renderAuthorized:false};
}
