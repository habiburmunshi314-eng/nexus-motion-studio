import * as T from 'three';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
import {Bins} from './vendor/fjord-flight/src/plane/geom.js';
import {buildFuselage} from './vendor/fjord-flight/src/plane/fuselage.js';
import {buildWings} from './vendor/fjord-flight/src/plane/wings.js';
import {buildFloats} from './vendor/fjord-flight/src/plane/floats.js';
import {buildPropeller} from './vendor/fjord-flight/src/plane/prop.js';
import {createFjord} from './vendor/fjord-flight/src/fjord/path.js';
import {createSurface} from './vendor/fjord-flight/src/fjord/surface.js';
import {createFlight} from './vendor/fjord-flight/src/flight.js';
import {createSeaplaneFilm} from './seaplane.mjs';
const renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});renderer.setSize(innerWidth,innerHeight);renderer.setPixelRatio(1);renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.1;document.body.appendChild(renderer.domElement);
const scene=new T.Scene(),camera=new T.PerspectiveCamera(48,innerWidth/innerHeight,.1,9000);scene.background=new T.Color(0x9bbbd0);scene.fog=new T.FogExp2(0xa3bac6,.00053);
const pmrem=new T.PMREMGenerator(renderer);scene.environment=pmrem.fromScene(new RoomEnvironment(),.04).texture;scene.environmentIntensity=.55;scene.add(new T.HemisphereLight(0xc4ddff,0x53614b,2.15));const sun=new T.DirectionalLight(0xffe2b5,3.6);sun.position.set(-60,90,80);scene.add(sun);
const a=createSeaplaneFilm({T,source:{Bins,buildFuselage,buildWings,buildFloats,buildPropeller,createFjord,createSurface,createFlight},seed:7,startZ:150});scene.add(a.group);
const clock={value:0};
const waterMat=new T.ShaderMaterial({uniforms:{time:clock,sun:{value:new T.Vector3(-.55,.7,.42).normalize()}},vertexShader:`varying vec3 w;uniform float time;void main(){vec3 p=position;p.y+=.13*sin(p.x*.12+time*1.7)+.09*cos(p.z*.18-time*1.3);vec4 wp=modelMatrix*vec4(p,1.0);w=wp.xyz;gl_Position=projectionMatrix*viewMatrix*wp;}`,fragmentShader:`varying vec3 w;uniform float time;uniform vec3 sun;
float a(vec2 x){return sin(x.x*1.7+x.y*.78+time*1.9)+.5*sin(x.x*.71-x.y*1.22-time*1.1)+.28*sin(x.x*2.5+x.y*3.3+time*2.4);}
void main(){vec2 p=w.xz;float h=a(p),dx=a(p+vec2(.17,0.))-h,dz=a(p+vec2(0.,.17))-h;vec3 n=normalize(vec3(-dx*.06,1.,-dz*.06));vec3 v=normalize(cameraPosition-w);float F=pow(1.-max(dot(n,v),0.),4.);float sp=pow(max(dot(normalize(reflect(-sun,n)),v),0.),110.);float ripple=.019*sin(p.x*.14+p.y*.22+time*.7)+.012*cos(p.x*.37-p.y*.28-time);vec3 c=mix(vec3(.055,.17,.19)+ripple,vec3(.32,.43,.51),F)+vec3(.9,.75,.49)*sp*.65;gl_FragColor=vec4(c,1.);
#include <tonemapping_fragment>
#include <colorspace_fragment>
}`});
const water=new T.Mesh(new T.PlaneGeometry(3800,5200,100,150).rotateX(-Math.PI/2),waterMat);water.position.set(0,-.15,2200);scene.add(water);
const sky=new T.Mesh(new T.SphereGeometry(6500,32,16),new T.ShaderMaterial({side:T.BackSide,depthWrite:false,vertexShader:`varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,fragmentShader:`varying vec3 d;float hash(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+1.),f.x),f.y);}void main(){vec3 v=normalize(d);float y=max(v.y,0.);vec3 c=mix(vec3(.66,.75,.80),vec3(.20,.40,.64),pow(y,.65));vec2 p=v.xz/(y+.24)*3.;float f=.55*n(p)+.25*n(p*2.03)+.13*n(p*4.1)+.07*n(p*8.3);c=mix(c,vec3(.92,.89,.83),smoothstep(.56,.73,f)*smoothstep(.04,.24,y));gl_FragColor=vec4(c,1.);
#include <tonemapping_fragment>
#include <colorspace_fragment>
}`}));scene.add(sky);
const rowCount=81,zCount=130,loader=new T.TextureLoader();
const grass=new T.Color(0x6c8353),stone=new T.Color(0x777b73),snow=new T.Color(0xd5e0e4);
for(const side of [-1,1]){
 const v=[],uv=[],col=[],idx=[],samples={off:new Float64Array(rowCount),h:new Float64Array(rowCount),relief:new Float64Array(rowCount),seg:new Float64Array(rowCount)};
 for(let i=0;i<zCount;i++){const z=-380+i*38,pr=a.surface.profile(side,z);a.surface.sample(pr,rowCount,samples);
  for(let j=0;j<rowCount;j++){const off=samples.off[j],hh=samples.h[j],y=hh+6*Math.sin(z*.07+j*.9)*Math.min(1,Math.max(0,hh)/60),x=pr.shore+side*off;v.push(x,y,z);uv.push(x/35,z/35);let f=T.MathUtils.smoothstep(samples.relief[j],.2,.9);const c=grass.clone().lerp(stone,f).lerp(snow,T.MathUtils.smoothstep(hh,650,900));col.push(c.r,c.g,c.b);}
  if(i>0)for(let j=0;j<rowCount-1;j++){const k=(i-1)*rowCount+j;if(side>0)idx.push(k,k+rowCount,k+1,k+1,k+rowCount,k+rowCount+1);else idx.push(k,k+1,k+rowCount,k+1,k+rowCount+1,k+rowCount);}
 }
 const geo=new T.BufferGeometry();geo.setAttribute('position',new T.Float32BufferAttribute(v,3));geo.setAttribute('uv',new T.Float32BufferAttribute(uv,2));geo.setAttribute('color',new T.Float32BufferAttribute(col,3));geo.setIndex(idx);geo.computeVertexNormals();const tex=await loader.loadAsync('./assets/aerial_grass_rock_Diffuse.jpg');tex.colorSpace=T.SRGBColorSpace;tex.wrapS=tex.wrapT=T.RepeatWrapping;
 const norm=await loader.loadAsync('./assets/aerial_grass_rock_nor_gl.jpg');norm.wrapS=norm.wrapT=T.RepeatWrapping;
 scene.add(new T.Mesh(geo,new T.MeshStandardMaterial({vertexColors:true,map:tex,normalMap:norm,roughness:.93,side:T.DoubleSide})));
}
window.frame=(i,view=0)=>{const s=a.frame(i),[x,y,z]=s.position;const offsets=[[9,-7,-39],[39,-5,-13],[-14,-6,37]];const o=offsets[view]??offsets[0];camera.position.set(x+o[0],y+o[1],z+o[2]);camera.lookAt(x,y+1,z);sky.position.copy(camera.position);clock.value=i/30;renderer.render(scene,camera);return {...s,controlRotations:Object.fromEntries(Object.entries(a.controls).map(([k,v])=>[k,v.m.quaternion.toArray()])),triangles:renderer.info.render.triangles,image:renderer.domElement.toDataURL('image/jpeg',.96).split(',')[1]};};
window.ready=true;
