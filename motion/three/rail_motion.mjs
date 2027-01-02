// Original bounded illustrative straight-track dynamics.
// Inspired by the MIT vibe-train-sim force/adhesion equation, deadronos 2026.
export const RAIL_TOP=.636;
export const railRadii={driver:.94,leading:.47,rear:.56,tender:.50};
export function railState(seed=0,frames=150){
 const mass=180000,driven=65000,g=9.81,dt=1/60,throttle=.60+(seed%7)*.01;
 let speed=4,distance=0;const rows=[];
 for(let tick=0;tick<=frames*2;tick++){
  const pull=Math.min(140000,1200000/Math.max(speed,.5),driven*g*.3)*throttle;
  const resistance=.003*mass*g+20*speed*speed;
  if(tick){speed+=dt*(pull-resistance)/mass;distance+=dt*speed;}
  rows.push({tick,time:tick*dt,speed,distance,pull,resistance,theta:distance/railRadii.driver});
 }
 return rows;
}
export function crank(theta,side){
 const dy=-.233345,dz=side==='L'?.233345:-.233345;
 const baseZ=side==='L'?3.1259799:2.65928936,baseY=1.576;
 const y=dy*Math.cos(theta)-dz*Math.sin(theta),z=dy*Math.sin(theta)+dz*Math.cos(theta);
 const pinY=baseY+y,pinZ=-.8+z;
 const L=Math.hypot(baseZ-(-.8+dz),dy);
 const crossZ=pinZ+Math.sqrt(L*L-y*y);
 return {y,z,dy:y-dy,dz:z-dz,crossZ,angle:Math.atan2(y,crossZ-pinZ)-Math.atan2(dy,baseZ-(-.8+dz)),length:L,actual:Math.hypot(crossZ-pinZ,baseY-pinY)};
}
