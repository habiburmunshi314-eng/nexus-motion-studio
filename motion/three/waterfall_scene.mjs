/** Original generic mountain waterfall. Gravity-timed layered sheets and spray
 * adapted from MIT Water World source; current CC0 rock textures and WeedsJS
 * tree geometry. No original demo assets or source audio. */
import * as T from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {KTX2Loader} from 'three/addons/loaders/KTX2Loader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {addTriplanarProjection} from './vendor/rocks/src/landscaping-materials.js';
import {random} from './landscape.mjs';
import {dropAt,fallTime,curtainRows,G} from './waterfall_physics.mjs';
import {buildNaturalCliff} from './waterfall_cliff.mjs';


const seed=Number(new URLSearchParams(location.search).get('seed')||671492),r=random(seed),scene=new T.Scene(),renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true,powerPreference:'high-performance'});
renderer.setSize(innerWidth,innerHeight);renderer.setPixelRatio(1);renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.05;renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap;document.body.appendChild(renderer.domElement);
const camera=new T.PerspectiveCamera(47,innerWidth/innerHeight,.05,1000);
scene.background=new T.Color(0xbacede);scene.fog=new T.FogExp2(0xbacede,.004);
const sun=new T.DirectionalLight(0xffe8cd,3.4);sun.position.set(-25,55,34);sun.target.position.set(0,7,-7);scene.add(sun,sun.target,new T.HemisphereLight(0xd7e9ff,0x6b7857,1.85));sun.castShadow=true;sun.shadow.mapSize.set(1024,1024);Object.assign(sun.shadow.camera,{left:-33,right:33,top:33,bottom:-33,near:.5,far:130});sun.shadow.normalBias=.04;
const H=17.6+(seed%5)*.35,lip=[0,H+.12,-3.9],pool=.02,dropH=lip[1]-pool,Tfall=fallTime(dropH),fallEnd=dropAt({lip,height:dropH,vz:3.3},Tfall),footZ=fallEnd.z;
const mix=(a,b,t)=>a+(b-a)*t,clamp=t=>Math.min(1,Math.max(0,t)),smooth=(a,b,t)=>{t=clamp((t-a)/(b-a));return t*t*(3-2*t)};
function noise(x,z){return .52*Math.sin(x*.63+seed%31)*Math.sin(z*.38+3)+.24*Math.cos(x*1.31+z*.85)+.12*Math.sin(x*3.7-z*1.72);}
function terrain(x,z){
 const side=Math.abs(x),poolRad=Math.hypot(x/12.4,(z-7)/11.7),base=mix(-2.55,2.5,smooth(.74,1.18,poolRad))+.42*noise(x,z);
 const cliffZ=-4.25+2.70*Math.sin(x*.25)+1.25*Math.sin(x*.69)+.48*Math.sin(x*1.55);
 const edge=mix(-4.3,cliffZ,smooth(2.7,7,side)),wall=1-smooth(edge-.17,edge+.75+2.3*smooth(3,8,side)*(.6+.4*Math.sin(x*.35)**2),z);
 const local=H+noise(x,z)*2.4+1.6*Math.sin(x*.19)+2.1*Math.sin(x*.085+1);
 const plateau=mix(H,local,smooth(2.5,7,side));
 const mountain=28*smooth(-28,-92,z)*(.67+.33*Math.sin(x*.078+1.2)**2)+18*smooth(18,68,side)*(.44+.56*Math.sin(z*.09+2)**2);
 const cliff=wall*(plateau-base);
 const sideHill=3.2*smooth(9,22,side)*smooth(20,-5,z);
 return base+cliff+mountain+sideHill+wall*smooth(3,8,side)*(1.2*Math.sin(x*.85+z*.28)+.75*Math.sin(x*1.9-z*.65));
}
// Terrain is one continuous actual 3D grid with a deep natural basin, steep
// irregular cliff and far hills. Precise fine sampling around the lip.
const rockPins={
 Diffuse:[3274198,'2e7d3905a272ac7a83b0011e8d453909a6a69bb020bfa99ea1e203c9f7d549df'],
 nor_gl:[4268677,'018b06ff3c50f5bfca8619bd6807d20a35186fea8e02b18e85d0564932beade6'],
 Rough:[1334746,'6e99d48bd19758e3bc7d008165fa14804da6c7a2a5f654f42a5b277198873c3a']};
