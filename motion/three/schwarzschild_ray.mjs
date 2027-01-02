// Original independent normalized Schwarzschild orbit integrator for validation.
// Reference equation d²u/dφ² + u = 1.5u² (u = rs/r).
export const dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0);
export const length=a=>Math.hypot(...a);
export const scale=(a,k)=>a.map(x=>x*k);
export const add=(a,b)=>a.map((x,i)=>x+b[i]);
export const normalize=a=>scale(a,1/length(a));
export const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
export const stepRK=(u,w,dt)=>{
 const f=x=>-x+1.5*x*x;
 const k1u=w,k1w=f(u),k2u=w+dt/2*k1w,k2w=f(u+dt/2*k1u),k3u=w+dt/2*k2w,k3w=f(u+dt/2*k2u),k4u=w+dt*k3w,k4w=f(u+dt*k3u);
 return [u+dt*(k1u+2*k2u+2*k3u+k4u)/6,w+dt*(k1w+2*k2w+2*k3w+k4w)/6];
};
export function cameraPose(seed,n,style='push'){
 if(!Number.isInteger(seed)||seed<0||seed>0xffffffff||!Number.isInteger(n)||n<0||n>179||!['push','arc','pull'].includes(style))throw Error('Invalid Schwarzschild shot');
 const f=n/179, ease=f*f*(3-2*f), yaw=((seed%129)-64)*.006+(style==='arc'?ease*.45:ease*.1);
 const r=28+(style==='push'?-2.2*ease:style==='pull'?2.0*ease:0);
 const elev=.16+((seed%11)-5)*.004+ease*.095;
 const pos=[r*Math.cos(elev)*Math.sin(yaw),r*Math.sin(elev),r*Math.cos(elev)*Math.cos(yaw)];
 const fwd=normalize(scale(pos,-1)),baseRight=normalize(cross(fwd,[0,1,0])),baseUp=normalize(cross(baseRight,fwd)),roll=.62+(style==='arc'?.12*ease:-.08*ease),right=add(scale(baseRight,Math.cos(roll)),scale(baseUp,Math.sin(roll))),up=add(scale(baseUp,Math.cos(roll)),scale(baseRight,-Math.sin(roll)));
 return {frame:n,time:n/30,r,yaw,elev,pos,fwd,right,up,focal:1.48,roll,seed,style};
}
export function rayFor(cam,uv){
 return normalize(add(cam.fwd,scale(add(scale(cam.right,uv[0]),scale(cam.up,uv[1])),cam.focal)));
}
export function trace(cam,uv,dt=.025,loops=3){
 const vel=rayFor(cam,uv),r0=length(cam.pos),e1=normalize(cam.pos);
 const radial=dot(vel,e1),tangent=add(vel,scale(e1,-radial)),h=length(cross(cam.pos,vel));
 if(h<1e-10)return {status:radial>0?'escape':'capture',hits:[],invariantError:0,minR:radial>0?r0:1,phi:0};
 const e2=normalize(tangent);
 let u=1/r0,w=-radial*Math.sqrt(1-u)/h,phi=0,prevY=cam.pos[1],minR=r0,maxError=0;
 const invariant=(u,w)=>w*w+u*u-u*u*u;
 const inv=invariant(u,w),hits=[];
 let status='limit';
 for(let i=0;i<2000&&phi<(loops+1)*Math.PI;i++){
  const [un,wn]=stepRK(u,w,dt),p2=phi+dt;
  maxError=Math.max(maxError,Math.abs(invariant(un,wn)-inv));
  if(!Number.isFinite(un)||un>=1){status='capture';minR=1;break;}
  if(un<=0||un<1/90&&wn<0){status='escape';break;}
  minR=Math.min(minR,1/un);
  const y=(Math.cos(p2)*e1[1]+Math.sin(p2)*e2[1])/un;
  if(prevY*y<0){
   const frac=prevY/(prevY-y),uc=u+(un-u)*frac,r=1/uc;
   if(r>=3&&r<=14)hits.push(r);
  }
  u=un;w=wn;phi=p2;prevY=y;
 }
 return {status,hits,invariantError:maxError,minR,phi};
}
