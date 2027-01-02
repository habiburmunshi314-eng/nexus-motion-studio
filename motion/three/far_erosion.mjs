/** CPU adaptation of thermal flux and apply passes from MIT
 * xiaokekeq/threejs-terrain-erosion-simulator (Ke Zehua, 2026)
 * and Lan lou Webgl-Erosion (2021). No shader/source media imported.
 * Finite-grid flux exchange preserves mass; the gameplay/collision area
 * remains exactly unchanged under the relief envelope. */
export function thermalErode(values,nx,nz,{iterations=12,cell=4,talus=.56,rate=.22}={}){
 if(!(values instanceof Float64Array)||values.length!==nx*nz||nx<3||nz<3||!Number.isInteger(iterations)||iterations<1||iterations>40||!(rate>0&&rate<=.25)||!(cell>0&&talus>=0)||values.some(v=>!Number.isFinite(v)))throw Error('Invalid relief grid');
 let h=values.slice(),delta=new Float64Array(h.length),moved=0,threshold=talus*cell;
 for(let step=0;step<iterations;step++){
  delta.fill(0);
  for(let z=0;z<nz;z++)for(let x=0;x<nx;x++){
   const i=z*nx+x,neighbors=[x>0?i-1:-1,x<nx-1?i+1:-1,z>0?i-nx:-1,z<nz-1?i+nx:-1];
   const excess=neighbors.map(j=>j<0?0:Math.max(0,h[i]-h[j]-threshold)),total=excess.reduce((a,b)=>a+b,0),max=Math.max(...excess);
   if(total<1e-12)continue;
   // Bound simultaneous outflow by the biggest available descent. No
   // mass leaves the grid and order does not affect a tick's source heights.
   const amount=rate*Math.min(total,max),share=amount/total;delta[i]-=amount;moved+=amount;
   for(let k=0;k<4;k++)if(excess[k])delta[neighbors[k]]+=excess[k]*share;
  }
  for(let i=0;i<h.length;i++)h[i]+=delta[i];
 }
 const initial=values.reduce((a,b)=>a+b,0),final=h.reduce((a,b)=>a+b,0);
 if(Math.abs(initial-final)>Math.max(1e-7,Math.abs(initial)*1e-10))throw Error('Thermal relief lost mass');
 return {heights:h,moved,massError:Math.abs(initial-final)};
}
export function makeDistantRelief(base,{wrap=false,iterations=12,cell=4}={}){
 const xmin=-288,zmin=-528,nx=145,nz=wrap?269:141,zmax=zmin+(nz-1)*cell;
 const values=new Float64Array(nx*nz);
 for(let z=0;z<nz;z++)for(let x=0;x<nx;x++)values[z*nx+x]=base(xmin+x*cell,zmin+z*cell);
 const result=thermalErode(values,nx,nz,{iterations,cell});
 const delta=result.heights.map((h,i)=>h-values[i]);const sat=v=>Math.max(0,Math.min(1,v)),smooth=v=>{v=sat(v);return v*v*(3-2*v)};
 const weight=(x,z)=>smooth(Math.max(Math.abs(x)-48,-z-74,z-34,0)/35);
 const heightAt=(x,z)=>{
  if(weight(x,z)===0||x<xmin||x>xmin+(nx-1)*cell||z<zmin||z>zmax)return base(x,z);
  const u=(x-xmin)/cell,v=(z-zmin)/cell,ix=Math.min(nx-2,Math.floor(u)),iz=Math.min(nz-2,Math.floor(v)),a=u-ix,b=v-iz,i=iz*nx+ix;
  const d=(1-b)*((1-a)*delta[i]+a*delta[i+1])+b*((1-a)*delta[i+nx]+a*delta[i+nx+1]);return base(x,z)+d*weight(x,z);
 };
 let maxDelta=0;for(const d of delta)maxDelta=Math.max(maxDelta,Math.abs(d));
 return {heightAt,stats:{reliefGrid:[nx,nz],reliefCell:cell,reliefIterations:iterations,reliefMassError:result.massError,reliefMoved:result.moved,reliefPeakDelta:maxDelta}};
}
