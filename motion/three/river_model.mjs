// Original bounded steady-discharge channel + small zero-cross-section-mean waves.
// Reduced-order natural illustration, not a flood or engineering CFD solver.
export const DT=1/120,Q=1.10,ZMIN=-100,ZMAX=74,NS=348,NU=48,DX=(ZMAX-ZMIN)/NS,GRAVITY=9.81;
export function rng(s){return()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;};}
const U=Array.from({length:NU+1},(_,i)=>-1+2*i/NU),trap=f=>U.reduce((a,u,i)=>a+f(u)*(i===0||i===NU?.5:1),0)*2/NU;
const profile=u=>Math.max(0,1-u*u)**.65,velocityProfile=u=>Math.max(0,1-u*u)**.18,I=trap(u=>profile(u)*velocityProfile(u)),f0=u=>(1-u*u)**2,A=trap(u=>f0(u)*u*u)/trap(f0);
export const FLUX_FACTOR=I;const B=trap(v=>f0(v)*Math.cos(v*3.7))/trap(f0);const g1=u=>f0(u)*(u*u-A),g2=u=>u*f0(u),g3=u=>f0(u)*(Math.cos(u*3.7)-B); // zero weighted cross section
export function makeRiver(seed){const phase=(seed%1024)/1024*Math.PI*2,rand=rng(seed^0x73b1);
 function center(z){return 2.15*Math.sin(z*.047+phase)+.65*Math.sin(z*.112+phase*.73);}
 function centerD(z){return 2.15*.047*Math.cos(z*.047+phase)+.65*.112*Math.cos(z*.112+phase*.73);}
 function width(z){return 2.15+.34*Math.sin(z*.061+phase*.7)+.18*Math.cos(z*.133-phase)+.046*Math.sin(z*1.68+phase)+.028*Math.cos(z*2.74-phase);}
 function widthD(z){return .34*.061*Math.cos(z*.061+phase*.7)-.18*.133*Math.sin(z*.133-phase)+.046*1.68*Math.cos(z*1.68+phase)-.028*2.74*Math.sin(z*2.74-phase);}
 function depth(z){return .56+.07*Math.cos(z*.074+phase)+.035*Math.sin(z*.151-phase);}
 function level(z){return -.004*z;}
 function wave(z,u,t){return .032*g1(u)*Math.sin(z*3.7-t*5.25+phase)+.016*g2(u)*Math.sin(z*7.9-t*9.3+phase*.6)+.011*g3(u)*Math.cos(z*12.3-t*13.8-phase);}
 function surface(z,u,t){return level(z)+wave(z,u,t);}
 function bed(z,u){return level(z)-depth(z)*profile(u);}
 function flow(z,u){const vz=Q/(width(z)*depth(z)*I)*velocityProfile(u),vx=(centerD(z)+widthD(z)*u)*vz;return{vx,vz,speed:Math.hypot(vx,vz),froude:vz/Math.sqrt(GRAVITY*depth(z)*profile(u))};}
 // Exact actual triangular strip interpolation, via barycentric coordinates in world x/z.
 function sample(x,z,t=0,isBed=false){const v=(z-ZMIN)/DX,j=Math.max(0,Math.min(NS-1,Math.floor(v))),a=Math.max(0,Math.min(1,v-j)),z0=ZMIN+j*DX,z1=z0+DX,c=(1-a)*center(z0)+a*center(z1),w=(1-a)*width(z0)+a*width(z1),u=(x-c)/w,i=Math.max(0,Math.min(NU-1,Math.floor((u+1)*NU/2))),u0=U[i],u1=U[i+1],x00=center(z0)+u0*width(z0),x01=center(z0)+u1*width(z0),x10=center(z1)+u0*width(z1),x11=center(z1)+u1*width(z1),f=isBed?(zz,uu)=>bed(zz,uu):(zz,uu)=>surface(zz,uu,t),D=(1-a)*x01+a*x10;
 if(x<=D){let b=(x-(1-a)*x00-a*x10)/(x01-x00);return(1-a-b)*f(z0,u0)+b*f(z0,u1)+a*f(z1,u0);}
 const b=(x-(1-a)*x01-a*x10)/(x11-x10);return(1-a)*f(z0,u1)+(a-b)*f(z1,u0)+b*f(z1,u1);}
 function bank(z,side,d){return level(z)+Math.min(2.3,d*.17)+.065*Math.sin(z*.52+d*2.2+phase)*Math.min(1,d)+.16*Math.sin(z*.18-d*.35+phase)*Math.min(1,d/2)+Math.max(0,d-9)*(.09+.025*Math.sin(z*.07+side))+Math.max(0,d-20)**1.12*(.026+.021*Math.sin(z*.06+side*2+phase));}
 function bankHeight(x,z){let u=(x-center(z))/width(z),side=u<0?-1:1,d=Math.max(0,Math.abs(x-center(z))-width(z));return bank(z,side,d);}
 const traces=Array.from({length:100},(_,i)=>{const z=i<12?-5.0+i*.58:-17+rand()*37,u=i<12?-.55+(i%5)*.23:(i<40?((i%2)?-1:1)*(.48+rand()*.35):(rand()-.5)*1.48),r=i<12?.040+rand()*.028:.018+rand()*.045;return {z,u,r,phase:rand()*6.283,x:center(z)+u*width(z)};});
 let tick=0,stats={distance:0,maxStep:0,minSpeed:Infinity,maxSpeed:0,minDepth:Infinity,maxFroude:0,maxFluxError:0,minBankGap:Infinity};function state(){return{tick,t:tick*DT,traces:traces.map(x=>({...x})),...stats};}
 function audit(t){for(let i=0;i<11;i++){const z=-18+i*3.5,flux=width(z)*depth(z)*trap(u=>profile(u)*flow(z,u).vz);stats.maxFluxError=Math.max(stats.maxFluxError,Math.abs(flux-Q));}}
 function step(){for(const p of traces){const prevX=p.x,prevZ=p.z,v=flow(p.z,p.u),mid=flow(p.z+v.vz*DT*.5,p.u);p.z+=mid.vz*DT;p.x=center(p.z)+p.u*width(p.z);const d=Math.hypot(p.x-prevX,p.z-prevZ),h=sample(p.x,p.z,(tick+1)*DT)-sample(p.x,p.z,0,true),bankGap=(1-Math.abs(p.u))*width(p.z)-p.r;stats.distance+=d;stats.maxStep=Math.max(stats.maxStep,d);stats.minSpeed=Math.min(stats.minSpeed,mid.speed);stats.maxSpeed=Math.max(stats.maxSpeed,mid.speed);stats.minDepth=Math.min(stats.minDepth,h);stats.maxFroude=Math.max(stats.maxFroude,mid.froude);stats.minBankGap=Math.min(stats.minBankGap,bankGap);if(!(p.z>prevZ&&h>.10&&bankGap>.15&&mid.froude<.85&&d<.02))throw Error('River current/support invariant '+JSON.stringify({p,h,bankGap,v:mid,d}));}tick++;audit(tick*DT);}
 // Initial source points must also have positive depth and finite evidence.
 for(const p of traces){const v=flow(p.z,p.u);stats.minSpeed=Math.min(stats.minSpeed,v.speed);stats.maxSpeed=Math.max(stats.maxSpeed,v.speed);stats.minDepth=Math.min(stats.minDepth,sample(p.x,p.z,0)-sample(p.x,p.z,0,true));stats.maxFroude=Math.max(stats.maxFroude,v.froude);stats.minBankGap=Math.min(stats.minBankGap,(1-Math.abs(p.u))*width(p.z)-p.r);}audit(0);
 return{seed,phase,center,width,depth,level,bed,surface,flow,sample,bank,bankHeight,seek(k){if(!Number.isInteger(k)||k<tick||k>720)throw Error('River simulation only forward fixed steps');while(tick<k)step();return state();},U};
}
