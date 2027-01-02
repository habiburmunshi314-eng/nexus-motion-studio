/** Original continuous fractured cliff veneer on a bounded actual terrain.
 * Uses the pre-audited MIT landscaping-field seeded 3D noise. The upper and
 * lower edges deliberately sink inside the existing ground to avoid visible
 * cutout borders. No source showpiece mesh. */
import {createNoise} from './vendor/rocks/src/landscaping-field.js';
const smooth=(a,b,v)=>{let t=Math.min(1,Math.max(0,(v-a)/(b-a)));return t*t*(3-2*t);};
export function buildNaturalCliff(T,scene,material,terrain,height,seed){
 const NX=180,NY=76,noise=createNoise(seed+771),ps=[],colors=[],idx=[];let minCorridor=Infinity;
 // Solve the existing height-field face at a given elevation rather than
 // positioning disconnected floating rocks. Actual surface mesh offset is
 // masked to zero at contour edges and into waterfall channel.
 function intersection(x,y){
  let lo=-13,hi=8;
  if(terrain(x,lo)<y)return lo;
  if(terrain(x,hi)>y)return hi;
  for(let k=0;k<24;k++){const m=(lo+hi)*.5;if(terrain(x,m)>y)lo=m;else hi=m;}
  return (lo+hi)*.5;
 }
 for(let i=0;i<=NX;i++){
  const x=-28+56*i/NX,top=Math.min(height+4.4,terrain(x,-12)-.13),bottom=-.65;
  for(let j=0;j<=NY;j++){
   const u=j/NY,y=bottom+(top-bottom)*u,base=intersection(x,y);
   const closed=smooth(0,.12,u)*(1-smooth(.78,1,u))*smooth(28,23,Math.abs(x));
   const side=smooth(2.2,4.6,Math.abs(x));
   const nx=x+noise.fbm3(x*.11,y*.10,2.7,3)*2.;
   // Multi-scale stratified cracks, broken slabs and broad rock lobes.
   const lobes=noise.fbm3(nx*.22,y*.16,4.2,4),detail=noise.fbm3(nx*.78,y*.55,7.6,3);
   const strata=Math.sin(y*1.28+noise.fbm2(x*.14,7.8,3)*1.4);
   const tectonic=.42*Math.sin(nx*.87+y*.23)+.25*Math.sin(nx*2.3-y*.56);
   const rough=(.9+lobes*1.65+detail*.64+strata*.34+tectonic)*side;
   let z=base-0.32+closed*(.72+Math.max(-.18,rough));
   if(Math.abs(x)<2.32){z=Math.min(z,-4.12);minCorridor=Math.min(minCorridor,-3.9-z);}
   ps.push(x,y,z);
   const damp=(1-smooth(1.7,3.0,Math.abs(x)))*smooth(.02,.6,u);
   const c=new T.Color(0xb5b9b5).lerp(new T.Color(0x7e9270),Math.max(0,lobes)*.42).lerp(new T.Color(0x586d64),damp*.42);colors.push(c.r,c.g,c.b);
   if(i<NX&&j<NY){const a=i*(NY+1)+j;idx.push(a,a+NY+1,a+1,a+1,a+NY+1,a+NY+2);}
  }
 }
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(ps,3));g.setAttribute('color',new T.Float32BufferAttribute(colors,3));g.setIndex(idx);g.computeVertexNormals();
 const mesh=new T.Mesh(g,material);mesh.castShadow=true;mesh.receiveShadow=true;scene.add(mesh);
 if(minCorridor<.20)throw Error('Natural cliff intrudes fall sheet');
 return {mesh,evidence:{cliffTriangles:idx.length/3,cliffVertices:ps.length/3,cliffCorridor:minCorridor}};
}
