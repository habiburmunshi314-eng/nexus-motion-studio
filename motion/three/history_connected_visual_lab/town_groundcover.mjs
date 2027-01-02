/** Original town-specific ground mantle field. Uses exact previously audited NEXUS shader attachment; no source media. */
import * as T from 'three';
import {attachFarCover} from 'nexus-mantle';
import {terrainGridHeight} from 'nexus-ground-grid';
import {coverNoise} from './landscape_variants.mjs';
const req=(q,m)=>{if(!q)throw Error(m)};
const smooth=(a,b,x)=>{let k=T.MathUtils.clamp((x-a)/(b-a),0,1);return k*k*(3-2*k);};
function pointIn(p,poly){let inPoly=false;for(let i=0,j=poly.length-1;i<poly.length;j=i++){const [x,y]=poly[i],[u,v]=poly[j];if((y>p[1])!==(v>p[1])&&p[0]<(u-x)*(p[1]-y)/(v-y)+x)inPoly=!inPoly;}return inPoly}
function segmentDistance(p,a,b){const dx=b[0]-a[0],dz=b[1]-a[1],t=T.MathUtils.clamp(((p[0]-a[0])*dx+(p[1]-a[1])*dz)/(dx*dx+dz*dz||1),0,1);return Math.hypot(p[0]-a[0]-dx*t,p[1]-a[1]-dz*t);}
export function townMasks(plan,mesh){
 const road=mesh.triangles.map(ids=>ids.map(i=>mesh.vertices_xz[i])),plots=plan.plots.map(p=>p.footprint),polys=[...road,...plots];
 const index=new Map(),cell=4;
 for(const poly of polys){const xs=poly.map(p=>p[0]),zs=poly.map(p=>p[1]);for(let i=Math.floor((Math.min(...xs)-2)/cell);i<=Math.floor((Math.max(...xs)+2)/cell);i++)for(let j=Math.floor((Math.min(...zs)-2)/cell);j<=Math.floor((Math.max(...zs)+2)/cell);j++){const k=i+':'+j,a=index.get(k)||[];a.push(poly);index.set(k,a);}}
 return {distance(x,z){const p=[x,z],list=index.get(Math.floor(x/cell)+':'+Math.floor(z/cell))||[];let d=Infinity;for(const poly of list){if(pointIn(p,poly))return 0;for(let i=0;i<poly.length;i++)d=Math.min(d,segmentDistance(p,poly[i],poly[(i+1)%poly.length]));}return d;},townMaxRadius:Math.max(...polys.flat().map(p=>Math.hypot(...p)))};
}
export function addTownGroundcover(terrain,plan,road,{labOnly=false}={}){
 req(labOnly===true,'Dormant town mantle only');const masks=townMasks(plan,road),bounds={xmin:-220,xmax:220,zmin:-220,zmax:220},resolution=384,data=new Uint8Array(resolution*resolution*4),dx=440/resolution;
 let protectedSamples=0,grassSamples=0,lowSlopeSum=0,lowSlopeCount=0,farSamples=0,coverSum=0,maxProtected=0;
 function sample(x,z){
  const h=terrainGridHeight([terrain],x,z),slope=Math.hypot(terrainGridHeight([terrain],x+1,z)-terrainGridHeight([terrain],x-1,z),terrainGridHeight([terrain],x,z+1)-terrainGridHeight([terrain],x,z-1))/2;
  const distance=masks.distance(x,z),wet=coverNoise(x/34,z/34,plan.seed+17),fine=coverNoise(x/7,z/7,plan.seed+71),r=Math.hypot(x,z);
  const protectedFactor=smooth(.25,1.6,distance);const cover=protectedFactor*(.78+.15*wet)*(1-smooth(.48,1.1,slope))*(1-smooth(95,190,h));
  const c=[T.MathUtils.lerp(.14,.075,wet),T.MathUtils.lerp(.24,.145,wet),T.MathUtils.lerp(.065,.037,wet)].map(v=>v*(.87+.25*fine));
  return {h,slope,distance,cover,c,r};
 }
 for(let j=0;j<resolution;j++)for(let i=0;i<resolution;i++){const x=bounds.xmin+(i+.5)*dx,z=bounds.zmin+(j+.5)*dx,s=sample(x,z),k=(j*resolution+i)*4;for(let n=0;n<3;n++)data[k+n]=Math.round(T.MathUtils.clamp(s.c[n],0,1)*255);data[k+3]=Math.round(s.cover*255);
  if(s.distance<=.25){protectedSamples++;maxProtected=Math.max(maxProtected,s.cover);}
  if(s.r>masks.townMaxRadius+4&&s.r<170){farSamples++;coverSum+=s.cover;if(s.slope<.42){lowSlopeCount++;lowSlopeSum+=s.cover;}}
  if(s.cover>.5)grassSamples++;
 }
 req(protectedSamples>100&&maxProtected===0&&farSamples>1000&&lowSlopeCount>1000&&lowSlopeSum/lowSlopeCount>.65,'Actual town mantle grid gate failed');
 // Existing exact source shader consumes original field; no trail approximation, displacement or new mesh.
 const field={data,bounds,resolution,metrics:{protectedSamples,grassSamples,farSamples,meanFarCover:coverSum/farSamples,lowSlopeCover:lowSlopeSum/lowSlopeCount,maxProtected,townMaxRadius:masks.townMaxRadius}};
 const result=attachFarCover(T,{terrainMeshes:[terrain],walkMeshes:[],field,strength:.94,mode:'far-groundcover-lab-preview'});
 return {metrics:result.metrics,masks};
}
