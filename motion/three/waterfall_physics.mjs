/** Gravity-parameterized water curtains and drops, adapted from MIT Water World
 * (Techartist 2026) src/life.js commit 4be5224ef6499d76f15793216e5f34e3921a02bd.
 * Original bounded cliff geometry and ballistic evaluator. No source audio/assets.
 * Analytic free-fall illustration, not a fluid or erosion simulation. */
export const G=9.81;
export function fallTime(height,vy=0){if(!(height>0&&height<=60&&vy>=0&&vy<6))throw Error('Invalid fall');return (Math.sqrt(vy*vy+2*G*height)-vy)/G;}
export function dropAt({lip,height,vy=0,vz=3.3,vx=0},t){const duration=fallTime(height,vy);if(!Number.isFinite(t)||t<0||t>duration+1e-7)throw Error('Drop out of range');return {x:lip[0]+vx*t,y:lip[1]-vy*t-.5*G*t*t,z:lip[2]+vz*t,vy:-vy-G*t,vz,vx,t,duration};}
export function curtainRows(height,lip,vy=0,vz=3.3,count=40){const duration=fallTime(height,vy);return Array.from({length:count+1},(_,i)=>dropAt({height,lip,vy,vz},duration*i/count));}
