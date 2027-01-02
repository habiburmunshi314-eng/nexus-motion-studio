/** Original deterministic illustrative raindrop flight and impacts at 120Hz.
 * Gravity + relative air quadratic drag, world-space impact on exact flat
 * triangulated path/puddle polygons. No accumulated flood or CFD claims. */
export const DT=1/120;
export function rng(seed){let x=seed>>>0;return()=>{x=(Math.imul(x,1664525)+1013904223)>>>0;return x/4294967296;};}
export function inside(x,z,p){let c=false;for(let i=0,j=p.length-1;i<p.length;j=i++){const a=p[i],b=p[j];if((a[1]>z)!==(b[1]>z)&&x<(b[0]-a[0])*(z-a[1])/(b[1]-a[1])+a[0])c=!c;}return c;}
export function puddles(seed){const r=rng(seed^0x32a2cd),centers=[[-.8,3.6,.70,1.12],[.87,1.0,.58,1.3],[-.7,-1.7,.72,1.25],[.6,-4.8,.7,1.45],[-.7,-8.1,.6,1.4],[.5,-11.6,.66,1.4]];return centers.map(([x,z,rx,rz],id)=>{const phase=r()*6.28,points=Array.from({length:36},(_,i)=>{const a=i/36*Math.PI*2,k=1+.075*Math.sin(a*3+phase)+.045*Math.cos(a*5-phase);return[x+rx*k*Math.cos(a),z+rz*k*Math.sin(a)];});return{id,x,z,points};});}
export function makeSurface(pools){return(x,z)=>{const p=pools.find(p=>inside(x,z,p.points));return{height:.008,puddle:p?.id??null};};}
export function createRain(seed,surface,count=420){if(!Number.isInteger(seed)||seed<0||seed>0xffffffff)throw Error('Rain seed invalid');const r=rng(seed),drops=[],impacts=[];let tick=0,impactTotal=0,waterHits=0,dryHits=0,motion=0,maxSpeed=0,minGap=Infinity,maxContactError=0;
 function spawn(id,initial){const terminal=4.6+r()*2.1,x=-1.55+r()*3.1,z=-19+r()*26,y=initial?.10+r()*11:10.4+r()*1.4;return{id,x,y,z,vx:.15+r()*.22,vy:-terminal*(.75+.22*r()),vz:-.09+r()*.16,terminal,diameter:.0012+r()*.0012};}
 for(let i=0;i<count;i++)drops.push(spawn(i,true));
 function seek(n){if(!Number.isInteger(n)||n<tick||n>720)throw Error('Rain seeks must be monotonic within 6s');while(tick<n){const t=tick*DT;
 for(let i=0;i<drops.length;i++){const d=drops[i],ox=d.x,oy=d.y,oz=d.z,windx=.28+.12*Math.sin(t*.8+d.z*.13),windz=.04+.08*Math.cos(t*.95+d.x*.5),kx=9.81/(d.terminal*d.terminal),ux=d.vx-windx,uy=d.vy,uz=d.vz-windz,spd=Math.hypot(ux,uy,uz);
 d.vx-=kx*spd*ux*DT;d.vy+=(-9.81-kx*spd*uy)*DT;d.vz-=kx*spd*uz*DT;d.x+=d.vx*DT;d.y+=d.vy*DT;d.z+=d.vz*DT;const s=surface(d.x,d.z);
 maxSpeed=Math.max(maxSpeed,Math.hypot(d.vx,d.vy,d.vz));motion+=Math.hypot(d.x-ox,d.y-oy,d.z-oz);
 if(d.y<=s.height){let lo=0,hi=1;for(let j=0;j<18;j++){const m=(lo+hi)/2,x=ox+(d.x-ox)*m,z=oz+(d.z-oz)*m,y=oy+(d.y-oy)*m;if(y>surface(x,z).height)lo=m;else hi=m;}const u=hi,x=ox+(d.x-ox)*u,z=oz+(d.z-oz)*u,s=surface(x,z),time=t+u*DT,y=s.height,error=Math.abs(y-(oy+(d.y-oy)*u));if(error>1e-5)throw Error('Rain impact outside ground');maxContactError=Math.max(maxContactError,error);const e={id:impactTotal++,x,y,z,time,puddle:s.puddle,speed:Math.hypot(d.vx,d.vy,d.vz),phase:r()*6.28};impacts.push(e);if(e.puddle===null)dryHits++;else waterHits++;drops[i]=spawn(i,false);}
 else minGap=Math.min(minGap,d.y-s.height);if(!Number.isFinite(d.x+d.y+d.z)||Math.hypot(d.vx,d.vy,d.vz)>8)throw Error('Rain flight invalid');}
 tick++;while(impacts.length&&tick*DT-impacts[0].time>1.05)impacts.shift();}
 return{tick,time:tick*DT,drops,impacts,impactTotal,waterHits,dryHits,maxContactError,maxSpeed,motion,minGap:tick?minGap:Math.min(...drops.map(d=>d.y-surface(d.x,d.z).height))};}
 return{seek};}
