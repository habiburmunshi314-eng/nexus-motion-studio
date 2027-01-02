/** Deterministic historical windmill illustrative rotor dynamics.
 * Original reduced-order physics. SI units, fixed 120 Hz, wind-power/TSR
 * definitions from U.S. DOE Wind Energy guidance. No certified mill model.
 */
export const WINDMILL_DT=1/120;
export const WINDMILL_R=12.134342921521085;
const RHO=1.225,R=WINDMILL_R,AREA=Math.PI*R*R,INERTIA=88000;
export function windAt(seed,t){
 const phase=(seed>>>0)%997/997*Math.PI*2;
 return 7.1+.80*Math.sin(.78*t+phase)+.37*Math.sin(2.45*t-.61*phase)+.20*Math.cos(4.1*t+phase*.7);
}
export function createWindmillMotion(seed){
 if(!Number.isInteger(seed)||seed<0||seed>0xffffffff)throw Error('Invalid windmill seed');
 let tick=0,theta=(seed%29)*.045,omega=1.02*windAt(seed,0)/R,last=null,maxEnergyError=0,workWind=0,workLoad=0;
 // Small historical sail torque coefficient, declining to zero at no-load
 // TSR 3.2. These are explicitly illustrative parameters, not measured
 // coefficients of the Tevy artwork or a real historical windmill.
 function force(t,w){
  const speed=windAt(seed,t),lambda=w*R/speed,cq=.083*Math.max(0,1-lambda/3.2);
  const avail=.5*RHO*AREA*speed**3,torque=.5*RHO*AREA*R*speed**2*cq,load=480+8800*w+500*w*w;
  return {wind:speed,lambda,cq,cp:torque*w/avail,powerWind:avail,powerRotor:torque*w,torqueWind:torque,torqueLoad:load,omega:w};
 }
 function update(){
  const prevTheta=theta,prevOmega=omega,mid=(tick+.5)*WINDMILL_DT,f=force(mid,prevOmega);
  const newOmega=prevOmega+(f.torqueWind-f.torqueLoad)/INERTIA*WINDMILL_DT;
  const average=.5*(newOmega+prevOmega),delta=average*WINDMILL_DT;
  if(!Number.isFinite(newOmega)||newOmega<.20||newOmega>1.35)throw Error('Rotor exceeds bounded illustrated operation');
  theta=prevTheta+delta;omega=newOmega;tick++;
  const workIn=f.torqueWind*delta,workOut=f.torqueLoad*delta,energyChange=.5*INERTIA*(omega**2-prevOmega**2),energyError=Math.abs(energyChange-(workIn-workOut));
  workWind+=workIn;workLoad+=workOut;maxEnergyError=Math.max(maxEnergyError,energyError);
  const torque=force(tick*WINDMILL_DT,omega);
  last={tick,time:tick*WINDMILL_DT,theta,omega,rpm:omega*60/(2*Math.PI),wind:torque.wind,lambda:torque.lambda,cp:torque.cp,powerWind:torque.powerWind,powerRotor:torque.powerRotor,torqueWind:torque.torqueWind,torqueLoad:torque.torqueLoad,kinetic:.5*INERTIA*omega**2,energyError,maxEnergyError,workWind,workLoad,angularStep:delta,omegaStep:omega-prevOmega};
 }
 function state(){
  if(last)return {...last};const f=force(0,omega);
  return {tick:0,time:0,theta,omega,rpm:omega*60/(2*Math.PI),wind:f.wind,lambda:f.lambda,cp:f.cp,powerWind:f.powerWind,powerRotor:f.powerRotor,torqueWind:f.torqueWind,torqueLoad:f.torqueLoad,kinetic:.5*INERTIA*omega**2,energyError:0,maxEnergyError:0,workWind:0,workLoad:0,angularStep:0,omegaStep:0};
 }
 function seek(target){if(!Number.isInteger(target)||target<tick)throw Error('Windmill seek requires monotonically increasing integral physics tick');while(tick<target)update();return state();}
 return {seek,state,step:update,radius:R,inertia:INERTIA};
}
