import assert from 'node:assert/strict';
import {createWindmillMotion,WINDMILL_DT} from './windmill_motion.mjs';
const proof=[];
for(const seed of [3,8,2149748992,4294967295]){
 const m=createWindmillMotion(seed),initial=m.state();let minRPM=Infinity,maxRPM=0,maxCp=0,maxE=0,maxStep=0,last;
 for(let i=0;i<=600;i++){
  const s=m.seek(i);assert.equal(s.tick,i);assert.ok(s.wind>5&&s.wind<9);
  assert.ok(s.rpm>2&&s.rpm<13);assert.ok(s.powerRotor>=0&&s.powerRotor<=.593*s.powerWind);assert.ok(s.cp>=0&&s.cp<.15);
  assert.ok(s.energyError<1e-8);
  if(last){assert.ok(s.theta>last.theta);assert.ok(Math.abs(s.theta-last.theta-.5*(s.omega+last.omega)*WINDMILL_DT)<1e-12);maxStep=Math.max(maxStep,Math.abs(s.omegaStep));}
  minRPM=Math.min(minRPM,s.rpm);maxRPM=Math.max(maxRPM,s.rpm);maxCp=Math.max(maxCp,s.cp);maxE=Math.max(maxE,s.energyError);last=s;
 }
 assert.ok(maxRPM-minRPM>.05);assert.ok(last.theta-initial.theta>2);
 assert.ok(Math.abs(last.kinetic-initial.kinetic-(last.workWind-last.workLoad))<1e-7);
 const replay=createWindmillMotion(seed);replay.seek(121);replay.seek(347);assert.deepEqual(replay.seek(600),last);
 proof.push({seed,ticks:601,minRPM,maxRPM,maxCp,maxEnergyError:maxE,maxOmegaStep:maxStep,rotationRadians:last.theta-initial.theta,netEnergyError:Math.abs(last.kinetic-initial.kinetic-(last.workWind-last.workLoad)),exactReplay:true});
}
console.log(JSON.stringify(proof,null,2));
