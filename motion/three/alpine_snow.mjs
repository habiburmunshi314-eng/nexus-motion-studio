/** Original deterministic generic alpine landscape. Continuous actual mesh;
 * altitude/slope snow mask, wind-scoured ridges, licensed PBR texture blend.
 * No named terrain, people, snow avalanche, erosion simulation or external model.
 */
const clamp=(x,a,b)=>Math.min(b,Math.max(a,x)),smooth=(a,b,x)=>{const t=clamp((x-a)/(b-a),0,1);return t*t*(3-2*t);},mix=(a,b,t)=>a+(b-a)*t;
function hash(x,z,s){let t=Math.imul(x+117,0x1f123bb5)^Math.imul(z+523,0x5f356495)^s;t=Math.imul(t^(t>>>15),0x2c1b3c6d);t=Math.imul(t^(t>>>12),0x297a2d39);return((t^(t>>>15))>>>0)/4294967295;}
function noise(x,z,s){let i=Math.floor(x),j=Math.floor(z),u=x-i,v=z-j;u=u*u*(3-2*u);v=v*v*(3-2*v);return mix(mix(hash(i,j,s),hash(i+1,j,s),u),mix(hash(i,j+1,s),hash(i+1,j+1,s),u),v);}
function fbm(x,z,s){let r=0,a=.5;for(let i=0;i<5;i++){r+=a*noise(x,z,s+i*49);x=x*2.04+13.6;z=z*2.04+3.1;a*=.5;}return r;}
export function alpineField(seed){
 if(!Number.isInteger(seed)||seed<0||seed>0xffffffff)throw Error('Invalid alpine seed');
 const p=[
 [-380,-360,385,320,300,0.12],[-650,-510,490,300,300,-.15],[380,-400,420,290,330,.14],[640,-600,510,350,300,.25],
 [-150,-840,575,300,330,-.3],[190,-1000,635,340,320,.18],[-650,-1070,625,470,400,-.2],[620,-1220,720,470,370,.1],[4,-1320,665,340,300,-.14],
 [-210,-120,120,160,180,-.26],[220,-155,150,160,180,.1],[-120,70,77,125,115,0],[170,82,92,135,130,.2]
 ].map((a,i)=>[a[0]+(hash(i,3,seed)-.5)*55,a[1]+(hash(i,7,seed)-.5)*65,a[2]*(i<4?.75:1)*(.92+.16*hash(i,8,seed)),a[3]*(i<4?1.17:1),a[4]*(i<4?1.17:1),a[5]]);
 function height(x,z){
  let h=8+8*(noise(x*.016,z*.016,seed)-.4),mass=0;
  for(let j=0;j<p.length;j++){
   const [px,pz,hh,sx,sz,rot]=p[j],xx=(x-px)*Math.cos(rot)-(z-pz)*Math.sin(rot),zz=(x-px)*Math.sin(rot)+(z-pz)*Math.cos(rot);
   const a=Math.atan2(zz/sz,xx/sx),rr=Math.hypot(xx/sx,zz/sz)/(1+.11*Math.cos(a*4+j*.72)+.05*Math.sin(a*7-j*.93)); 
   const flank= Math.max(0,1-rr*.69);
   const shape=Math.pow(flank,1.56)*Math.exp(-rr*rr*.53);
   mass+=hh*shape;
  }
  // Continuous large-scale asymmetric valley and sharp, multiscale rock ribs.
  const riverCenter=42*Math.sin(z*.004+seed*.001);const valley=1-.58*Math.exp(-Math.pow((x-riverCenter)/145,2))*smooth(-50,-270,z)*(1-smooth(-740,-1120,z));
  const mask=smooth(30,160,mass),ridge=1-Math.abs(2*fbm(x*.019+3,z*.019,seed^0x7d)-1),erosion=(ridge*ridge-.38)*mask*mass*.19;
  const small=(fbm(x*.045,z*.034,seed^0x1fe)-.46)*(4+mask*18);
  h+=mass*valley+erosion+small;
  return h;
 }
 return {height,peaks:p};
}
const shaderNoise=`
float aHash(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
float aNoise(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(aHash(i),aHash(i+vec2(1,0)),f.x),mix(aHash(i+vec2(0,1)),aHash(i+vec2(1,1)),f.x),f.y);}
vec3 aWeights(vec3 n){vec3 w=pow(abs(n),vec3(4.));return w/max(.001,w.x+w.y+w.z);}
vec4 aTri(sampler2D tex,vec3 p,vec3 n,float s){vec3 w=aWeights(n);return w.x*texture2D(tex,p.yz*s)+w.y*texture2D(tex,p.xz*s)+w.z*texture2D(tex,p.xy*s);}
float snowWeight(vec3 p,vec3 n){float v=aNoise(p.xz*.028)*.62+aNoise(p.xz*.093)*.38;float incline=.45+.12*(v-.5)-.12*smoothstep(130.,460.,p.y);float cover=smoothstep(incline-.04,incline+.17,n.y);return clamp(cover,0.,1.);}
vec3 aNormal(sampler2D tex,vec3 p,vec3 n,float sc){vec3 w=aWeights(n);vec3 x=texture2D(tex,p.yz*sc).xyz*2.-1.;vec3 y=texture2D(tex,p.xz*sc).xyz*2.-1.;vec3 z=texture2D(tex,p.xy*sc).xyz*2.-1.;vec3 q=w.x*vec3(0.,x.x,x.y)+w.y*vec3(y.x,0.,y.y)+w.z*vec3(z.x,z.y,0.);return q-dot(q,n)*n;}
`;
export function materialAlpine(T,maps){
 const mat=new T.MeshStandardMaterial({color:0xffffff,roughness:.84,metalness:0});mat.onBeforeCompile=s=>{
  Object.assign(s.uniforms,Object.fromEntries(Object.entries(maps).map(([k,v])=>[k,{value:v}])));
  s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 ap;varying vec3 an;').replace('#include <begin_vertex>','#include <begin_vertex>\nap=(modelMatrix*vec4(position,1.)).xyz;an=normalize(mat3(modelMatrix)*normal);');
  s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 ap;varying vec3 an;uniform sampler2D snowDiff,snowNormal,snowRough,rockDiff,rockNormal,rockRough;\n'+shaderNoise);
  s.fragmentShader=s.fragmentShader.replace('#include <map_fragment>',`vec3 aw=normalize(an);float mask=snowWeight(ap,aw);
 vec3 sn=aTri(snowDiff,ap,aw,.30).rgb;vec3 rr=aTri(rockDiff,ap,aw,.22).rgb;
 float strata=.71+.21*aNoise(vec2(ap.x*.027+ap.y*.09,ap.z*.03))+.08*sin(ap.y*.075+ap.x*.032+ap.z*.017);float yn=dot(rr,vec3(.2126,.7152,.0722));rr=mix(rr,vec3(yn),.55)*strata*.77;
 vec3 snow=mix(sn,vec3(.92,.95,.99),.22);snow*=.91+.09*aNoise(ap.xz*.045);
 diffuseColor.rgb*=mix(rr,snow,mask);`);
  s.fragmentShader=s.fragmentShader.replace('#include <roughnessmap_fragment>',`float roughnessFactor=mix(aTri(rockRough,ap,aw,.22).r,aTri(snowRough,ap,aw,.30).r,mask);roughnessFactor=clamp(roughnessFactor,.58,1.);`);
  s.fragmentShader=s.fragmentShader.replace('#include <normal_fragment_maps>',`vec3 pn=mix(aNormal(rockNormal,ap,aw,.22)*.40,aNormal(snowNormal,ap,aw,.30)*.21,mask);vec3 mapped=normalize(aw+pn);normal=normalize((viewMatrix*vec4(mapped,0.)).xyz);`);
 };mat.customProgramCacheKey=()=> 'original-alpine-triplanar-v1';return mat;
}
export async function loadAlpineMaps(T,root,pins){
 if(pins.length!==6||pins.some(r=>r.license!=='CC0-1.0'||!r.url.startsWith('https://dl.polyhaven.org/file/ph-assets/Textures/')||!['snow_02','rock_05'].includes(r.asset)||r.file.includes('..')))throw Error('Unapproved alpine texture manifest');
 const out={},loader=new T.TextureLoader();
 for(const r of pins){const a=await fetch(root+r.file).then(x=>{if(!x.ok)throw Error('Missing texture '+r.file);return x.arrayBuffer()});const sha=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',a)),b=>b.toString(16).padStart(2,'0')).join('');if(a.byteLength!==r.bytes||sha!==r.sha256)throw Error('Changed exact alpine surface');const url=URL.createObjectURL(new Blob([a],{type:'image/jpeg'}));try{const t=await loader.loadAsync(url);t.wrapS=t.wrapT=T.RepeatWrapping;t.anisotropy=4;if(r.kind==='diff')t.colorSpace=T.SRGBColorSpace;out[(r.asset==='snow_02'?'snow':'rock')+({diff:'Diff',nor_gl:'Normal',rough:'Rough'}[r.kind])]=t;}finally{URL.revokeObjectURL(url);}}
 if(Object.keys(out).length!==6)throw Error('Incomplete PBR maps');return out;
}
export function makeAlpine(T,scene,seed,maps){
 const field=alpineField(seed),g=new T.BufferGeometry(),verts=[],uv=[],inds=[],X=[],Z=[];
 for(let x=-1080;x<=1080;x+=Math.abs(x)<210?3.6:9)X.push(x);for(let z=-1600;z<=230;z+=z>-210?4:9)Z.push(z);
 let min=Infinity,max=-Infinity;for(const z of Z)for(const x of X){const h=field.height(x,z);if(!Number.isFinite(h))throw Error('Invalid alpine height');min=Math.min(min,h);max=Math.max(max,h);verts.push(x,h,z);uv.push(x*.2,z*.2);}
 const nx=X.length;
 for(let j=0;j<Z.length-1;j++)for(let i=0;i<nx-1;i++){let a=j*nx+i,b=a+1,c=a+nx,d=c+1;inds.push(a,c,b,b,c,d);}
 g.setAttribute('position',new T.Float32BufferAttribute(verts,3));g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));g.setIndex(inds);g.computeVertexNormals();g.computeBoundingSphere();
 const mesh=new T.Mesh(g,materialAlpine(T,maps));mesh.receiveShadow=true;mesh.castShadow=false;scene.add(mesh);scene.updateMatrixWorld(true);
 const ns=g.attributes.normal;let steep=0,flat=0;for(let k=0;k<ns.count;k++){const y=ns.getY(k);if(y<.45)steep++;else if(y>.67)flat++;}
 if(max-min<400||steep<1000||flat<1000)throw Error('Insufficient real alpine terrain relief');
 return {mesh,field,stats:{version:'alpine-snow-v1',seed,grid:[X.length,Z.length],vertices:verts.length/3,triangles:inds.length/3,minHeight:min,maxHeight:max,steepVertices:steep,snowVertices:flat,peaks:field.peaks.length}};
}
export function alpineCamera(T,world,style,p){
 const eyeXZ={push:[-75,180,-30,130],arc:[-100,150,100,150],pull:[32,115,48,190]}[style];if(!eyeXZ||!Number.isFinite(p)||p<0||p>1)throw Error('Invalid alpine camera');
 const v=p*p*(3-2*p),x=mix(eyeXZ[0],eyeXZ[2],v),z=mix(eyeXZ[1],eyeXZ[3],v),ray=new T.Raycaster(new T.Vector3(x,1500,z),new T.Vector3(0,-1,0)),hit=ray.intersectObject(world.mesh,false)[0];
 if(!hit)throw Error('Camera outside actual alpine mesh');const y=hit.point.y+95;const eye=[x,y,z],target=[x*.13,165,-740];return {eye,target,cameraGround:hit.point.y,clearance:y-hit.point.y};
}