const rockTex=await Promise.all(Object.entries(rockPins).map(async([k,pin])=>{const b=await fetch('./assets/waterfall/rock_3_'+k+'.jpg').then(r=>{if(!r.ok)throw Error('Missing rock texture');return r.arrayBuffer()});const sha=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),v=>v.toString(16).padStart(2,'0')).join('');if(sha!==pin[1]||b.byteLength!==pin[0])throw Error('Changed rock texture');const uri=URL.createObjectURL(new Blob([b],{type:'image/jpeg'}));try{return await new T.TextureLoader().loadAsync(uri);}finally{URL.revokeObjectURL(uri);}}));
rockTex[0].colorSpace=T.SRGBColorSpace;for(const t of rockTex){t.wrapS=t.wrapT=T.RepeatWrapping;t.anisotropy=4;}
const other=await new T.TextureLoader().loadAsync('./assets/aerial_grass_rock_Diffuse.jpg');other.colorSpace=T.SRGBColorSpace;other.wrapS=other.wrapT=T.RepeatWrapping;
const rockMat=new T.MeshStandardMaterial({map:rockTex[0],normalMap:rockTex[1],roughnessMap:rockTex[2],roughness:.96,vertexColors:true});
addTriplanarProjection(rockMat,{metresPerTile:2.4,normalStrength:.85,strata:0});
const baseCompile=rockMat.onBeforeCompile;
rockMat.onBeforeCompile=shader=>{baseCompile(shader);shader.uniforms.uMossRock={value:other};
shader.fragmentShader=shader.fragmentShader.replace('#include <common>','#include <common>\nuniform sampler2D uMossRock;').replace('diffuseColor *= triColor;',`
vec3 p=vTriWorldPos;
vec3 w=triWeights();
vec3 warp=vec3(sin(p.y*.33+p.z*.18),sin(p.x*.23+p.z*.27),sin(p.y*.27-p.x*.18))*1.3;
vec3 q=p+warp;
vec3 alt=texture2D(uMossRock,q.zy*.16).rgb*w.x+texture2D(uMossRock,q.xz*.16).rgb*w.y+texture2D(uMossRock,q.xy*.16).rgb*w.z;
float strata=.5+.5*sin(p.y*.29+sin(p.x*.13)*2.+sin(p.z*.16));
float band=.5+.5*sin(p.x*.37+p.y*.16+2.*sin(p.z*.23));
triColor.rgb=mix(triColor.rgb,alt,smoothstep(.24,.74,band)*.32)*mix(.72,1.09,strata);
float wet=(1.-smoothstep(1.7,3.2,abs(p.x))) * (1.-smoothstep(17.,20.,p.y)); triColor.rgb*=mix(vec3(1.),vec3(.57,.68,.64),wet*.76); diffuseColor*=triColor;
`);};rockMat.customProgramCacheKey=()=> 'nexus-fall-warped-geo-v2';
const groundGeo=new T.PlaneGeometry(146,146,240,240).rotateX(-Math.PI/2).translate(0,0,-31),a=groundGeo.attributes.position,cols=[];
for(let i=0;i<a.count;i++){const x=a.getX(i),z=a.getZ(i),h=terrain(x,z);a.setY(i,h);const q=Math.hypot(terrain(x+.3,z)-terrain(x-.3,z),terrain(x,z+.3)-terrain(x,z-.3))/.6,grass=(1-smooth(.48,1.30,q))*smooth(.3,2.5,h),wet=1-smooth(.4,2.0,h),color=new T.Color(0xb7bbbc).lerp(new T.Color(0x668756),grass*.86).lerp(new T.Color(0x616b60),wet*.35);cols.push(color.r,color.g,color.b);}
groundGeo.setAttribute('color',new T.Float32BufferAttribute(cols,3));groundGeo.computeVertexNormals();const ground=new T.Mesh(groundGeo,rockMat);ground.receiveShadow=true;ground.castShadow=true;scene.add(ground);const cliff=buildNaturalCliff(T,scene,rockMat,terrain,H,seed),rockEvidence=cliff.evidence;
const ray=new T.Raycaster(new T.Vector3(),new T.Vector3(0,-1,0));scene.updateMatrixWorld(true);function groundAt(x,z){ray.ray.origin.set(x,120,z);return ray.intersectObject(ground,false)[0]?.point.y??-999;}
const places=[[],[]];
for(let i=0;i<520;i++){const x=(r()-.5)*110,z=16-r()*102,y=terrain(x,z),slope=Math.hypot(terrain(x+.5,z)-terrain(x-.5,z),terrain(x,z+.5)-terrain(x,z-.5));if(y<2||slope>1.3||Math.abs(x)<6&&z>-12&&z<-2||Math.abs(x)<14&&z>0||places.flat().some(p=>Math.hypot(p.x-x,p.z-z)<4.1))continue;const yy=groundAt(x,z);if(yy<1)continue;places[i%2].push({x,y:yy-.025,z,sc:.60+r()*.43,turn:r()*6.28});}
const names=['scots-pine','european-beech'],pins=await fetch('./tevy_tree_pins.json').then(r=>r.json()),loaderKTX=new KTX2Loader().setTranscoderPath('./vendor/node_modules/three/examples/jsm/libs/basis/').detectSupport(renderer);
const loader=new GLTFLoader().setKTX2Loader(loaderKTX).setMeshoptDecoder(MeshoptDecoder);await MeshoptDecoder.ready;
const o=new T.Object3D(),M=new T.Matrix4(),modelPins=[],treeMetrics={count:0,triangles:0,maxRootError:0,lods:[0,0]};
for(let k=0;k<2;k++)for(let lod of [1,2]){
 const subset=places[k].filter(p=>(p.z>-26&&Math.abs(p.x)<30?1:2)===lod);if(!subset.length)continue;
 const pin=pins.find(v=>v.slug===names[k]&&v.lod===lod);if(!pin||pin.license!=='CC0-1.0')throw Error('Missing audited waterfall tree');
 const data=await fetch('./assets/tevy/'+pin.file).then(r=>{if(!r.ok)throw Error('Missing tree');return r.arrayBuffer()});
 const sha=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',data)),v=>v.toString(16).padStart(2,'0')).join('');if(sha!==pin.sha256||data.byteLength!==pin.bytes)throw Error('Changed waterfall tree');
 const gltf=await loader.parseAsync(data,'./assets/tevy/');gltf.scene.updateMatrixWorld(true);const b=new T.Box3().setFromObject(gltf.scene,true),size=b.getSize(new T.Vector3());if(Math.abs(size.y-pin.dimensions.y)>pin.dimensions.y*.22)throw Error('Invalid tree scale');modelPins.push(sha);
 let tris=0;gltf.scene.traverse(src=>{if(!src.isMesh)return;tris+=(src.geometry.index?.count??src.geometry.attributes.position.count)/3;
  const m=new T.InstancedMesh(src.geometry,src.material,subset.length);
  subset.forEach((p,i)=>{o.position.set(p.x,p.y,p.z);o.rotation.set(0,p.turn,0);o.scale.setScalar(p.sc*14/size.y);o.updateMatrix();m.setMatrixAt(i,M.multiplyMatrices(o.matrix,src.matrixWorld));});
  m.computeBoundingSphere();m.castShadow=lod===1;m.receiveShadow=true;scene.add(m);});
 if(tris!==pin.triangles)throw Error('Tree triangles mismatch');treeMetrics.triangles+=tris*subset.length;treeMetrics.count+=subset.length;treeMetrics.lods[lod-1]+=subset.length;
 for(const p of subset)treeMetrics.maxRootError=Math.max(treeMetrics.maxRootError,Math.abs(groundAt(p.x,p.z)-p.y));
}
loaderKTX.dispose();if(treeMetrics.count<90||treeMetrics.maxRootError>.026||!treeMetrics.lods.every(x=>x>0))throw Error('Waterfall tree terrain evidence failed');
const time={value:0};
const waterMat=new T.ShaderMaterial({side:T.DoubleSide,uniforms:{time,foot:{value:new T.Vector2(0,footZ)}},vertexShader:`varying vec3 p;uniform float time;void main(){vec3 q=position;q.y+=.024*sin(q.x*2.7+q.z*1.4-time*4.3)+.015*sin(q.z*4.3-q.x*1.3-time*3.4);p=q;gl_Position=projectionMatrix*modelViewMatrix*vec4(q,1.);}`,fragmentShader:`
varying vec3 p;uniform float time;uniform vec2 foot;
float hash(vec2 x){return fract(sin(dot(x,vec2(127.1,311.7)))*43758.5453);}
float n(vec2 x){vec2 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+1.),f.x),f.y);}
void main(){vec3 v=normalize(cameraPosition-p);float a=p.x*2.7+p.z*1.4-time*4.3,b=p.z*4.3-p.x*1.3-time*3.4;float c=dot(p.xz,vec2(.65,2.3))-time*3.6;vec2 f0=p.xz*1.9+time*.15;
vec2 jitter=vec2(n(f0+vec2(.13,0))-n(f0-vec2(.13,0)),n(f0+vec2(0,.13))-n(f0-vec2(0,.13)))*.12;vec3 N=normalize(vec3(-.034*cos(a)+.013*cos(b)+.018*cos(c)+jitter.x,1.,-.019*cos(a)-.035*cos(b)+.031*cos(c)+jitter.y));float f=.025+.975*pow(1.-max(0.,dot(v,N)),5.);
vec3 R=reflect(-v,N);float shore=smoothstep(.74,1.05,length(vec2(p.x/12.4,(p.z-7.)/11.7)));vec3 base=mix(vec3(.018,.115,.102),vec3(.12,.17,.11),shore*.75);vec3 col=mix(base,mix(vec3(.22,.26,.24),vec3(.31,.45,.50),max(0.,R.y)),f*.73+.04);
float shine=pow(max(0.,dot(R,normalize(vec3(-.45,.76,.45)))),115.)*1.5;
float d=length(p.xz-foot);float ring=abs(sin(d*5.7-time*7.+n(p.xz*2.7)*1.4));float foam=(1.-smoothstep(1.5,6.,d))*smoothstep(.55,.81,n(p.xz*3.5+time*.27))+(1.-smoothstep(1.,7.,d))*smoothstep(.94,1.,ring)*.11*smoothstep(.4,.82,n(p.xz*2.+time*.21));
col=mix(col,vec3(.73,.86,.85),clamp(foam,0.,.95))+vec3(1.,.90,.75)*shine;gl_FragColor=vec4(col,1.);
#include <tonemapping_fragment>
#include <colorspace_fragment>
}`});
const pg=new T.PlaneGeometry(30,26,90,78).rotateX(-Math.PI/2).translate(0,pool,7);scene.add(new T.Mesh(pg,waterMat));
const rows=curtainRows(dropH,lip,0,3.3,44);
let fallGroundClearance=Infinity,fallGroundProbes=0;
for(const row of rows){for(const x of [-1.3,0,1.3]){const ground=groundAt(x,row.z),gap=row.y-ground;fallGroundClearance=Math.min(fallGroundClearance,gap);fallGroundProbes++;}}
const rimGap=lip[1]-groundAt(0,-4.75),poolDepth=pool-groundAt(0,footZ);const cliffRay=new T.Raycaster(new T.Vector3(),new T.Vector3(0,0,-1));let frontProbes=0,minFrontGap=Infinity;for(const row of rows){for(const x of [-1.3,0,1.3]){cliffRay.ray.origin.set(x,row.y,60);const hit=cliffRay.intersectObject(cliff.mesh,false)[0];if(hit){frontProbes++;minFrontGap=Math.min(minFrontGap,row.z-.12-hit.point.z);}}}if(frontProbes<100||minFrontGap<.05)throw Error('Cliff/water front probe failure '+JSON.stringify({frontProbes,minFrontGap}));
if(fallGroundClearance<-.06||poolDepth<.35||rimGap<-.12||rimGap>1.0)throw Error('Waterfall does not meet surface '+JSON.stringify({fallGroundClearance,fallGroundProbes,rimGap,poolDepth}));
// The upstream ribbon actually touches the rendered rim before the ballistic drop.
const feedP=[],feedUV=[],feedIdx=[],FN=15,FW=9;
for(let i=0;i<FN;i++){const z=-8.4+4.5*i/(FN-1);for(let j=0;j<FW;j++){const x=(j/(FW-1)-.5)*3.4,y=z< -4.7?groundAt(x,z)+.07:lip[1];feedP.push(x,y,z);feedUV.push(x*.12,z*.12);if(i<FN-1&&j<FW-1){const k=i*FW+j;feedIdx.push(k,k+FW,k+1,k+1,k+FW,k+FW+1);}}}
const feedG=new T.BufferGeometry();feedG.setAttribute('position',new T.Float32BufferAttribute(feedP,3));feedG.setAttribute('uv',new T.Float32BufferAttribute(feedUV,2));feedG.setIndex(feedIdx);feedG.computeVertexNormals();const feeder=new T.Mesh(feedG,new T.MeshStandardMaterial({color:0x4c9696,metalness:.35,roughness:.22,side:T.DoubleSide}));scene.add(feeder);

