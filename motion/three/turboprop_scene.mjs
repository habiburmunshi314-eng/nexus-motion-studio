import * as T from 'three';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {KTX2Loader} from 'three/addons/loaders/KTX2Loader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {createCivilianTurboprop,AIRCRAFT_VERSION} from './civilian_turboprop.mjs';
const seed=Number(new URLSearchParams(location.search).get('seed')||8);
if(!Number.isInteger(seed)||seed<0||seed>0xffffffff)throw Error('Invalid seed');
const base=window.TURBOPROP_BASE??'./assets/';
const basis=window.TURBOPROP_BASIS??'./vendor/node_modules/three/examples/jsm/libs/basis/';
const textureBase=window.TURBOPROP_TEXTURES??'./assets/';
const renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true,powerPreference:'high-performance'});
renderer.setSize(innerWidth,innerHeight);renderer.setPixelRatio(1);renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=.86;document.body.appendChild(renderer.domElement);
const scene=new T.Scene();
const camera=new T.PerspectiveCamera(49,innerWidth/innerHeight,.15,70000);
scene.background=new T.Color(0x92acc9);scene.fog=new T.FogExp2(0xa7bac8,.000056);
scene.add(new T.HemisphereLight(0xc6e5ff,0x766959,1.52));
const sun=new T.DirectionalLight(0xffe9cb,3.0);sun.position.set(-50,80,100);scene.add(sun);
const pmrem=new T.PMREMGenerator(renderer);scene.environment=pmrem.fromScene(new RoomEnvironment(),.05).texture;scene.environmentIntensity=.6;
const ktx=new KTX2Loader().setTranscoderPath(basis).detectSupport(renderer),loader=new GLTFLoader().setKTX2Loader(ktx).setMeshoptDecoder(MeshoptDecoder);await MeshoptDecoder.ready;
const aircraft=await createCivilianTurboprop({T,loader,seed,url:base+'regional-turboprop.glb'});
scene.add(aircraft.root);
const sky=new T.Mesh(new T.SphereGeometry(55000,48,24),new T.ShaderMaterial({side:T.BackSide,depthWrite:false,vertexShader:`
 varying vec3 direction;void main(){direction=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,fragmentShader:`
 varying vec3 direction;
 float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
 float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
 float f(vec2 p){float a=0.,b=.52;for(int i=0;i<5;i++){a+=b*n(p);p=p*2.03+vec2(.7,1.3);b*=.48;}return a;}
 void main(){vec3 d=normalize(direction);float y=max(d.y,0.);vec3 sky=mix(vec3(.64,.76,.84),vec3(.18,.43,.72),pow(y,.63));vec2 p=d.xz/(y+.22)*2.5;float clouds=smoothstep(.53,.76,f(p))*smoothstep(.025,.24,y);sky=mix(sky,vec3(.98,.96,.91),clouds*.85);float sun=max(dot(d,normalize(vec3(-.55,.68,.45))),0.);sky+=vec3(.25,.2,.14)*pow(sun,18.);gl_FragColor=vec4(sky,1.);
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
 }`}));
sky.frustumCulled=false;scene.add(sky);
let phase=seed%1024*.007;
const fract=x=>x-Math.floor(x);
const hash=(x,z)=>fract(Math.sin(x*127.1+z*311.7+phase*17.2)*43758.5453);
const mix=(a,b,t)=>a+(b-a)*t;
function noise(x,z){const i=Math.floor(x),j=Math.floor(z),u=fract(x),v=fract(z),s=u*u*(3-2*u),t=v*v*(3-2*v);return mix(mix(hash(i,j),hash(i+1,j),s),mix(hash(i,j+1),hash(i+1,j+1),s),t);}
function fbm(x,z){let f=0,a=.54;for(let i=0;i<5;i++){f+=a*noise(x,z);x=x*2.01+2.8;z=z*2.07-1.5;a*=.49;}return f;}
function height(x,z){
 const coast=5400+1800*Math.sin(z*.00026+phase)+1100*Math.sin(z*.00060+1.8*phase);
 const land=coast-x;
 if(land<0)return Math.max(-300,land*.17-5);
 const s=T.MathUtils.smoothstep(land,0,2600),f=fbm(x*.00027,z*.00030);
 const ridge=1-Math.abs(2*noise(x*.00012,z*.00015)-1),hill=fbm(x*.00065+35,z*.00065-19);
 return 10+s*(80+1560*Math.pow(f*.60+ridge*.40,2.3)+370*hill);
}
const terrainGeo=new T.PlaneGeometry(44000,64000,164,192).rotateX(-Math.PI/2);const pp=terrainGeo.attributes.position;
const cols=new Float32Array(pp.count*3),uv=terrainGeo.attributes.uv;
const g=new T.Color(0x50704d),lightGrass=new T.Color(0x9ea67c),stone=new T.Color(0x86887f),sand=new T.Color(0xab9b75),c=new T.Color();
let high=-Infinity;
for(let i=0;i<pp.count;i++){let x=pp.getX(i),z=pp.getZ(i),y=height(x,z);pp.setY(i,y);high=Math.max(high,y);
 const hue=fbm(x*.00095,z*.0009);c.copy(g).lerp(lightGrass,hue*.8).lerp(stone,T.MathUtils.smoothstep(y,650,1120)*.68);
 if(y<40)c.lerp(sand,1-T.MathUtils.smoothstep(y,0,40));
 cols.set([c.r,c.g,c.b],i*3);uv.setXY(i,x/2150,z/2150);
}
terrainGeo.setAttribute('color',new T.BufferAttribute(cols,3));terrainGeo.computeVertexNormals();
const texloader=new T.TextureLoader(),terrainTex=await texloader.loadAsync(textureBase+'aerial_grass_rock_Diffuse.jpg');terrainTex.colorSpace=T.SRGBColorSpace;terrainTex.wrapS=terrainTex.wrapT=T.RepeatWrapping;terrainTex.anisotropy=Math.min(renderer.capabilities.getMaxAnisotropy(),4);
const ground=new T.Mesh(terrainGeo,new T.MeshStandardMaterial({vertexColors:true,map:terrainTex,roughness:1}));scene.add(ground);
const clock={value:0};
const water=new T.Mesh(new T.PlaneGeometry(64000,76000).rotateX(-Math.PI/2),new T.ShaderMaterial({uniforms:{clock},vertexShader:`varying vec3 p;void main(){p=(modelMatrix*vec4(position,1.)).xyz;gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`,fragmentShader:`
 varying vec3 p;uniform float clock;
 void main(){float r=sin(p.x*.012+p.z*.02+clock*.6)*.018+cos(p.x*.041-p.z*.025-clock*.8)*.013;vec3 v=normalize(cameraPosition-p);float f=pow(1.-max(v.y,0.),3.);vec3 color=mix(vec3(.033,.18,.25)+r,vec3(.45,.62,.70),f);float far=1.-exp(-pow(length(p-cameraPosition)*.000065,2.));color=mix(color,vec3(.63,.72,.8),far);gl_FragColor=vec4(color,1.);
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
 }`}));
water.position.y=-4;scene.add(water);
const cloudPlane=new T.Mesh(new T.PlaneGeometry(54000,54000).rotateX(-Math.PI/2),new T.ShaderMaterial({uniforms:{clock,seed:{value:phase}},side:T.DoubleSide,transparent:true,depthWrite:false,vertexShader:`varying vec3 p;void main(){p=(modelMatrix*vec4(position,1.)).xyz;gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`,fragmentShader:`
 varying vec3 p;uniform float clock;uniform float seed;
 float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
 float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
 float f(vec2 p){float a=0.,b=.54;for(int i=0;i<5;i++){a+=b*n(p);p=p*2.03+vec2(.7,1.3);b*=.48;}return a;}
 void main(){float q=f(p.xz*.00045+vec2(seed,clock*.006));float alpha=smoothstep(.57,.76,q)*.64;vec3 col=mix(vec3(.67,.75,.79),vec3(1.,.98,.94),smoothstep(.55,.76,q));float dist=length(p-cameraPosition);alpha*=1.-smoothstep(17000.,33000.,dist);gl_FragColor=vec4(col,alpha);
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
 }`}));
cloudPlane.position.y=1115;cloudPlane.renderOrder=1;scene.add(cloudPlane);
const offsets=[[23,9,65],[-58,9,32],[20,11,-67],[-21,-5,66],[48,18,-46]];
function frame(i,view=0) {
 const st=aircraft.frame(i),target=aircraft.root.position.clone();target.y+=3.6;
 const angle=st.yaw,offset=new T.Vector3(...offsets[view%offsets.length]).applyAxisAngle(new T.Vector3(0,1,0),angle);
 camera.position.copy(target).add(offset);camera.lookAt(target);sky.position.copy(camera.position);clock.value=i/30;renderer.render(scene,camera);
 const ray=new T.Raycaster(new T.Vector3(st.x,st.y,st.z),new T.Vector3(0,-1,0));const groundHit=ray.intersectObject(ground,false)[0];const sceneClearance=groundHit?groundHit.distance:st.y-height(st.x,st.z);
 return {...st,view,worldClearance:sceneClearance,actualGroundRay:!!groundHit,terrainMax:high,cameraClearance:camera.position.y-height(camera.position.x,camera.position.z),renderTriangles:renderer.info.render.triangles,terrainSeed:seed,image:renderer.domElement.toDataURL('image/jpeg',.94).split(',')[1]};
}
window.frame=frame;
window.setup=q=>{
 if(q.scene!=='plane'||q.civilian_aircraft!=='regional-turboprop-v1'||q.location!=='mountain'||q.light!=='day'||q.action!=='default'||!['push','arc','pull'].includes(q.camera)||q.actor_profile||q.crowd_count!==0||q.wet||q.parked||q.layout!==seed||!Number.isInteger(q.aircraft_group)||q.aircraft_group<0||!Number.isInteger(q.frames)||q.frames<1||q.frames>151)throw Error('Unsupported generic civilian airborne route');
 return {actor:null,world:'regional-turboprop-v1-'+seed+'-'+q.aircraft_group,seed,sha:aircraft.sha,triangles:aircraft.triangleCount,aircraftVersion:AIRCRAFT_VERSION};
};
window.drawFrame=(q,i,offset)=>{const meta=window.setup(q),n=i+offset,res=frame(n,({push:0,arc:1,pull:2})[q.camera]??0);const {image,...row}=res;return {...row,jpeg:image,world:meta.world,actor:null,pos:{x:res.x,y:res.y,z:res.z},stepEvidence:aircraft.actualRows.slice(n===0?0:n*2-1,n*2+1)};};
window.previousAircraftState=n=>aircraft.frame(n);
window.motionEvidence=()=>aircraft.actualRows;
window.ready=true;
