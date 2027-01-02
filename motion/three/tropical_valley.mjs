/** Original terrain and continuous forest canopy LOD. Fictional humid valley,
 * no site/species/period claim. Real Tevy near vegetation is separately pinned.
 * Far canopy is actual triangulated relief, with a tiled diffuse bake derived
 * from exact CC0 fig foliage (not stock imagery, skybox, screenshots or music).
 */
const mix=(a,b,t)=>a+(b-a)*t,clamp=(x,a,b)=>Math.min(b,Math.max(a,x)),smooth=(a,b,x)=>{const t=clamp((x-a)/(b-a),0,1);return t*t*(3-2*t);};
function hash(x,z,s){let t=Math.imul(x+117,0x1f123bb5)^Math.imul(z+523,0x5f356495)^s;t=Math.imul(t^(t>>>15),0x2c1b3c6d);t=Math.imul(t^(t>>>15),0x297a2d39);return((t^(t>>>15))>>>0)/4294967295;}
function noise(x,z,s){let a=Math.floor(x),b=Math.floor(z),u=smooth(0,1,x-a),v=smooth(0,1,z-b);return mix(mix(hash(a,b,s),hash(a+1,b,s),u),mix(hash(a,b+1,s),hash(a+1,b+1,s),u),v);}
function fbm(x,z,s,N=5){let n=0,a=.52;for(let i=0;i<N;i++){n+=a*noise(x,z,s+i*31);a*=.49;x=x*2.01+7;z=z*2.09+17;}return n;}
export function tropicalField(seed){
 if(!Number.isInteger(seed)||seed<0||seed>4294967295)throw Error('Invalid tropical seed');
 const raw=[
  [-175,-250,218,132,210], [208,-340,280,175,240],[-355,-520,410,240,310],[350,-650,435,262,315],
  [-140,-915,333,220,270],[170,-1180,532,340,400],[-500,-1050,640,375,330],[550,-1420,690,340,450],
  [-420,-2050,905,540,550],[210,-2030,750,340,490],[680,-2380,920,450,550],[-90,-2650,980,500,650],
  [-680,-2840,1050,620,650],[720,-2980,1120,650,600],
  [-83,66,46,120,142],[104,64,51,117,142]
 ];
 const peaks=raw.map((p,i)=>[p[0]+(hash(i,1,seed)-.5)*55,p[1]+(hash(i,2,seed)-.5)*90,p[2]*(.88+.25*hash(i,3,seed)),p[3],p[4],(hash(i,4,seed)-.5)*.7]);
 const riverX=z=>62*Math.sin(z*.0037+(seed%80)*.015)+27*Math.sin(z*.0074+2.1),riverWidth=z=>13+6*(.5+.5*Math.sin(z*.0063+seed%11)),riverY=z=>10-z*.007;
 function height(x,z){
  let mass=0;for(let j=0;j<peaks.length;j++){const [cx,cz,H,w,d,turn]=peaks[j],xx=(x-cx)*Math.cos(turn)-(z-cz)*Math.sin(turn),zz=(x-cx)*Math.sin(turn)+(z-cz)*Math.cos(turn),a=Math.atan2(zz/d,xx/w);let r=Math.hypot(xx/w,zz/d)/(1+.10*Math.cos(3*a+j*.71)+.05*Math.sin(5*a+j));mass+=H*Math.exp(-1.55*r*r)*Math.max(0,1-.27*r);}
  let h=4+mass+(fbm(x*.021,z*.020,seed^923)-.47)*Math.min(41,5+mass*.13)+(fbm(x*.005,z*.006,seed^391)-.46)*Math.min(70,12+mass*.24);
  const d=Math.abs(x-riverX(z)),w=riverWidth(z);
  const bed=riverY(z)-2.7+1.2*smooth(w*.3,w,d);
  const channel=smooth(w*.8,w+4,d);
  const side=smooth(w+4,w+138,d);
  let riverBend=mix(bed,riverY(z)+1.6,channel);
  const slopeCap=riverY(z)+1.6+Math.max(0,d-w-4)*1.34; riverBend=mix(riverBend,Math.min(h,slopeCap),side);
  const valley=smooth(190,110,z)*(1-smooth(-1630,-1800,z)); // near mouth to far terminus, bounded
  return mix(h,riverBend,valley);
 }
 return {height,peaks,riverX,riverWidth,riverY};
}
function grid(T,X,Z,f,colorFn){let v=[],col=[],uv=[],idx=[],min=Infinity,max=-Infinity;for(const z of Z)for(const x of X){let y=f(x,z);min=Math.min(min,y);max=Math.max(max,y);v.push(x,y,z);const c=colorFn(x,y,z);col.push(c.r,c.g,c.b);uv.push(x*.024,z*.024);}
 const nx=X.length;for(let j=0;j<Z.length-1;j++)for(let i=0;i<nx-1;i++){let a=j*nx+i,b=a+1,c=a+nx,d=c+1;idx.push(a,c,b,b,c,d);}
 let g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(v,3));g.setAttribute('color',new T.Float32BufferAttribute(col,3));g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));g.setIndex(idx);g.computeVertexNormals();g.computeBoundingSphere();return {g,v,nx,min,max,triangles:idx.length/3};
}
function getGround(X,Z,grid){return (x,z)=>{const search=(A,v)=>{let i=0,j=A.length-1;while(j-i>1){let k=(i+j)>>1;if(A[k]<=v)i=k;else j=k;}return i;};let i=search(X,x),j=search(Z,z);if(x<X[i]||x>X[i+1]||z<Z[j]||z>Z[j+1])throw Error('Outside actual mesh');let u=(x-X[i])/(X[i+1]-X[i]),w=(z-Z[j])/(Z[j+1]-Z[j]),v=grid.v,nx=grid.nx,a=v[(j*nx+i)*3+1],b=v[(j*nx+i+1)*3+1],c=v[((j+1)*nx+i)*3+1],d=v[((j+1)*nx+i+1)*3+1];return u+w<=1?a+(b-a)*u+(c-a)*w:d+(c-d)*(1-u)+(b-d)*(1-w);};}
function canopyLobe(x,z,seed){
 // Variable-size cellular crowns merged into a continuous rough canopy. The
 // warped coordinates, irregular center jitter and varying sizes prevent rows.
 let p=x*.061+2.1*noise(x*.018,z*.018,seed^55),q=z*.061+2.4*noise(x*.018+31,z*.018-18,seed^11);
 let cx=Math.floor(p),cz=Math.floor(q),winner=-Infinity,variation=0,radius=0;
 for(let i=-1;i<=1;i++)for(let j=-1;j<=1;j++){let a=cx+i,b=cz+j,ox=a+.11+.78*hash(a,b,seed),oz=b+.1+.8*hash(a,b,seed^17),w=.6+.58*hash(a,b,seed^417),r=Math.hypot((p-ox)*w,(q-oz)/w);let h=5+9*hash(a,b,seed^319)-8*r*r;
  if(h>winner){winner=h;variation=hash(a,b,seed^43);radius=r;}
 }
 return {h:Math.max(1,winner),variation,radius};
}
export function makeTropical(T,scene,seed){
 const f=tropicalField(seed),X=[],Z=[];for(let x=-1450;x<=1450;x+=Math.abs(x)<105?3.4:Math.abs(x)<400?7:16)X.push(x);for(let z=-3200;z<=185;z+=z>-1900?7:19)Z.push(z);
 const groundGrid=grid(T,X,Z,f.height,(x,y,z)=>{const a=fbm(x*.055,z*.055,seed^98),c=new T.Color(0x485d2e).lerp(new T.Color(0x233a23),a);c.lerp(new T.Color(0x71694a),smooth(.7,.95,a));return c;});
 const ground=getGround(X,Z,groundGrid),mesh=new T.Mesh(groundGrid.g,new T.MeshStandardMaterial({vertexColors:true,roughness:1}));mesh.name='tropical-actual-terrain';scene.add(mesh);mesh.updateMatrixWorld(true);
 const CX=[],CZ=[];for(let x=-1240;x<=1240;x+=Math.abs(x)<430?4.8:11)CX.push(x);for(let z=-3200;z<=-18;z+=z>-1000?5.2:z>-1850?10:18)CZ.push(z);
 function cover(x,z){const d=Math.abs(x-f.riverX(z)),w=f.riverWidth(z);let fade=(1-smooth(-280,-70,z))*smooth(w+1,w+24,d);return mix(1,fade,smooth(-3230,-1900,z));}
 function canopyH(x,z){const h=ground(x,z),c=canopyLobe(x,z,seed),v=cover(x,z);return h-.5+v*(6+c.h*.68+5*fbm(x*.012,z*.012,seed+19,3)+1.8*fbm(x*.15,z*.15,seed+7,3));}
 const canopyGrid=grid(T,CX,CZ,canopyH,(x,y,z)=>{
  let c=canopyLobe(x,z,seed),a=fbm(x*.015,z*.017,seed^75),b=fbm(x*.095,z*.098,seed^19);let c0=new T.Color().setRGB(.53,.68,.62),c1=new T.Color().setRGB(.84,.94,.77);
  const color=c0.lerp(c1,clamp(a*.85+c.variation*.17+b*.1,0,1));color.multiplyScalar(.79+.21*(1-smooth(.48,.82,c.radius)));
  return color;
 });
 // Drop triangles on the river corridor and where the continuous canopy
 // blends to actual near fig trees. Remaining edges are interpolated relief.
 const keep=[];let ind=canopyGrid.g.index.array;for(let k=0;k<ind.length;k+=3){let a=ind[k],b=ind[k+1],c=ind[k+2],v=canopyGrid.v;if(Math.min(cover(v[a*3],v[a*3+2]),cover(v[b*3],v[b*3+2]),cover(v[c*3],v[c*3+2]))>.13)keep.push(a,b,c);}
 canopyGrid.g.setIndex(keep);canopyGrid.g.computeVertexNormals();
 let canopyMat=new T.MeshStandardMaterial({vertexColors:true,roughness:.91,metalness:0});
 // Tri-planar projection avoids stretched vertical stripes on steep slopes.
 // The same baked foliage maps actual mesh surfaces including clustered LOD.
 function installProjection(mat){
 mat.onBeforeCompile=s=>{
  s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 tcP;varying vec3 tcN;').replace('#include <begin_vertex>',`#include <begin_vertex>
  vec3 cp=position;vec3 cn=normal;
  #ifdef USE_INSTANCING
  cp=(instanceMatrix*vec4(cp,1.)).xyz;cn=mat3(instanceMatrix)*cn;
  #endif
  tcP=(modelMatrix*vec4(cp,1.)).xyz;tcN=normalize(mat3(modelMatrix)*cn);`);
  s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 tcP;varying vec3 tcN;').replace('#include <map_fragment>',`
  vec3 weights=pow(abs(normalize(tcN)),vec3(4.));weights/=max(.001,weights.x+weights.y+weights.z);
  vec3 tex=weights.x*texture2D(map,tcP.zy*.030).rgb+weights.y*texture2D(map,tcP.xz*.030).rgb+weights.z*texture2D(map,tcP.xy*.030).rgb;
  diffuseColor.rgb*=tex;`);
 };
 mat.customProgramCacheKey=()=> 'tropical-exact-baked-foliage-3d-v51';
 }
 installProjection(canopyMat);
 let canopy=new T.Mesh(canopyGrid.g,canopyMat);canopy.name='tropical-continuous-canopy';scene.add(canopy);canopy.updateMatrixWorld(true);
 // Simple bounded river mesh. Every vertex and center lies on a verified
 // riverbed; shallow surface declines from valley far to near.
 const wv=[],wi=[],uv=[];let wetMin=Infinity,wetMax=-Infinity;let samples=0;
 for(let z=-1630;z<=88;z+=3.1){const w=f.riverWidth(z)*.62,c=f.riverX(z),y=f.riverY(z),t=[c-w,c,c+w];for(const x of t){let dep=y-ground(x,z);wetMin=Math.min(wetMin,dep);wetMax=Math.max(wetMax,dep);wv.push(x,y,z);uv.push(x*.15,z*.11);samples++;}}
 for(let j=0;j<(wv.length/9)-1;j++)for(let k=0;k<2;k++){let a=j*3+k,b=a+1,c=a+3,d=c+1;wi.push(a,c,b,b,c,d);}
 const waterG=new T.BufferGeometry();waterG.setAttribute('position',new T.Float32BufferAttribute(wv,3));waterG.setAttribute('uv',new T.Float32BufferAttribute(uv,2));waterG.setIndex(wi);waterG.computeVertexNormals();
 const waterMat=new T.MeshStandardMaterial({color:0x326969,roughness:.38,metalness:.16});waterMat.onBeforeCompile=s=>{s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 waterP;').replace('#include <begin_vertex>','#include <begin_vertex>\nwaterP=position;');s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 waterP;').replace('#include <color_fragment>','#include <color_fragment>\nfloat rip=sin(waterP.z*.45+sin(waterP.x*.38)*1.4)*sin(waterP.x*.53+waterP.z*.08);diffuseColor.rgb*=.92+.08*rip;');};
 const water=new T.Mesh(waterG,waterMat);water.name='tropical-bounded-river';scene.add(water);
 let error=0,ray=new T.Raycaster(new T.Vector3(),new T.Vector3(0,-1,0)),probes=[];
 for(let j=0;j<42;j++){let x=-760+1520*hash(j,9,seed),z=-2800+2690*hash(j,10,seed),y=ground(x,z);ray.ray.origin.set(x,3000,z);let h=ray.intersectObject(mesh,false)[0];if(!h)throw Error('No actual ground ray');error=Math.max(error,Math.abs(h.point.y-y));probes.push([x,y,z]);}
 if(error>.001||groundGrid.max-groundGrid.min<500||wetMin<-.5||wetMax>8)throw Error('Tropical depth/ground proof failed '+JSON.stringify({error,wetMin,wetMax}));
 const stats={seed,version:'tropical-valley-v5.3',groundVertices:groundGrid.g.attributes.position.count,groundTriangles:groundGrid.triangles,canopyVertices:canopyGrid.g.attributes.position.count,canopyTriangles:keep.length/3,distinctRidges:16,min:groundGrid.min,max:groundGrid.max,groundProbes:probes.length,anchorMaxError:error,riverTriangles:wi.length/3,riverDepthRange:[wetMin,wetMax],riverMeshSamples:samples};
 function setFoliageBake(tex){canopyMat.map=tex;canopyMat.needsUpdate=true;stats.foliageBake=true;}
 return {mesh,ground,cover,canopyH,canopy,setFoliageBake,field:f,stats};
}
export function tropicalCamera(T,w,style,p){
 if(!Number.isFinite(p)||p<0||p>1)throw Error('camera progress');let t=smooth(0,1,p),r={push:[-10,115,8,86],arc:[-29,103,30,103],pull:[16,83,-7,125]}[style];if(!r)throw Error('camera style');
 let x=mix(r[0],r[2],t),z=mix(r[1],r[3],t),ground=w.ground(x,z),eye=[x,ground+64,z],target=[x*.2+15,73,-560];let ray=new T.Raycaster(new T.Vector3(x,2500,z),new T.Vector3(0,-1,0)),hit=ray.intersectObject(w.mesh,false)[0],actual=hit?.point.y;
 if(!Number.isFinite(actual)||Math.abs(actual-ground)>.001)throw Error('camera ground mismatch');return {eye,target,ground:actual,clearance:eye[1]-actual};
}