function sheet(layer){const ps=[],uv=[],idx=[],W=17;
 for(let i=0;i<rows.length;i++){const f=rows[i],down=f.t/Tfall,w=1.7+down*.38;for(let j=0;j<W;j++){const u=j/(W-1),x=(u-.5)*2*w,curve=.12*Math.sin(u*6.28)+.13*layer*down;ps.push(x,f.y,f.z+curve+layer*.19);uv.push(u,f.t);if(i<rows.length-1&&j<W-1){const k=i*W+j;idx.push(k,k+W,k+1,k+1,k+W,k+W+1);}}}
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(ps,3));g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));g.setIndex(idx);return g;}
for(let l=0;l<2;l++){const mat=new T.ShaderMaterial({transparent:true,depthWrite:false,side:T.DoubleSide,uniforms:{time,layer:{value:l},duration:{value:Tfall}},vertexShader:'varying vec2 v;void main(){v=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:`
varying vec2 v;uniform float time,layer,duration;
float hash(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+1.),f.x),f.y);}
void main(){float u=v.x,down=v.y/duration,phase=v.y-time;float ropes=.59*n(vec2(u*26.+layer*13.,phase*5.))+.41*n(vec2(u*83.+layer*27.,phase*12.));float surge=n(vec2(u*8.,phase*3.));
float a=mix(.88,.30+.65*smoothstep(.38,.68,ropes),smoothstep(.04,.95,down));a*=smoothstep(0.,.09,u)*smoothstep(0.,.09,1.-u)*(layer>.5?.58:1.);
vec3 col=mix(vec3(.22,.43,.48),vec3(.88,.96,.97),smoothstep(.27,.73,ropes*.7+surge*.3+down*.18));
gl_FragColor=vec4(col,a);
#include <tonemapping_fragment>
#include <colorspace_fragment>
}`});const mesh=new T.Mesh(sheet(l),mat);mesh.renderOrder=3+l;scene.add(mesh);}
const N=1200,dropPos=new Float32Array(N*3),dropGeo=new T.BufferGeometry();dropGeo.setAttribute('position',new T.BufferAttribute(dropPos,3));const seeds=Array.from({length:N},()=>({phase:r(),x:(r()-.5)*3.4,vx:(r()-.5)*.5,vz:2.7+r()*1.2,vy:r()*.55})),spray=new T.Points(dropGeo,new T.PointsMaterial({color:0xbde5e5,size:.075,transparent:true,opacity:.52,depthWrite:false}));spray.frustumCulled=false;spray.renderOrder=5;scene.add(spray);
const SN=420,splashData=new Float32Array(SN*3),splashGeo=new T.BufferGeometry();splashGeo.setAttribute('position',new T.BufferAttribute(splashData,3));
const splashSeeds=Array.from({length:SN},()=>({phase:r(),a:r()*6.28,vy:1.4+r()*2.9,vh:.7+r()*2.,x:(r()-.5)*2.7,z:(r()-.5)*.5}));
const sprayMat=new T.ShaderMaterial({transparent:true,depthWrite:false,uniforms:{color:{value:new T.Color(0xcce5df)}},vertexShader:'void main(){vec4 p=modelViewMatrix*vec4(position,1.);gl_Position=projectionMatrix*p;gl_PointSize=clamp(95./max(1.,-p.z),2.,9.);}',fragmentShader:'uniform vec3 color;void main(){float a=1.-smoothstep(.08,.5,length(gl_PointCoord-.5));gl_FragColor=vec4(color,a*.30);}'});const splash=new T.Points(splashGeo,sprayMat);splash.frustumCulled=false;splash.renderOrder=6;scene.add(splash);
let previous=-1;const evidence=[];
function advance(n){
 if(!Number.isInteger(n)||n<previous||n>150)throw Error('Invalid waterfall clock');
 for(let i=previous+1;i<=n;i++){
  const t=i/30;let maxError=0,maxGeometryError=0,minY=Infinity,maxY=-Infinity,minSplashY=Infinity,maxSplashY=-Infinity,splashError=0;
  for(let j=0;j<N;j++){
   const s=seeds[j],dur=fallTime(dropH,s.vy),tt=((s.phase+t/dur)%1)*dur,p=dropAt({lip:[s.x,lip[1],lip[2]],height:dropH,vy:s.vy,vz:s.vz,vx:s.vx},tt);
   dropPos.set([p.x,p.y,p.z],j*3);
   minY=Math.min(minY,dropPos[j*3+1]);maxY=Math.max(maxY,dropPos[j*3+1]);maxError=Math.max(maxError,Math.abs(p.vy+s.vy+G*tt));
   maxGeometryError=Math.max(maxGeometryError,Math.abs(dropPos[j*3]-(s.x+s.vx*tt)),Math.abs(dropPos[j*3+1]-(lip[1]-s.vy*tt-.5*9.81*tt*tt)),Math.abs(dropPos[j*3+2]-(lip[2]+s.vz*tt)));
  }
  for(let j=0;j<SN;j++){const s=splashSeeds[j],dur=2*s.vy/G,tt=((s.phase+t/dur)%1)*dur;
   const x=s.x+Math.cos(s.a)*s.vh*tt,y=pool+s.vy*tt-.5*G*tt*tt,z=footZ+s.z+Math.sin(s.a)*s.vh*tt;
   splashData.set([x,y,z],j*3);minSplashY=Math.min(minSplashY,splashData[j*3+1]);maxSplashY=Math.max(maxSplashY,splashData[j*3+1]);splashError=Math.max(splashError,Math.abs(splashData[j*3+1]-(pool+s.vy*tt-.5*9.81*tt*tt)));
  }
  if(minY<pool-1e-6||maxY>lip[1]+1e-6||maxError>1e-7||maxGeometryError>2e-6||minSplashY<pool-1e-6||maxSplashY>pool+1||splashError>2e-6)throw Error('Falling or rebound drops failed gravity/geometry bounds');
  evidence.push({frame:i,minY,maxY,maxError,maxGeometryError,minSplashY,maxSplashY,splashError,fallTime:Tfall,impact:fallEnd.y,impactSpeed:-fallEnd.vy,samples:[...dropPos.slice(0,12),...splashData.slice(0,6)]});previous=i;
 }
 dropGeo.attributes.position.needsUpdate=true;splashGeo.attributes.position.needsUpdate=true;time.value=n/30;
}
const cameraViews=[[14,9,31,0,H*.48,0],[-14,7,26,0,H*.50,-.5],[0,4.3,26,0,H*.49,0],[12,15,40,0,H*.51,0]];
window.frame=(n,view=0)=>{advance(n);const v=cameraViews[view%4];camera.position.set(v[0]+Math.sin(n/150)*.7,v[1],v[2]-.5*n/150);camera.lookAt(v[3],v[4],v[5]);renderer.render(scene,camera);return {jpeg:renderer.domElement.toDataURL('image/jpeg',.95).split(',')[1],frame:n,seed,view,fallH:dropH,fallTime:Tfall,footZ,treeCount:treeMetrics.count,treeMetrics,modelPins,fallGroundClearance,fallGroundProbes,rimGap,poolDepth,rockEvidence,frontProbes,minFrontGap,triangles:renderer.info.render.triangles,evidence:evidence.at(-1)};};window.motionEvidence=()=>evidence;
window.previousWaterfallState=f=>{advance(f);return evidence.at(-1);};
window.setup=q=>{
 if(q.waterfall_route!=='mountain-fall-v1'||q.layout!==seed||q.scene!=='waterfall'||q.location!=='mountain'||q.light!=='day'||q.wet||q.parked||q.actor_profile||q.crowd_count||!Number.isInteger(q.waterfall_group))throw Error('Unsupported waterfall plan');
 return {actor:null,world:'mountain-fall-v1-'+seed+'-'+q.waterfall_group,seed,fallH:dropH,fallTime:Tfall,footZ,treeMetrics,modelPins,rockPins:Object.values(rockPins).map(v=>v[1]),fallGroundClearance,fallGroundProbes,rimGap,poolDepth,rockEvidence,frontProbes,minFrontGap};
};
window.drawFrame=(q,i,offset)=>{const meta=window.setup(q),res=window.frame(i+offset,({push:0,arc:1,pull:3})[q.camera]??0);return {...res,world:meta.world,actor:null,pos:{x:0,y:pool,z:footZ}};};
window.ready=true;
