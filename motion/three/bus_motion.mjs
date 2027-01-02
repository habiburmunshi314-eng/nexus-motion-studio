// Original bounded cinematic low-speed civilian city bus kinematics.
// Per-wheel circular path lengths, authored wheel/steering pivots, and
// spring-damped body heave/pitch with visual tread contact correction.
// Not a real-world vehicle dynamics or safety certification.
export const BUS_RADIUS=.42,BUS_WHEELBASE=5.5,BUS_FRONT_TRACK=1.03,BUS_REAR_TRACK=.905,BUS_REAR_SOURCE_Z=-2.305;
export const BUS_RIGHT=['FR','RR'];
const DT=1/60,TAU=Math.PI*2;
export function roadConfig(seed){
 if(!Number.isInteger(seed)||seed<0||seed>0xffffffff)throw Error('Invalid bus world seed');
 return {seed,turnR:48+seed%9,speed:6.4+(seed%5)*.14,phase:(seed%360)*Math.PI/180,width:8.8,laneOffset:2.0};
}
export function profileHeight(theta,c){const s=theta*c.turnR,p=c.phase;return .08+.017*Math.sin(s*.21+p)+.011*Math.sin(s*.84+p*.71)+.005*Math.sin(s*1.42+p*1.2);}
export function angleAt(x,z,c){return Math.atan2(z,c.turnR-x);}
export function roadHeight(x,z,c){return profileHeight(angleAt(x,z,c),c);}
export function roadLateral(x,z,c){return c.turnR+c.laneOffset-Math.hypot(x-c.turnR,z);}
export function atAngle(theta,lateral,c){const R=c.turnR+c.laneOffset-lateral;return {x:c.turnR-R*Math.cos(theta),z:R*Math.sin(theta),theta};}
export function wheelDefinitions(c){return [
 {id:'FL',side:1,front:true,lateral:BUS_FRONT_TRACK,longitudinal:BUS_WHEELBASE,radius:Math.hypot(c.turnR-BUS_FRONT_TRACK,BUS_WHEELBASE),steer:Math.atan(BUS_WHEELBASE/(c.turnR-BUS_FRONT_TRACK))},
 {id:'FR',side:-1,front:true,lateral:-BUS_FRONT_TRACK,longitudinal:BUS_WHEELBASE,radius:Math.hypot(c.turnR+BUS_FRONT_TRACK,BUS_WHEELBASE),steer:Math.atan(BUS_WHEELBASE/(c.turnR+BUS_FRONT_TRACK))},
 {id:'RL',side:1,front:false,lateral:BUS_REAR_TRACK,longitudinal:0,radius:c.turnR-BUS_REAR_TRACK,steer:0},
 {id:'RR',side:-1,front:false,lateral:-BUS_REAR_TRACK,longitudinal:0,radius:c.turnR+BUS_REAR_TRACK,steer:0}
 ];}
export function busSamples(seed,frames=151){
 const cfg=roadConfig(seed);if(!Number.isInteger(frames)||frames<1||frames>151)throw Error('Invalid bus shot bound');
 const defs=wheelDefinitions(cfg),rows=[];let heave=0,pitch=0,vy=0,omega=0;
 for(let tick=0;tick<=2*(frames-1);tick++){
  const t=tick*DT,s=cfg.speed*t,theta=s/cfg.turnR,rear=atAngle(theta,cfg.laneOffset,cfg);
  const targets=defs.map(w=>{const x=rear.x+w.lateral*Math.cos(theta)+w.longitudinal*Math.sin(theta),z=rear.z-w.lateral*Math.sin(theta)+w.longitudinal*Math.cos(theta);return {...w,x,z,ground:roadHeight(x,z,cfg),travel:w.radius*theta,spin:w.side*w.radius*theta/BUS_RADIUS};});
  const f=(targets[0].ground+targets[1].ground)/2,r=(targets[2].ground+targets[3].ground)/2,h=r,targetPitch=Math.atan2(r-f,BUS_WHEELBASE);
  if(!tick){heave=h;pitch=targetPitch;}
  else{const ay=66*(h-heave)-11*vy,aa=54*(targetPitch-pitch)-9*omega;vy+=ay*DT;heave+=vy*DT;omega+=aa*DT;pitch+=omega*DT;}
  // Roll is a restrained cinematic body lean, not a measured vehicle handling simulation.
  const roll=-.0056*(1-Math.exp(-t*3));
  rows.push({tick,t,s,theta,seed,turnR:cfg.turnR,speed:cfg.speed,position:[rear.x,heave,rear.z],heave,vy,pitch,omega,roll,targetHeave:h,targetPitch,steeringWheel:(targets[0].steer+targets[1].steer)*2,targets});
 }
 return rows;
}
