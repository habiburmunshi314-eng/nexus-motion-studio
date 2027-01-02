/** Exact indexed height mesh sampler for a civilian vehicle. Heights are
 * Float32, precisely the stored mesh vertices; sample solves the same two
 * triangles, rather than a different invisible collision surface.
 */
export function createTriangleGrid(T,heightAt,axis){
 const n=axis.length,xy=Float32Array.from(axis);
 if(n<3||xy.some((x,i)=>i>0&&x<=xy[i-1]))throw Error('Invalid grid axis');
 const verts=new Float32Array(n*n*3),uv=new Float32Array(n*n*2),hs=new Float32Array(n*n),idx=[];
 for(let j=0;j<n;j++)for(let i=0;i<n;i++){
  const k=j*n+i,x=xy[i],z=xy[j],h=heightAt(x,z);hs[k]=h;verts.set([x,hs[k],z],k*3);uv.set([x/30,z/30],k*2);
  if(i<n-1&&j<n-1)idx.push(k,k+n,k+1,k+1,k+n,k+n+1);
 }
 const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(verts,3));g.setAttribute('uv',new T.BufferAttribute(uv,2));g.setIndex(idx);g.computeVertexNormals();
 function index(x){if(x<xy[0]||x>xy[n-1])throw Error('Vehicle left terrain bounds');let lo=0,hi=n-1;while(hi-lo>1){const m=(lo+hi)>>1;if(x<xy[m])hi=m;else lo=m;}return lo;}
 function sample(x,z){
  const i=index(x),j=index(z),k=j*n+i,dx=xy[i+1]-xy[i],dz=xy[j+1]-xy[j],u=(x-xy[i])/dx,v=(z-xy[j])/dz;
  const a=hs[k],b=hs[k+1],c=hs[k+n],d=hs[k+n+1];
  return u+v<=1?{h:a+(b-a)*u+(c-a)*v,dx:(b-a)/dx,dz:(c-a)/dz}:{h:d+(c-d)*(1-u)+(b-d)*(1-v),dx:(d-c)/dx,dz:(d-b)/dz};
 }
 return {geometry:g,sample,height(x,z){return sample(x,z).h},normal(x,z,target){const q=sample(x,z);return target.set(-q.dx,1,-q.dz).normalize();}};
}
