/** Invented dune field (not geographically identified), using the public-domain
 * Glamis CPU dune math only. No game, DEM, imported vehicle or source audio.
 * The camera moves on a deterministic path above actual triangulated terrain.
 */
import * as T from 'three';
import {dune,detail} from './vendor/dunes-terrain/public/js/terrain-data.js';
export function seeded(seed){
 let x=seed>>>0;
 return()=>{x=(Math.imul(x,1664525)+1013904223)>>>0;return x/4294967296;};
}
export function makeDuneField(seed){
 if(!Number.isInteger(seed)||seed<0||seed>0xffffffff)throw Error('Invalid seed');
 const r=seeded(seed),ox=(r()-.5)*18000,oz=(r()-.5)*18000,angle=(r()-.5)*Math.PI*.8;
 const c=Math.cos(angle),s=Math.sin(angle);
 return {height(x,z){const u=c*x+s*z+ox,v=-s*x+c*z+oz;const near=2.25*dune(u,v).h+.60*detail(u,v).h+2.6*dune(u*.37+2200,v*.37-1700).h;
 // Original distant desert ridges, deliberately outside the camera path.
 const depth=-z,gate=Math.max(0,Math.min(1,(depth-230)/110));
 const ridge1=42*Math.exp(-(((depth-435)/86)**2))*(.62+.38*Math.cos((x+ox)*.016));
 const ridge2=69*Math.exp(-(((depth-610)/115)**2))*(.6+.4*Math.sin((x+oz)*.011));
 return near+gate*(ridge1+ridge2);},wind:[c*.94-s*.34,s*.94+c*.34],seed};
}
const renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true,powerPreference:'high-performance'});
renderer.setSize(innerWidth,innerHeight);renderer.setPixelRatio(1);renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.08;document.body.appendChild(renderer.domElement);
let scene,camera,field,mesh,dust,dustSeeds,ray,meta;
const textureLoader=new T.TextureLoader();const maps={};
for(const name of ['aerial_beach_01_diff','aerial_beach_01_nor_gl','aerial_beach_01_rough','sand_03_nor_gl']){
 const t=await textureLoader.loadAsync('./assets/dune/'+name+'_1k.jpg');
 t.wrapS=t.wrapT=T.RepeatWrapping;t.anisotropy=4;if(name.endsWith('_diff'))t.colorSpace=T.SRGBColorSpace;
 maps[name]=t;
}
maps.sand_03_nor_gl.repeat.set(15,15);
window.setup=input=>{
 const seed=typeof input==='number'?input:input.layout;
 if(scene){scene.traverse(o=>{o.geometry?.dispose();if(o.material)o.material.dispose?.();});}
 field=makeDuneField(seed);scene=new T.Scene();scene.background=new T.Color(0xd1b79c);scene.fog=new T.FogExp2(0xc6ab92,.00165);
 camera=new T.PerspectiveCamera(50,innerWidth/innerHeight,.08,2000);
 scene.add(new T.HemisphereLight(0xc4d9ef,0xa1846a,2.05));
 const sun=new T.DirectionalLight(0xffd0a0,3.4);sun.position.set(-190,105,-30);sun.target.position.set(0,0,0);scene.add(sun,sun.target);
 // Ground geometry is the same surface sampled by the camera clearance test.
 const geo=new T.PlaneGeometry(1400,1400,440,440).rotateX(-Math.PI/2),p=geo.attributes.position,uv=geo.attributes.uv,colors=[];
 let min=Infinity,max=-Infinity;
 for(let i=0;i<p.count;i++){const x=p.getX(i),z=p.getZ(i),y=field.height(x,z);p.setY(i,y);uv.setXY(i,x/30,z/30);min=Math.min(min,y);max=Math.max(max,y);
  const shade=.93+.07*Math.sin((x+z)*.013);colors.push(shade,shade*.98,shade*.95);
 }
 geo.setAttribute('color',new T.Float32BufferAttribute(colors,3));geo.computeVertexNormals();geo.computeBoundingSphere();
 const material=new T.MeshStandardMaterial({color:0xffd9b0,vertexColors:true,map:maps.aerial_beach_01_diff,normalMap:maps.aerial_beach_01_nor_gl,normalScale:new T.Vector2(.82,.82),roughnessMap:maps.aerial_beach_01_rough,roughness:1,metalness:0});
 // Blend the fine CC0 2 m sand normal with the 30 m macro ripples.
 material.onBeforeCompile=shader=>{shader.uniforms.nexusMicro={value:maps.sand_03_nor_gl};shader.fragmentShader=shader.fragmentShader.replace('#include <common>','#include <common>\nuniform sampler2D nexusMicro;').replace('#include <normal_fragment_maps>',`#include <normal_fragment_maps>
 #ifdef USE_NORMALMAP
  vec3 grain=texture2D(nexusMicro,vNormalMapUv*15.0).xyz*2.0-1.0;
  normal=normalize(normal+0.065*(grain.x*vec3(1.,0.,0.)+grain.y*vec3(0.,1.,0.)));
 #endif`);};
 material.customProgramCacheKey=()=> 'nexus-dune-pbr-v1';
 mesh=new T.Mesh(geo,material);scene.add(mesh);
 const sky=new T.Mesh(new T.SphereGeometry(1700,32,16),new T.ShaderMaterial({side:T.BackSide,depthWrite:false,fog:false,uniforms:{horizon:{value:new T.Color(0xe7c6a3)},zenith:{value:new T.Color(0x6f9ebf)}},vertexShader:'varying vec3 v;void main(){v=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:`varying vec3 v;uniform vec3 horizon,zenith;
 float hash(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
 float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+1.),f.x),f.y);}
 void main(){vec3 d=normalize(v);float y=max(0.,d.y);vec3 c=mix(horizon,zenith,smoothstep(0.,.58,y));float light=pow(max(0.,dot(d,normalize(vec3(-.87,.48,-.14)))),18.);c+=vec3(.22,.12,.04)*light;
 vec2 p=d.xz/(y+.19)*2.6;float f=.54*n(p)+.27*n(p*2.1)+.13*n(p*4.3)+.06*n(p*8.7);float clouds=smoothstep(.57,.75,f)*smoothstep(.025,.23,y);c=mix(c,vec3(.88,.82,.73),clouds*.78);
 gl_FragColor=vec4(c,1.);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}`}));
 scene.add(sky);
 const r=seeded(seed^0x91432);dustSeeds=Array.from({length:420},()=>[(r()-.5)*100,(r()-.5)*100,.18+r()*.86,r()*6.28]);
 const dustGeo=new T.BufferGeometry();dustGeo.setAttribute('position',new T.Float32BufferAttribute(new Float32Array(dustSeeds.length*3),3));dust=new T.Points(dustGeo,new T.PointsMaterial({color:0xf5e5c3,size:.15,transparent:true,opacity:.17,depthWrite:false}));dust.frustumCulled=false;scene.add(dust);
 scene.updateMatrixWorld(true);ray=new T.Raycaster(new T.Vector3(),new T.Vector3(0,-1,0));
 meta={actor:null,duneSeed:seed,seed,vertices:p.count,triangles:geo.index.count/3,heightSpan:max-min,wind:field.wind,world:'invented-dune:'+seed};return meta;
};
window.frame=i=>{
 if(!field||!Number.isInteger(i)||i<0||i>9000)throw Error('Bad frame');
 const t=i/30,x=-10+2.7*t,z=24-3.25*t,y=field.height(x,z)+24;
 camera.position.set(x,y,z);camera.lookAt(x+28+3*t,field.height(x+28+3*t,z-160)+3.0,z-160);
 const a=dust.geometry.attributes.position;const wrap=x=>((x+50)%100+100)%100-50;
 for(let n=0;n<dustSeeds.length;n++){const [bx,bz,h,phase]=dustSeeds[n],xx=x+wrap(bx+field.wind[0]*3.8*t),zz=z+wrap(bz+field.wind[1]*3.8*t);a.setXYZ(n,xx,field.height(xx,zz)+h+.12*Math.sin(t+phase),zz);}
 a.needsUpdate=true;
 ray.ray.origin.copy(camera.position);const hit=ray.intersectObject(mesh,false)[0];if(!hit||hit.distance<2)throw Error('Camera intersects actual dune surface');
 renderer.render(scene,camera);
 return {...meta,frame:i,time:t,position:camera.position.toArray(),clearance:hit.distance,dustCount:dustSeeds.length,jpeg:renderer.domElement.toDataURL('image/jpeg',.95).split(',')[1]};
};
window.drawFrame=(q,i,offset)=>{if(!q||q.dune_illustration!==true||q.location!=='desert'||q.scene!=='desert'||q.light!=='twilight'||q.wet||q.actor_profile||q.crowd_count||q.layout!==meta.seed||!Number.isInteger(i)||i<0||i>=q.frames||!Number.isInteger(offset)||offset<0)throw Error('Unsupported dune shot');const r=window.frame(offset+i);return {...r,pos:{x:r.position[0],y:r.position[1],z:r.position[2]}};};
window.ready=true;
