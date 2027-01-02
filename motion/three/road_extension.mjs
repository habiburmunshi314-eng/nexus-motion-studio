/** Original scenic road continuation. Only the unchanged central 98m is
 *  a collision plane. Curved, graded extensions are rendered background. */
const clamp=(n,a,b)=>Math.max(a,Math.min(b,n)),smooth=t=>{t=clamp(t,0,1);return t*t*(3-2*t);};
export const roadLimits={near:24,far:-74,min:-214,max:165,width:8.8};
export function routeCenter(z){
 // C1-continuous tangent at joins; gentle S-bends, then vanish into distance.
 const dir=z>roadLimits.near?1:z<roadLimits.far?-1:0;
 const d=dir>0?z-roadLimits.near:dir<0?roadLimits.far-z:0;
 const f=d/140;
 return {x:dir*(67*smooth(f)+9*Math.sin(Math.PI*f)**2),y:0.00083*d*d,dx:dir===0?0:(67*6*clamp(f,0,1)*(1-clamp(f,0,1))/140+9*Math.PI*Math.sin(2*Math.PI*f)/140)};
}
export function roadCorridor(x,z){
 if(z<roadLimits.min-12||z>roadLimits.max+12)return null;
 const p=routeCenter(z),distance=Math.abs(x-p.x)/Math.sqrt(1+p.dx*p.dx);
 return {distance,grade:p.y,halfWidth:roadLimits.width/2+1.2,margin:7};
}
export function extensionRows(end,direction,width=roadLimits.width){
 if(![-1,1].includes(direction))throw Error('Invalid road direction');
 const out=[];let distance=end+25,previous;
 for(let i=0;i<=140;i++){
  const z=end+direction*i,p=routeCenter(z);
  if(previous)distance+=direction*Math.hypot(p.x-previous.x,z-previous.z);
  previous={x:p.x,z};
  const scale=Math.hypot(1,p.dx),row=[];
  // Multiple cross sections keep the mesh close to the exact underlying grade.
  for(let col=0;col<=8;col++){const u=width*(col/8-.5);row.push({x:p.x+u/scale,z:z-u*p.dx/scale,along:distance,lateral:u});}
  out.push(row);
 }
 return out;
}
/** Exact piecewise-linear interpolation on the authored landscape grids, no
 * assumption that analytic noise matches the actual triangulated surface. */
export function terrainGridHeight(meshes,x,z){
 for(const mesh of meshes){
  const g=mesh.geometry,p=g.attributes.position,grid=mesh.userData.nexusGrid;
  if(!grid)continue;
  const n=grid.cols,m=grid.rows,first=p.getZ(0),last=p.getZ(n*(m-1));
  if(z>Math.max(first,last)+1e-5||z<Math.min(first,last)-1e-5)continue;
  const ascending=last>first;let low=0,high=m-1;
  while(high-low>1){const mid=(low+high)>>1;if((z>=p.getZ(mid*n))===ascending)low=mid;else high=mid;}
  const za=p.getZ(low*n),zb=p.getZ(high*n),t=clamp((z-za)/(zb-za),0,1);
  const xx=c=>(1-t)*p.getX(low*n+c)+t*p.getX(high*n+c);
  const increasing=xx(n-1)>xx(0);
  if(x>Math.max(xx(0),xx(n-1))+1e-5||x<Math.min(xx(0),xx(n-1))-1e-5)continue;
  let a=0,b=n-1;while(b-a>1){const mid=(a+b)>>1;if((x>=xx(mid))===increasing)a=mid;else b=mid;}
  const i=low*n+a,j=low*n+b,k=high*n+a,l=high*n+b;
  function bary(i,j,k){
   const ax=p.getX(i),az=p.getZ(i),bx=p.getX(j),bz=p.getZ(j),cx=p.getX(k),cz=p.getZ(k);
   const den=(bz-cz)*(ax-cx)+(cx-bx)*(az-cz);
   const u=((bz-cz)*(x-cx)+(cx-bx)*(z-cz))/den,v=((cz-az)*(x-cx)+(ax-cx)*(z-cz))/den,w=1-u-v;
   return Math.min(u,v,w)>=-1e-5?u*p.getY(i)+v*p.getY(j)+w*p.getY(k):null;
  }
  const y=bary(i,j,k)??bary(j,l,k);if(y!==null)return y;
 }
 throw Error('Continuation beyond rendered terrain '+x+','+z);
}
export function createRoadExtension(T,terrain,end,direction,material){
 const verts=[],coords=[],indices=[],rows=extensionRows(end,direction),n=rows[0].length;
 for(let i=0;i<rows.length;i++)for(let j=0;j<n;j++){
  const p=rows[i][j],y=i===0?.012:terrainGridHeight(terrain,p.x,p.z)+.045;
  verts.push(p.x,y,p.z);coords.push(p.lateral,p.along);
  if(i<rows.length-1&&j<n-1){const k=i*n+j;indices.push(...(direction<0?[k,k+1,k+n,k+1,k+n+1,k+n]:[k,k+n,k+1,k+1,k+n,k+n+1]));}
 }
 const geom=new T.BufferGeometry();geom.setAttribute('position',new T.Float32BufferAttribute(verts,3));geom.setAttribute('roadCoord',new T.Float32BufferAttribute(coords,2));geom.setIndex(indices);geom.computeVertexNormals();
 const mesh=new T.Mesh(geom,material);mesh.receiveShadow=true;return mesh;
}
