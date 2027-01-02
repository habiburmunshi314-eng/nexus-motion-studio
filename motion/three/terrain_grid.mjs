/** Exact triangle interpolation of an actual terrain grid's rendered Float32
 * vertices. No analytic-height substitute, GPU-displaced surfaces or changes
 * to collision geometry. This fast sampler is limited to regular descending-Z
 * rows with monotonically increasing X. */
export function sampleTerrainGrid(mesh,x,z){
 const p=mesh.geometry?.attributes?.position,g=mesh.userData?.nexusGrid;
 if(!p||!g||!Number.isInteger(g.rows)||!Number.isInteger(g.cols)||g.rows<2||g.cols<2||p.count!==g.rows*g.cols)throw Error('Unverified grid');
 const {rows,cols}=g,eps=2e-6,zz=j=>p.getZ(j*cols);
 if(z>zz(0)+eps||z<zz(rows-1)-eps)return null;
 let lo=0,hi=rows-1;
 while(hi-lo>1){const m=(lo+hi)>>1;if(z<=zz(m))lo=m;else hi=m;}
 const dz=zz(hi)-zz(lo);if(!(dz<0))throw Error('Non-descending terrain rows');
 const t=Math.max(0,Math.min(1,(z-zz(lo))/dz)),rx=i=>p.getX(lo*cols+i)*(1-t)+p.getX(hi*cols+i)*t;
 if(x<rx(0)-eps||x>rx(cols-1)+eps)return null;
 let l=0,r=cols-1;
 while(r-l>1){const m=(l+r)>>1;if(x>=rx(m))l=m;else r=m;}
 const a=lo*cols+l,b=a+1,c=a+cols,d=c+1;
 const tri=(i,j,k)=>{
  const ax=p.getX(i),az=p.getZ(i),bx=p.getX(j),bz=p.getZ(j),cx=p.getX(k),cz=p.getZ(k);
  const den=(bz-cz)*(ax-cx)+(cx-bx)*(az-cz);if(Math.abs(den)<1e-12)throw Error('Degenerate grid triangle');
  const u=((bz-cz)*(x-cx)+(cx-bx)*(z-cz))/den,v=((cz-az)*(x-cx)+(ax-cx)*(z-cz))/den,w=1-u-v;
  if(Math.min(u,v,w)<-eps)return null;
  return u*p.getY(i)+v*p.getY(j)+w*p.getY(k);
 };
 const y=tri(a,b,c)??tri(b,d,c);if(y===null||!Number.isFinite(y))throw Error('Grid point not within displayed triangles');return y;
}
export function makeTerrainGridSampler(meshes){
 if(!Array.isArray(meshes)||!meshes.length)throw Error('Missing displayed terrain grids');
 return (x,z)=>{for(const m of meshes){const y=sampleTerrainGrid(m,x,z);if(y!==null)return y;}return null;};
}
