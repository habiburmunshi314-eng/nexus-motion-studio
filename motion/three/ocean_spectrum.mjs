/** Original CPU ocean component, adapted from MIT skywalkerqqq/water-three-js
 * Ocean.js JONSWAP harmonic table + Gerstner surface inversion. No source
 * media or audio. Analytic surface and rendered grid share exact parameters. */
export function spectrum(seed,{count=12,wind=8,significantHeight=1.3,direction=.72}={}){
 if(!Number.isInteger(seed)||count<4||count>20||!Number.isFinite(wind)||wind<2||wind>20||significantHeight<=0||significantHeight>3)throw TypeError('Invalid ocean spectrum configuration');
 let state=seed>>>0;const rand=()=>{state=(state+0x6d2b79f5)>>>0;let t=state;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return ((t^(t>>>14))>>>0)/4294967296};
 const G=9.81,wp=.877*G/wind,wMin=Math.sqrt(G*2*Math.PI/70),wMax=Math.sqrt(G*2*Math.PI/4),waves=[];
 const frequencies=Array.from({length:count},(_,i)=>wMin*Math.pow(wMax/wMin,i/(count-1)));
 for(let i=0;i<count;i++){
  const w=frequencies[i],sigma=w<=wp?.07:.09,r=Math.exp(-((w-wp)**2)/(2*sigma*sigma*wp*wp));
  const S=.0081*G*G/w**5*(Math.exp(-1.25*(wp/w)**4)*3.3**r+.8*Math.exp(-1.25*(wMin/w)**4));
  const lo=i?(.5*(w+frequencies[i-1])):wMin,hi=i<count-1?.5*(w+frequencies[i+1]):wMax;
  const a=Math.sqrt(2*S*(hi-lo)),angle=direction+(rand()*2-1)*(.2+.45*Math.min(1.2,w/wp));
  waves.push({k:w*w/G,w,a,dx:Math.cos(angle),dz:Math.sin(angle),phase:rand()*Math.PI*2});
 }
 const variance=waves.reduce((s,w)=>s+.5*w.a*w.a,0),scale=(significantHeight/4)/Math.sqrt(variance);
 for(const w of waves)w.a*=scale;
 // Bound total horizontal steepness for an invertible, nonfolding field.
 const steepness=waves.reduce((s,w)=>s+w.k*w.a,0),q=Math.min(.72,.30/steepness);
 return {waves,q,significantHeight,variance:waves.reduce((s,w)=>s+.5*w.a*w.a,0)};
}
export function restSample(spec,x,z,t,out={}){
 let dx=0,dz=0,h=0,xx=1,xz=0,zx=0,zz=1,yx=0,yz=0;
 for(const w of spec.waves){const arg=w.k*(w.dx*x+w.dz*z)-w.w*t+w.phase,s=Math.sin(arg),c=Math.cos(arg),qak=spec.q*w.a*w.k;
  dx+=spec.q*w.a*w.dx*c;dz+=spec.q*w.a*w.dz*c;h+=w.a*s;
  xx-=qak*w.dx*w.dx*s;xz-=qak*w.dx*w.dz*s;zx-=qak*w.dx*w.dz*s;zz-=qak*w.dz*w.dz*s;yx+=w.a*w.k*w.dx*c;yz+=w.a*w.k*w.dz*c;
 }
 const nx=yz*zx-zz*yx,ny=zz*xx-xz*zx,nz=xz*yx-yz*xx,inv=1/Math.hypot(nx,ny,nz);
 Object.assign(out,{x:x+dx,z:z+dz,dx,dz,h,nx:nx*inv,ny:ny*inv,nz:nz*inv,jacobian:xx*zz-xz*zx});return out;
}
export function surfaceSample(spec,x,z,t,out={}){
 let rx=x,rz=z;
 for(let i=0;i<10;i++){restSample(spec,rx,rz,t,out);rx=x-out.dx;rz=z-out.dz;}
 restSample(spec,rx,rz,t,out);out.residual=Math.hypot(out.x-x,out.z-z);return out;
}
export function makeWaveMesh(T,spec,material){
 const positions=[0,0,0],indices=[],normals=[0,1,0],segments=128;let r=.5;
 for(let ring=0;r<=1800;ring++){
  for(let i=0;i<segments;i++){const theta=i*2*Math.PI/segments;positions.push(Math.cos(theta)*r,0,Math.sin(theta)*r);normals.push(0,1,0);}
  const offset=1+ring*segments;
  for(let i=0;i<segments;i++){const j=(i+1)%segments;if(ring===0)indices.push(0,offset+j,offset+i);else{const past=offset-segments;indices.push(past+i,offset+j,offset+i,past+i,past+j,offset+j);}}
  if(r===1800)break;r=Math.min(1800,r<42?r+.5:r*1.12);
 }
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(positions,3));g.setAttribute('normal',new T.Float32BufferAttribute(normals,3));g.setIndex(indices);
 const mesh=new T.Mesh(g,material);mesh.frustumCulled=false;const p=g.attributes.position,n=g.attributes.normal,s={};
 return {mesh,update(t){for(let i=0;i<p.count;i++){restSample(spec,positions[i*3],positions[i*3+2],t,s);
   p.setXYZ(i,s.x,s.h,s.z);n.setXYZ(i,s.nx,s.ny,s.nz);}p.needsUpdate=n.needsUpdate=true;},vertices:p.count,triangles:indices.length/3};
}
