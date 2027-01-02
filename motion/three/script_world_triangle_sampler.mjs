/** Actual indexed nine-tile triangle surface sampler; no nexusGrid mutation. */
import {validateNoTrailWorld} from './script_world_macro_guard.mjs';
const find=(a,x)=>{let l=0,r=a.length-1;while(r-l>1){const m=(l+r)>>1;if(a[m]<=x)l=m;else r=m;}return l};
export function makeScriptTriangleSampler(T,w,t){
 validateNoTrailWorld(T,w,t);
 const tiles=t.meshes.map(m=>{const p=m.geometry.attributes.position,idx=m.geometry.index;let cols=1;while(cols<p.count&&p.getZ(cols)===p.getZ(0))cols++;const rows=p.count/cols;if(!Number.isInteger(rows)||rows<2||cols<2||idx.count!==6*(rows-1)*(cols-1))throw Error('Invalid actual grid topology');
 const xs=Array.from({length:cols},(_,i)=>p.getX(i)),zs=Array.from({length:rows},(_,j)=>p.getZ(j*cols));
 if(xs.some((x,i)=>i>0&&x<=xs[i-1])||zs.some((z,i)=>i>0&&z<=zs[i-1]))throw Error('Nonmonotonic actual grid');
 for(let j=0;j<rows;j++)for(let i=0;i<cols;i++){let k=j*cols+i;if(p.getX(k)!==xs[i]||p.getZ(k)!==zs[j])throw Error('Actual grid axis mismatch');if(i<cols-1&&j<rows-1){const q=6*(j*(cols-1)+i),a=[k,k+cols,k+1,k+1,k+cols,k+cols+1];for(let u=0;u<6;u++)if(idx.getX(q+u)!==a[u])throw Error('Actual triangle order mismatch')}}
 return {m,p,xs,zs,cols,rows};
 });
 return {tiles,at(x,z){if(!Number.isFinite(x)||!Number.isFinite(z))throw Error('Invalid surface position');const q=tiles.find(q=>x>=q.xs[0]&&x<=q.xs.at(-1)&&z>=q.zs[0]&&z<=q.zs.at(-1));if(!q)throw Error('Outside actual world');const i=find(q.xs,x),j=find(q.zs,z),u=(x-q.xs[i])/(q.xs[i+1]-q.xs[i]),v=(z-q.zs[j])/(q.zs[j+1]-q.zs[j]),k=j*q.cols+i,a=q.p.getY(k),b=q.p.getY(k+1),c=q.p.getY(k+q.cols),d=q.p.getY(k+q.cols+1);return u+v<=1?a+u*(b-a)+v*(c-a):d+(1-u)*(c-d)+(1-v)*(b-d);}};
}
