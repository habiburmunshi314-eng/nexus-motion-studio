/** Original planar articulated transport kinematics. No force/load/tipping claim. */
export const DT=1/60,SPEED=2.8,MAX_GAMMA=.19,A=1.75,B=3.45,TRACK=1.08,RADIUS=.83;
const smooth=u=>u*u*(3-2*u),ds=u=>6*u*(1-u);
export function articulation(t){
 if(t<1.65){const u=Math.max(0,t)/1.65;return [MAX_GAMMA*smooth(u),MAX_GAMMA*ds(u)/1.65];}
 if(t<=3.35)return [MAX_GAMMA,0];
 if(t<5){const u=(t-3.35)/1.65;return [MAX_GAMMA*(1-smooth(u)),-MAX_GAMMA*ds(u)/1.65];}
 return [0,0];
}
export function velocity(t){
 const [gamma,gammaDot]=articulation(t),yawRate=(SPEED*Math.sin(gamma)-A*gammaDot)/(B*Math.cos(gamma)+A),frontYawRate=yawRate+gammaDot,frontSpeed=SPEED*Math.cos(gamma)+B*yawRate*Math.sin(gamma);
 const wheelSpeeds={};for(const [k,x]of [['L',TRACK],['R',-TRACK]]){wheelSpeeds['F'+k]=frontSpeed-frontYawRate*x;wheelSpeeds['M'+k]=SPEED-yawRate*x;wheelSpeeds['R'+k]=SPEED-yawRate*x;}
 return {gamma,gammaDot,yawRate,frontYawRate,frontSpeed,wheelSpeeds,frontLateral:-SPEED*Math.sin(gamma)+B*yawRate*Math.cos(gamma)+A*frontYawRate,rearScrub:.85*yawRate};
}
export function states(ticks=300){
 let theta=0,x=-.9,z=-14,wheelDist={FL:0,FR:0,ML:0,MR:0,RL:0,RR:0};const out=[];
 for(let n=0;n<=ticks;n++){
  const t=n*DT;if(n){const mid=velocity(t-DT/2),half=theta+mid.yawRate*DT/2;x+=SPEED*Math.sin(half)*DT;z+=SPEED*Math.cos(half)*DT;theta+=mid.yawRate*DT;for(const k in wheelDist)wheelDist[k]+=mid.wheelSpeeds[k]*DT;}
  const v=velocity(t);out.push({tick:n,t,center:[x,z],theta,...v,wheelDist:{...wheelDist},root:[x+1.9*Math.sin(theta),.03,z+1.9*Math.cos(theta)]});
 }
 return out;
}
