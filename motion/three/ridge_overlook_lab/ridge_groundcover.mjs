/** Static original-source low understory on the new rooted ridge. No camera
 * coordinates or deletion, no claim of replacing required tree cover. */
import {grassGeometry} from '../vendor/proc-tree/src/grass.js';
import {makeScriptTriangleSampler} from '../script_world_triangle_sampler.mjs';
import {hash} from '../view_forest_sources/random.mjs';
const unit=(x,z,s)=>hash(x,z,s)/4294967296;
function segmentDistance(x,z,a,b){const dx=b[0]-a[0],dz=b[1]-a[1],u=Math.max(0,Math.min(1,((x-a[0])*dx+(z-a[1])*dz)/(dx*dx+dz*dz||1)));return Math.hypot(x-a[0]-u*dx,z-a[1]-u*dz);}
export function buildRidgeGroundcover({THREE:T,compiled,world,terrain,forest,mode}){
 if(mode!=='ridge-native-groundcover-lab'||world.seed!==2559739818||compiled.worlds[world.id]!==world||!forest.stats.geometryPass||forest.renderAuthorized!==false)throw Error('HOLD exact rooted ridge geometry');
 const surface=makeScriptTriangleSampler(T,world,terrain).at,seed=world.seed,models=[],group=new T.Group();group.name='ridge-native-low-grass';
 const mat=new T.MeshStandardMaterial({name:'wind-exposed ridge native grass',color:0xffffff,vertexColors:true,roughness:.91,side:T.DoubleSide});
 for(let i=0;i<4;i++){const g=grassGeometry({preset:'woodland',seed:(seed+i*127)%1000000,quality:'mobile',height:[.14,.18,.25,.32][i],width:[.017,.019,.022,.024][i],dryness:.15+.09*i,green:'#405d29',tips:'#a6aa54'},true);
  const a=g.attributes.position;g.computeBoundingBox();g.computeBoundingSphere();const base=g.boundingBox.min.y,roots=[];let radius=0;for(let j=0;j<a.count;j++){radius=Math.max(radius,Math.hypot(a.getX(j),a.getZ(j)));if(a.getY(j)-base<.005)roots.push([a.getX(j),a.getY(j),a.getZ(j)])}if(!roots.length||!g.index?.count)throw Error('HOLD missing actual grass geometry');models.push({g,base,roots,radius,tri:g.index.count/3,height:g.boundingBox.max.y-base})}
 const route=compiled.shots.flatMap(s=>s.cast.flatMap(t=>t.actions.map(a=>[a.start.xz_m,a.end.xz_m])));
 const trees=forest.nearRows.filter(t=>Math.hypot(t.x,t.z)<68),candidates=[],rejected={slope:0,route:0,trunk:0,root:0};let probes=0;
 for(const [spacing,lo,hi] of [[.50,0,17],[1.12,17,45],[2.6,45,66]]){const lim=Math.ceil(hi/spacing);for(let i=-lim;i<=lim;i++)for(let j=-lim;j<=lim;j++){const x=(i+.1+.8*unit(i,j,seed+91))*spacing,z=(j+.1+.8*unit(i,j,seed+101))*spacing,d=Math.hypot(x,z);if(d<lo||d>=hi)continue;
  const slope=Math.hypot(surface(x+.25,z)-surface(x-.25,z),surface(x,z+.25)-surface(x,z-.25))/.5;
  if(slope>.68){rejected.slope++;continue;}
  let k=Math.floor(unit(i,j,seed+13)*4);if(d<17||slope>.3)k%=2;const m=models[k],scale=.72+.56*unit(i,j,seed+63),rad=m.radius*scale;
  if(route.some(([a,b])=>segmentDistance(x,z,a,b)<.48+rad)){rejected.route++;continue;} // nominal swept body envelope, not camera
  if(trees.some(t=>Math.hypot(x-t.x,z-t.z)<t.foot+rad+.02)){rejected.trunk++;continue;}
  const y=surface(x,z),yaw=unit(i,j,seed+83)*Math.PI*2,co=Math.cos(yaw),si=Math.sin(yaw);let gap=0;
  for(const [rx,ry,rz] of m.roots){gap=Math.max(gap,y+(ry-m.base)*scale-surface(x+(co*rx+si*rz)*scale,z+(-si*rx+co*rz)*scale));probes++}
  const sink=Math.max(.006,gap+.004);if(sink>Math.min(.06,m.height*scale*.22)){rejected.root++;continue;}
  candidates.push({x,y,z,d,k,scale,rad,yaw,sink,key:lo+':'+i+':'+j,rank:unit(i,j,seed+571)})
 }}
 const budget=650000-forest.stats.actualTriangles;let triangles=0;const rows=[],bands=[0,0,0];const band=r=>r.d<17?0:r.d<45?1:2;
 // Fixed world radial LOD budget shares; seeded priority, no visible-frustum filtering.
 for(const [b,share] of [[0,.65],[1,.25],[2,.10]]){const cap=Math.floor(budget*share);let used=0;
  for(const r of candidates.filter(r=>band(r)===b).sort((a,b)=>a.rank-b.rank||a.key.localeCompare(b.key))){const n=models[r.k].tri;if(used+n>cap)continue;rows.push(r);used+=n;triangles+=n;bands[b]++;}
 }
 const matrix=new T.Matrix4(),q=new T.Quaternion(),axis=new T.Vector3(0,1,0),p=new T.Vector3(),s=new T.Vector3();
 for(let k=0;k<models.length;k++){const m=models[k],rs=rows.filter(r=>r.k===k);if(!rs.length)continue;const mesh=new T.InstancedMesh(m.g,mat,rs.length);mesh.name='source-ridge-grass-'+k;rs.forEach((r,i)=>mesh.setMatrixAt(i,matrix.compose(p.set(r.x,r.y-m.base*r.scale-r.sink,r.z),q.setFromAxisAngle(axis,r.yaw),s.setScalar(r.scale))));mesh.receiveShadow=true;mesh.castShadow=false;mesh.computeBoundingSphere();group.add(mesh);}
 group.updateMatrixWorld(true);
 let maxFloat=0,maxRayError=0,minRouteGap=Infinity,rayCount=0;const ray=new T.Raycaster(new T.Vector3(),new T.Vector3(0,-1,0)),stride=Math.max(1,Math.floor(rows.length/131));
 for(const [i,r] of rows.entries()){const m=models[r.k],co=Math.cos(r.yaw),si=Math.sin(r.yaw);
  for(const [rx,ry,rz] of m.roots)maxFloat=Math.max(maxFloat,r.y+(ry-m.base)*r.scale-r.sink-surface(r.x+(co*rx+si*rz)*r.scale,r.z+(-si*rx+co*rz)*r.scale));
  for(const [a,b] of route)minRouteGap=Math.min(minRouteGap,segmentDistance(r.x,r.z,a,b)-r.rad);
  if(i%stride===0){ray.ray.origin.set(r.x,600,r.z);const hit=ray.intersectObjects(terrain.meshes,false)[0];if(!hit)throw Error('Actual grass terrain hole');maxRayError=Math.max(maxRayError,Math.abs(hit.point.y-r.y));rayCount++;}
 }
 const combinedTriangles=forest.stats.actualTriangles+triangles,geometryPass=rows.length>=400&&bands.every(n=>n>0)&&maxFloat<=1e-7&&minRouteGap>=.48-1e-7&&rayCount>=100&&maxRayError<.002&&combinedTriangles<=650000;
 return{group,rows,stats:{geometryPass,seed,candidates:candidates.length,tufts:rows.length,bands,triangles,combinedTriangles,budget,probes,maxFloat,rayCount,maxRayError,minRouteGap,rejected,source:'native grassGeometry mobile indexed blades',treeCoverageUnchanged:true,sourceActorVerified:false,renderAuthorized:false,qualityHold:true}};
}
