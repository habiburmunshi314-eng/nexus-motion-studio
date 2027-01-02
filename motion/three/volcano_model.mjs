/** Original reduced-order illustrative volcano terrain, downhill molten channel
 * and buoyantly advected ash puffs. SI metres and seconds, 6× accelerated time.
 * Not an actual volcano, hazard forecast, CFD, volcanic explosivity or magma
 * temperature assessment. No real place or casualty information.
 */
export const DT=1/120,TIME_SCALE=6,PHYS_DT=DT*TIME_SCALE,GRID_STEP=10,GRID_MIN=-1500,GRID_N=301;
export function rng(seed){let x=seed>>>0;return()=>{x=(Math.imul(x,1664525)+1013904223)>>>0;return x/4294967296;};}
function mix(a,b,t){return a+(b-a)*t;}function sat(x){return Math.max(0,Math.min(1,x));}function smooth(x){x=sat(x);return x*x*(3-2*x);}
function hsh(x,z,seed){let t=Math.imul(x,374761393)^Math.imul(z,668265263)^seed;t=Math.imul(t^(t>>>13),1274126177);return ((t^(t>>>16))>>>0)/4294967295*2-1;}
function noise(x,z,s){const i=Math.floor(x),j=Math.floor(z),a=smooth(x-i),b=smooth(z-j);return mix(mix(hsh(i,j,s),hsh(i+1,j,s),a),mix(hsh(i,j+1,s),hsh(i+1,j+1,s),a),b);}
function fbm(x,z,s,oct=5){let v=0,w=.5,f=1;for(let i=0;i<oct;i++){v+=noise(x*f,z*f,s+i*917)*w;w*=.52;f*=2.03;}return v;}
export function channelX(s,seed){const p=(seed%400)/400*2*Math.PI;return 58*Math.sin(s/235+p)*smooth(s/170)+24*Math.sin(s/101+p*.6)*smooth(s/210);}
export function channelTarget(s){return 805-.47*s-.000105*s*s;}
export function makeTerrain(seed){if(!Number.isInteger(seed)||seed<0||seed>0xffffffff)throw Error('Invalid terrain seed');const rr=rng(seed^0x61c8d34),phase=rr()*6.28,farMountains=[];for(let i=0;i<18;i++){const a=rr()*6.28,r=2500+rr()*4200;farMountains.push({x:Math.cos(a)*r,z:Math.sin(a)*r,w:650+rr()*1000,h:240+rr()*680});}
 function background(x,z){let h=65+95*fbm(x/760,z/760,seed^0x1191,5)+32*fbm(x/230,z/230,seed^0x773a,4);for(const p of farMountains){const d=((x-p.x)**2+(z-p.z)**2)/(p.w*p.w);if(d<7)h+=p.h*Math.exp(-d*1.7);}return Math.max(12,h);}
 function raw(x,z){const r=Math.hypot(x,z),a=Math.atan2(z,x);const k=Math.pow(Math.max(0,1-r/1460),1.12);let h=85+900*k+90*Math.exp(-(((r-132)/37)**2))-160*Math.exp(-((r/89)**2));const envelope=smooth((r-165)/180)*smooth((1450-r)/250);const radial=25*Math.sin(11*a+phase+.0027*r)+14*Math.sin(19*a-phase+.0041*r)+10*Math.sin(27*a+phase*.7-.009*r);h+=envelope*(radial+42*fbm(x/135,z/135,seed^0x19b3,5)+18*fbm(x/34,z/34,seed^0x8df7,4));h+=saturateRidge(r)*24*Math.abs(fbm(x/70,z/70,seed^0x10a8,4));h=mix(h,background(x,z),smooth((r-1100)/380));
 if(z>=-26&&z<=1320){const dx=x-channelX(Math.max(z,0),seed),core=1-smooth((Math.abs(dx)-42)/106);const long=smooth((z+26)/26)*smooth((1320-z)/110);h=mix(h,channelTarget(Math.max(0,z)),core*long);}
 return h;}
 function saturateRidge(r){return smooth((r-160)/150)*smooth((1400-r)/250);}
 const h=new Float64Array(GRID_N*GRID_N);let peak=-Infinity;for(let z=0;z<GRID_N;z++)for(let x=0;x<GRID_N;x++){const v=raw(GRID_MIN+x*GRID_STEP,GRID_MIN+z*GRID_STEP);h[z*GRID_N+x]=v;peak=Math.max(peak,v);}
 function height(x,z){if(x<GRID_MIN||z<GRID_MIN||x>-GRID_MIN||z>-GRID_MIN)return background(x,z);const xx=(x-GRID_MIN)/GRID_STEP,zz=(z-GRID_MIN)/GRID_STEP,i=Math.min(GRID_N-2,Math.floor(xx)),j=Math.min(GRID_N-2,Math.floor(zz)),u=xx-i,v=zz-j,a=j*GRID_N+i,b=a+1,c=a+GRID_N,d=c+1;return u+v<=1?h[a]+(h[b]-h[a])*u+(h[c]-h[a])*v:h[d]+(h[c]-h[d])*(1-u)+(h[b]-h[d])*(1-v);}
 function maxBox(x,z,r){if(x-r<GRID_MIN||z-r<GRID_MIN||x+r>-GRID_MIN||z+r>-GRID_MIN)return peak+1000;let v=-Infinity,ix0=Math.max(0,Math.floor((x-r-GRID_MIN)/GRID_STEP)),ix1=Math.min(GRID_N-1,Math.ceil((x+r-GRID_MIN)/GRID_STEP)),iz0=Math.max(0,Math.floor((z-r-GRID_MIN)/GRID_STEP)),iz1=Math.min(GRID_N-1,Math.ceil((z+r-GRID_MIN)/GRID_STEP));for(let j=iz0;j<=iz1;j++)for(let i=ix0;i<=ix1;i++)v=Math.max(v,h[j*GRID_N+i]);return v;}
 let maxChannelRise=-Infinity,minDrop=Infinity;for(let s=10;s<1110;s+=2){let a=height(channelX(s,seed),s),b=height(channelX(s+2,seed),s+2);maxChannelRise=Math.max(maxChannelRise,b-a);minDrop=Math.min(minDrop,a-b);}if(maxChannelRise>-.45)throw Error('Actual carved channel not monotonically descending '+maxChannelRise);
 return{seed,h,peak,height,background,maxBox,maxChannelRise,minDrop,noise:(x,z)=>fbm(x,z,seed^0x4ab7,4)};}
