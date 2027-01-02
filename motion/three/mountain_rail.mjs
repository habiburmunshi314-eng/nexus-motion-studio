/** NEXUS aerial establishing camera for actor-free temperate mountain worlds.
 * Arc-distance table and binary-search inversion adapted from dollycurve
 * (MIT, Terry Jia 2026), commit 32daca8d873f7c234e3f3d0e46b38c4a0ed28f8c.
 * Original bounded cubic path positions, timing, target and clearance. */
import {terrainGridHeight} from './road_extension.mjs';
const clamp=(x,a,b)=>Math.max(a,Math.min(b,x));
function cubic(p,t){const u=1-t;return p[0].map((v,i)=>u*u*u*v+3*u*u*t*p[1][i]+3*u*t*t*p[2][i]+t*t*t*p[3][i]);}
export function arcTable(path,res=96){
 if(!Array.isArray(path)||path.length!==4||path.some(p=>!Array.isArray(p)||p.length!==3||p.some(v=>!Number.isFinite(v)))||!Number.isInteger(res)||res<16||res>1024)throw Error('Invalid mountain rail');
 const cum=new Float64Array(res+1);let prev=cubic(path,0);
 for(let i=1;i<=res;i++){const now=cubic(path,i/res);cum[i]=cum[i-1]+Math.hypot(...now.map((v,j)=>v-prev[j]));prev=now;}
 if(cum[res]<.1)throw Error('Degenerate mountain rail');
 return {cum,res,len:cum[res]};
}
export function arcToU(table,d){
 if(d<=0)return 0;if(d>=table.len)return 1;
 let lo=0,hi=table.cum.length-1;while(lo+1<hi){const mid=(lo+hi)>>1;if(table.cum[mid]<=d)lo=mid;else hi=mid;}
 const span=table.cum[lo+1]-table.cum[lo];return (lo+(span>0?(d-table.cum[lo])/span:0))/table.res;
}
export function createMountainRail(world,{style='push',seed,frames}){
 if(!['push','arc','pull'].includes(style)||!Number.isInteger(seed)||!Number.isInteger(frames)||frames<1||frames>900)throw Error('Invalid mountain camera settings');
 const side=(seed&1)?-1:1,shift=(((seed>>>9)%9)-4)*.72;
 // Entire path lies above near-tree canopy, not through roots or far trees.
 // Distinct rail types, physical positions in metres.
 const paths={
  push:[[shift,31,19],[shift-4*side,30,11],[shift-3*side,29,0],[shift+2*side,30,-11]],
  arc:[[-18*side,33,14],[-7*side,31,5],[7*side,31,5],[18*side,33,14]],
  pull:[[shift+3*side,29,-12],[shift+4*side,29,-2],[shift-1*side,32,9],[shift-4*side,34,19]]
 };
 const path=paths[style],table=arcTable(path),travel=Math.min(table.len,Math.max(0,(frames-1)/30*7.0)),start=(table.len-travel)/2;
 let minClearance=Infinity,maxStep=0,previous=null,rows=[];
 for(let i=0;i<frames;i++){
  const d=start+travel*i/Math.max(1,frames-1),p=cubic(path,arcToU(table,d)),u=i/Math.max(1,frames-1);
  // The target is continuous and independent from the camera tangent.
  const target=[shift*.65+side*7*(u-.5),world.heightAt(0,-230)+11,-230];
  const surface=terrainGridHeight(world.terrainMeshes,p[0],p[2]),clearance=p[1]-surface;
  if(previous)maxStep=Math.max(maxStep,Math.hypot(...p.map((v,j)=>v-previous[j])));
  minClearance=Math.min(minClearance,clearance);previous=p;rows.push({eye:p,target,clearance,frame:i});
 }
 if(minClearance<24||maxStep>7.05/30)throw Error('Unsafe mountain camera rail');
 let hash=2166136261;for(const r of rows)for(const v of [...r.eye,...r.target])hash=Math.imul(hash^Math.round(v*1000),16777619);
 return {rows,stats:{railStyle:style,railFrames:frames,railMinTerrainClearance:minClearance,railMaxStep:maxStep,railTravel:travel,railPathHash:(hash>>>0).toString(16).padStart(8,'0')}};
}

export function verifyRailGround(T,world,rail){
 const ray=new T.Raycaster(new T.Vector3(),new T.Vector3(0,-1,0)),skip=Math.max(1,Math.ceil(rail.rows.length/12)),samples=new Set([0,rail.rows.length-1]);for(let i=0;i<rail.rows.length;i+=skip)samples.add(i);
 let error=0;for(const i of samples){const r=rail.rows[i];ray.ray.origin.set(r.eye[0],500,r.eye[2]);const hit=ray.intersectObjects(world.terrainMeshes,false)[0];if(!hit)throw Error('Missing rendered rail ground');error=Math.max(error,Math.abs(r.eye[1]-hit.point.y-r.clearance));}
 if(error>.00015)throw Error('Rail ground sampler disagrees with actual mesh');
 return {...rail.stats,railGroundProbes:samples.size,railGroundError:error};
}
