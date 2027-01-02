// NEXUS research candidate only: original deterministic 3D position-based cloth.
// Technique researched in cybertiwari/Cloth-Simulation (MIT), subprotocol/verlet-js (MIT).
// No source textures or copyrighted media. SI meter/second units; artistic, not engineering-grade.
export function createHangingCloth({nx=20,ny=16,width=2.4,height=1.65,top=2.7,seed=1,wind=7,ground=0,sphere=null}={}){
 const N=(nx+1)*(ny+1),p=new Float64Array(3*N),prev=new Float64Array(3*N),rest=new Float64Array(3*N),acc=new Float64Array(3*N),w=new Uint8Array(N),edges=[],tris=[];
 const dx=width/nx,dy=height/ny,dt=1/120;let tick=0;
 const index=(x,y)=>y*(nx+1)+x;
 const edge=(a,b,stiffness)=>{const A=3*a,B=3*b;edges.push([a,b,Math.hypot(p[A]-p[B],p[A+1]-p[B+1],p[A+2]-p[B+2]),stiffness]);};
 for(let y=0;y<=ny;y++)for(let x=0;x<=nx;x++){const i=index(x,y),a=3*i;p[a]=x*dx-width/2;p[a+1]=top-y*dy;p[a+2]=0;w[i]=y===0?0:1;}
 rest.set(p);prev.set(p);
 for(let y=0;y<=ny;y++)for(let x=0;x<=nx;x++){
  const i=index(x,y);
  if(x<nx)edge(i,index(x+1,y),1);
  if(y<ny)edge(i,index(x,y+1),1);
  if(x<nx&&y<ny){edge(i,index(x+1,y+1),.82);edge(index(x+1,y),index(x,y+1),.82);tris.push(i,index(x,y+1),index(x+1,y),index(x+1,y),index(x,y+1),index(x+1,y+1));}
  if(x+2<=nx)edge(i,index(x+2,y),.12);
  if(y+2<=ny)edge(i,index(x,y+2),.12);
 }
 const structural=edges.filter(e=>e[3]===1);
 function constrain(){
  for(const [i,j,restLen,stiffness] of edges){
   const a=3*i,b=3*j,rx=p[b]-p[a],ry=p[b+1]-p[a+1],rz=p[b+2]-p[a+2],d=Math.hypot(rx,ry,rz),sum=w[i]+w[j];
   if(d<1e-10||!sum)continue;
   const f=stiffness*(d-restLen)/(d*sum);
   p[a]+=w[i]*f*rx;p[a+1]+=w[i]*f*ry;p[a+2]+=w[i]*f*rz;
   p[b]-=w[j]*f*rx;p[b+1]-=w[j]*f*ry;p[b+2]-=w[j]*f*rz;
  }
  for(let i=0;i<N;i++){
   const a=3*i;
   if(!w[i]){for(let j=0;j<3;j++)p[a+j]=rest[a+j];continue;}
   if(p[a+1]<ground+.006){p[a+1]=ground+.006;prev[a+1]=p[a+1];}
   if(sphere){
    let sx=p[a]-sphere.x,sy=p[a+1]-sphere.y,sz=p[a+2]-sphere.z,r=Math.hypot(sx,sy,sz),radius=sphere.radius+.008;
    if(r<radius){if(r<1e-10){sx=0;sy=1;sz=0;r=1;}const k=radius/r;p[a]=sphere.x+sx*k;p[a+1]=sphere.y+sy*k;p[a+2]=sphere.z+sz*k;}
   }
  }
 }
 function update(){
  const t=tick*dt,phase=seed*.618;acc.fill(0);
  for(let i=0;i<N;i++)acc[3*i+1]=-9.81;
  // Triangle-normal aerodynamic pressure. Gust phase is spatially and temporally deterministic.
  for(let j=0;j<tris.length;j+=3){
   const a=3*tris[j],b=3*tris[j+1],c=3*tris[j+2];
   const ux=p[b]-p[a],uy=p[b+1]-p[a+1],uz=p[b+2]-p[a+2],vx=p[c]-p[a],vy=p[c+1]-p[a+1],vz=p[c+2]-p[a+2];
   const ax=uy*vz-uz*vy,ay=uz*vx-ux*vz,az=ux*vy-uy*vx,area=Math.hypot(ax,ay,az);
   if(area<1e-12)continue;
   const gx=ax/area,gy=ay/area,gz=az/area,xc=(p[a]+p[b]+p[c])/3,yc=(p[a+1]+p[b+1]+p[c+1])/3;
   const flowZ=wind*(.75+.28*Math.sin(2.3*t-2.7*xc+1.3*yc+phase)+.22*Math.sin(5.5*t-3.6*xc+phase));
   const flowX=wind*.17*Math.sin(1.9*t+phase),flowY=wind*.1*Math.cos(3.1*t+phase);
   const q=(gx*flowX+gy*flowY+gz*flowZ)*.24*area/(dx*dy);
   for(const k of [a,b,c]){acc[k]+=gx*q;acc[k+1]+=gy*q;acc[k+2]+=gz*q;}
  }
  for(let i=0;i<N;i++)if(w[i]){
   const a=3*i;
   for(let k=0;k<3;k++){const j=a+k,v=p[j],delta=(p[j]-prev[j])*.989;p[j]+=delta+dt*dt*acc[j];prev[j]=v;}
  }
  for(let i=0;i<14;i++)constrain();
  tick++;
 }
 function seek(target){if(!Number.isInteger(target)||target<tick)throw Error('Cloth seek requires monotonically increasing integral physics tick');while(tick<target)update();return p;}
 function metric(){
  let maxPin=0,maxStretch=0,minGround=Infinity,minSphere=Infinity,maxZ=0,minZ=Infinity,angleArea=0;
  for(let i=0;i<N;i++){const a=i*3;if(!w[i])maxPin=Math.max(maxPin,Math.hypot(p[a]-rest[a],p[a+1]-rest[a+1],p[a+2]-rest[a+2]));minGround=Math.min(minGround,p[a+1]-ground);if(sphere)minSphere=Math.min(minSphere,Math.hypot(p[a]-sphere.x,p[a+1]-sphere.y,p[a+2]-sphere.z)-sphere.radius);maxZ=Math.max(maxZ,p[a+2]);minZ=Math.min(minZ,p[a+2]);}
  for(const [i,j,l] of structural){const a=i*3,b=j*3;maxStretch=Math.max(maxStretch,Math.abs(Math.hypot(p[a]-p[b],p[a+1]-p[b+1],p[a+2]-p[b+2])/l-1));}
  return {tick,maxPin,maxStretch,minGround,minSphere:sphere?minSphere:null,zRange:maxZ-minZ,finite:p.every(Number.isFinite)};
 }
 return {positions:p,triangles:Uint32Array.from(tris),nx,ny,seek,metric,step:update};
}