export function createEruption(seed,terrain=makeTerrain(seed)){
 const r=rng(seed^0x3f19b64),parcels=[],puffs=[];let tick=0,lastEmit=0,nextPuffId=0,nextLavaId=0,emitted=0,travel=0,initialMass=0,minLavaGap=Infinity,maxLavaSpeed=0,minPuffGap=Infinity,maxPlumeHeight=0,minSlope=Infinity,sourceTime=0;const VOL=140,START=12,SPACING=8,VENT_Y=terrain.height(0,0);
 for(let s=START;s<=708;s+=SPACING){parcels.push({id:nextLavaId++,s,v:3.1+.25*r(),volume:VOL,phase:r()*6.28});initialMass+=VOL;}
 function spawnPuff(){const a=r()*6.28,rho=1+r()*2,x=rho*Math.cos(a),z=rho*Math.sin(a);const radius=5.5+r()*1.8;let y=terrain.maxBox(x,z,radius)+radius+8.5;puffs.push({id:nextPuffId++,x,y,z,vx:1+r()*4,vy:24+r()*8,vz:(r()-.5)*3,age:0,radius,initialRadius:radius,b:r(),swirl:r()*6.28,density:1});}
 function plumeTick(dt){sourceTime+=dt;while(lastEmit<=sourceTime){spawnPuff();lastEmit+=.69+.18*r();}for(const p of puffs){p.age+=dt;const bx=7.2+2.35*Math.sin(sourceTime*.13+p.swirl),bz=-2.8+1.25*Math.cos(sourceTime*.12+p.swirl),terminal=30.5-12*smooth((p.age-12)/25);p.vx+=(bx-p.vx)*dt*.33;p.vz+=(bz-p.vz)*dt*.31;p.vy+=(terminal-p.vy)*dt*.38;p.x+=p.vx*dt;p.z+=p.vz*dt;p.y+=p.vy*dt;p.radius=p.initialRadius+2.1*p.age+.035*p.age*p.age+3.8*Math.max(0,p.age-7)+.045*Math.max(0,p.age-7)**2;p.density=Math.max(0,1-p.age/43)**.64;
 const ground=p.y-p.radius>terrain.peak+1?terrain.peak:terrain.maxBox(p.x,p.z,p.radius);const gap=p.y-p.radius-ground;minPuffGap=Math.min(minPuffGap,gap);maxPlumeHeight=Math.max(maxPlumeHeight,p.y+p.radius);if(gap<.02||!Number.isFinite(p.y+p.radius)||p.vy<0)throw Error('Ash puff penetrates actual terrain '+gap);}
 while(puffs.length&&puffs[0].age>41)puffs.shift();}
 // Established eruption at visual time zero, 22 physical seconds of deterministic plume warmup only.
 for(let j=0;j<440;j++)plumeTick(PHYS_DT);
 function lavaTick(){for(const p of parcels){const ds=.8,xa=channelX(p.s-ds,seed),xb=channelX(p.s+ds,seed),ya=terrain.height(xa,p.s-ds),yb=terrain.height(xb,p.s+ds),slope=(ya-yb)/Math.hypot(xb-xa,2*ds);if(slope<=.15)throw Error('Lava motion would climb slope');minSlope=Math.min(minSlope,slope);const prev=p.s,grav=9.81*slope/Math.sqrt(1+slope*slope);p.v+=PHYS_DT*(grav-.95*p.v);p.s+=p.v*PHYS_DT;travel+=p.s-prev;maxLavaSpeed=Math.max(maxLavaSpeed,p.v);const x=channelX(p.s,seed),y=terrain.height(x,p.s);minLavaGap=Math.min(minLavaGap,0);if(p.s>1110||p.v<0||p.v>7||!Number.isFinite(y))throw Error('Lava outside bounded channel');}
 while(parcels[0].s>START+SPACING){parcels.unshift({id:nextLavaId++,s:START,v:Math.max(2.5,parcels[0].v*.85),volume:VOL,phase:r()*6.28});emitted+=VOL;}
 for(let i=1;i<parcels.length;i++)if(parcels[i].s<=parcels[i-1].s)throw Error('Lava parcel order failed');}
 function seek(n){if(!Number.isInteger(n)||n<tick||n>720)throw Error('Volcano animation clock unsupported');while(tick<n){lavaTick();plumeTick(PHYS_DT);tick++;}const mass=parcels.reduce((a,p)=>a+p.volume,0),massError=Math.abs(mass-initialMass-emitted);if(massError)throw Error('Lava parcel volume bookkeeping mismatch');return{tick,time:tick*DT,physicalSeconds:tick*DT*TIME_SCALE,sourceTime,parcels,puffs,mass,massError,initialMass,emitted,travel,maxLavaSpeed,front:parcels[parcels.length-1].s,minSlope:tick?minSlope:.47,minLavaGap:tick?minLavaGap:0,minPuffGap,maxPlumeHeight,ventY:VENT_Y};}
 return{seek,terrain};}
