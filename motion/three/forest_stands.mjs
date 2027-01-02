/** NEXUS far forest. Jittered-grid cell hashing and noise-weighted stands
 * adapted from SeedThree src/core/forest-scatter.js (MIT, © 2026 SkyeShark,
 * commit 9724261220eea1030db78ad8dcce3031335a1015). Original bounded placement,
 * terrain sampling and Three/WebGL instancing. Uses existing WeedsJS geometry.
 * No billboard, source image or copyrighted model. */
import {terrainGridHeight} from './road_extension.mjs';
const clamp=(v,a,b)=>Math.min(b,Math.max(a,v)),mix=(a,b,t)=>a+(b-a)*t;
function smooth(a,b,v){const t=clamp((v-a)/(b-a),0,1);return t*t*(3-2*t);}
export function hashCell(i,j,k){
 let h=Math.imul(i|0,0x8da6b343)^Math.imul(j|0,0xd8163841)^Math.imul(k|0,0xcb1ab31f);
 h=Math.imul(h^(h>>>15),0x2c1b3c6d);h=Math.imul(h^(h>>>12),0x297a2d39);h^=h>>>15;return(h>>>0)/4294967296;
}
function noise(x,z,seed){
 const i=Math.floor(x),j=Math.floor(z),fx=x-i,fz=z-j,u=fx*fx*(3-2*fx),v=fz*fz*(3-2*fz);
 return mix(mix(hashCell(i,j,seed),hashCell(i+1,j,seed),u),mix(hashCell(i,j+1,seed),hashCell(i+1,j+1,seed),u),v);
}
export function scatterStands(seed,surface,trail,existing=[],minDepth=-42){
 if(!Number.isInteger(seed)||seed<0||seed>0xffffffff||![-42,-120].includes(minDepth))throw Error('Invalid forest seed');
 const rows=[],spacing=6.9,stream=(seed*8)|0;
 for(let j=-66;j<-5;j++)for(let i=-30;i<30;i++){
  const x=(i+.5+(hashCell(i,j,stream+2)-.5)*.84)*spacing,z=(j+.5+(hashCell(i,j,stream+3)-.5)*.84)*spacing;
  if(z>minDepth||Math.abs(x-trail(z))<6.2||existing.some(p=>Math.hypot(x-p.at[0],z-p.at[2])<4.4))continue;
  const d=surface(x,z),slope=Math.hypot((surface(x+2,z)-surface(x-2,z))/4,(surface(x,z+2)-surface(x,z-2))/4);
  const n=.72*noise(x/44,z/44,stream+11)+.28*noise(x/16+12,z/16-9,stream+12);
  const cover=(.27+.63*smooth(.28,.68,n))*(1-smooth(.32,.87,slope))*(1-smooth(104,175,d));
  if(hashCell(i,j,stream+1)>=cover)continue;
  const species=hashCell(i,j,stream+4)<(.12+.60*noise(x/73+17,z/73-9,stream+17))?0:1;
  const scale=mix(.51,.96,hashCell(i,j,stream+5)),turn=hashCell(i,j,stream+6)*Math.PI*2,tone=mix(.74,1.03,hashCell(i,j,stream+7));
  rows.push({x,y:d-.08,z,scale,turn,tone,species,rank:hashCell(i,j,stream+8),slope});
 }
 // Stable budget. Existing foreground trees remain separate; no camera or actor obstacles are added.
 rows.sort((a,b)=>a.rank-b.rank);
 return rows.slice(0,1150);
}
export function createDistantStands({scene,THREE:T,seed,trail,terrainMeshes,places,growConifer,growTree,minDepth=-42}){
 const surface=(x,z)=>terrainGridHeight(terrainMeshes,x,z),rows=scatterStands(seed,surface,trail,places,minDepth);
 if(rows.length<250)throw Error('Distant forest is too sparse');
 const models=[growConifer({seed:(seed+3841)>>>0,height:15,spread:3.9,whorls:16,arms:9}),growTree('oak',{seed:(seed+7193)>>>0,detail:'far',density:.8})];
 const group=new T.Group(),obj=new T.Object3D(),color=new T.Color();group.name='nexus-distant-stands-v1';let triangles=0;
 const wood=new T.MeshStandardMaterial({vertexColors:true,roughness:.96}),leaf=new T.MeshStandardMaterial({vertexColors:true,roughness:.91,side:T.DoubleSide});
 for(let k=0;k<2;k++){
  const subset=rows.filter(p=>p.species===k);
  if(subset.length<10)throw Error('Distant stand has no species mix');
  for(let m=0;m<2;m++){
   const geo=models[k][m?'leaves':'wood'];const mesh=new T.InstancedMesh(geo,m?leaf:wood,subset.length);
   for(let i=0;i<subset.length;i++){const p=subset[i];obj.position.set(p.x,p.y,p.z);obj.rotation.set(0,p.turn,0);obj.scale.setScalar(p.scale);obj.updateMatrix();mesh.setMatrixAt(i,obj.matrix);mesh.setColorAt(i,color.setScalar(p.tone));}
   mesh.instanceMatrix.needsUpdate=true;mesh.computeBoundingSphere();mesh.castShadow=false;mesh.receiveShadow=true;group.add(mesh);
   triangles+=(geo.index?.count??geo.attributes.position.count)/3*subset.length;
  }
 }
 scene.add(group);scene.updateMatrixWorld(true);
 // Independent rendered-ground raycasts (not the analytical height sampler).
 const ray=new T.Raycaster(new T.Vector3(),new T.Vector3(0,-1,0));let maxError=0,probes=0;
 for(let i=0;i<rows.length;i+=Math.max(1,Math.floor(rows.length/24))){const p=rows[i];ray.ray.origin.set(p.x,500,p.z);const h=ray.intersectObjects(terrainMeshes,false)[0];if(!h)throw Error('Stand outside actual terrain');maxError=Math.max(maxError,Math.abs(h.point.y-p.y-.08));probes++;}
 if(maxError>.00015||probes<24||triangles>900000)throw Error('Distant tree root/budget failed '+JSON.stringify({maxError,probes,triangles}));
 const counts=[rows.filter(p=>p.species===0).length,rows.filter(p=>p.species===1).length];
 let hash=2166136261;for(const p of rows)for(const v of [p.x,p.y,p.z,p.scale,p.turn,p.species])hash=Math.imul(hash^Math.round(v*1000),16777619);
 return {group,stats:{standTrees:rows.length,standSpecies:counts,standTriangles:triangles,standRootError:maxError,standProbes:probes,standLayoutHash:(hash>>>0).toString(16).padStart(8,'0')}};
}
