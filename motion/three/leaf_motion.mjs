/** Bounded illustrative leaf fall. Original SI gravity/drag with seeded wind
 * and flutter-induced shape-dependent resistance; no fluid/CFD claim. */
export const dt=1/120;
export const outline=[[0,-.7],[-.16,-.35],[-.46,-.45],[-.4,-.18],[-.69,.07],[-.39,.15],[-.48,.48],[-.19,.35],[0,.8],[.19,.35],[.48,.48],[.39,.15],[.69,.07],[.4,-.18],[.46,-.45],[.16,-.35]];
// Exact vertical support of rendered cambered outline under Three XYZ Euler.
function support(l){const a=Math.cos(l.a),b=Math.sin(l.a),c=Math.cos(l.b),d=Math.sin(l.b),e=Math.cos(l.c),f=Math.sin(l.c);let lo=Infinity;
for(const [x,y] of outline){const z=.12*Math.abs(x);lo=Math.min(lo,l.s*((a*f+b*e*d)*x+(a*e-b*f*d)*y-b*c*z));}return .008-lo;}

export function rng(seed){let x=seed>>>0;return()=>{x=(Math.imul(x,1664525)+1013904223)>>>0;return x/4294967296;};}
export function sim(seed,sources,count=96,wood=null){const r=rng(seed),leaves=[];let tick=0,landed=0,moved=0,minClearance=Infinity,maxSpeed=0;
 for(let i=0;i<count;i++){const src=sources[i%sources.length];let added=false;for(let attempt=0;attempt<80&&!added;attempt++){const angle=r()*2*Math.PI,rad=(.35+.65*r())*src.r,scale=.075+.095*r();const l={id:i,x:src.x+Math.cos(angle)*rad,y:src.y*(.40+.54*r()),z:src.z+Math.sin(angle)*rad,vx:.2*r(),vy:-.05-.65*r(),vz:.2*r(),a:r()*6.28,b:r()*6.28,c:r()*6.28,phase:r()*6.28,s:scale,done:false,rest:0};if(!wood||wood.clearSpawn(l)){leaves.push(l);added=true;}}if(!added)throw Error('No source-tree clearance for initial leaf spawn');}
 function seek(n){if(!Number.isInteger(n)||n<tick||n>720)throw Error('Invalid monotonic leaf time');while(tick<n){const t=tick*dt;
 for(const l of leaves){if(l.done)continue;const wx=.74+.3*Math.sin(t*1.8+l.z*.4),wz=.25+.32*Math.cos(t*1.1+l.x*.3),relx=l.vx-wx,rely=l.vy,relz=l.vz-wz,speed=Math.hypot(relx,rely,relz),k=5.4+3.8*Math.abs(Math.sin(l.a)); // drag acceleration coefficient / m
 l.vx+=(-k*speed*relx+.65*Math.sin(l.b+l.phase))*dt;l.vy+=(-9.81-k*speed*rely)*dt;l.vz+=(-k*speed*relz+.38*Math.cos(l.a))*dt;
 const ox=l.x,oy=l.y,oz=l.z,oa=l.a,ob=l.b,oc=l.c;l.x+=l.vx*dt;l.y+=l.vy*dt;l.z+=l.vz*dt;l.a+=dt*(1.8+1.6*Math.sin(t*1.8+l.phase));l.b+=dt*(.8+.6*Math.cos(t+l.phase));l.c+=dt*(1.4+1.1*Math.cos(t*.7+l.phase));
 if(wood)wood.step(l,{x:ox,y:oy,z:oz});const floor=support(l); if(l.y<=floor){l.a=-Math.PI/2;l.b=0;l.c=0;l.y=support(l);if(wood&&!wood.canSettle(l,{x:ox,y:oy,z:oz})){l.x=ox;l.y=oy;l.z=oz;l.a=oa;l.b=ob;l.c=oc;l.vx*=.5;l.vz*=.5;l.vy=.18;}else{l.vx=l.vy=l.vz=0;l.done=true;if(wood)wood.actualClear(l);l.rest=t;landed++;}}const clearance=l.y-support(l);minClearance=Math.min(minClearance,clearance);maxSpeed=Math.max(maxSpeed,Math.hypot(l.vx,l.vy,l.vz));moved+=Math.hypot(l.x-ox,l.y-oy,l.z-oz);
 if(!Number.isFinite(l.x+l.y+l.z)||clearance< -1e-8||Math.hypot(l.vx,l.vy,l.vz)>4)throw Error('Leaf acceleration or contact invariant failed');}
 tick++;}return{tick,leaves,landed,moved,minClearance:tick?minClearance:Math.min(...leaves.map(l=>l.y-support(l))),maxSpeed};}
 return {seek};}
