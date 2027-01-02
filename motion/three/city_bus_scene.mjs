import * as T from 'three';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {KTX2Loader} from 'three/addons/loaders/KTX2Loader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {createCivilianCityBus,loadPinnedModel,BUS_PINS,CITY_BUS_VERSION} from './civilian_city_bus.mjs';
import {roadConfig,atAngle,profileHeight,roadLateral} from './bus_motion.mjs';
const {roadMaterial}=await import(window.BUS_ROAD_MODULE??'./road_surface.mjs');
const seed=Number(new URLSearchParams(location.search).get('seed')||671492);
const cfg=roadConfig(seed);
const base=window.BUS_BASE??'./assets/city-bus/',basis=window.BUS_BASIS??'./vendor/node_modules/three/examples/jsm/libs/basis/';
const renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true,powerPreference:'high-performance'});renderer.setSize(innerWidth,innerHeight);renderer.setPixelRatio(1);renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.04;renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFShadowMap;document.body.appendChild(renderer.domElement);
const scene=new T.Scene(),camera=new T.PerspectiveCamera(48,innerWidth/innerHeight,.1,460);
scene.background=new T.Color(0xb6cee1);scene.fog=new T.FogExp2(0xb6c8d9,.005);
scene.add(new T.HemisphereLight(0xe0eeff,0x77715e,2.1));
const sun=new T.DirectionalLight(0xffe6c5,3.45);sun.castShadow=true;sun.shadow.mapSize.set(1024,1024);Object.assign(sun.shadow.camera,{left:-18,right:18,top:18,bottom:-18,near:1,far:90});sun.shadow.normalBias=.018;scene.add(sun,sun.target);
const pmrem=new T.PMREMGenerator(renderer);scene.environment=pmrem.fromScene(new RoomEnvironment(),.06).texture;scene.environmentIntensity=.56;
const ktx=new KTX2Loader().setTranscoderPath(basis).detectSupport(renderer),loader=new GLTFLoader().setKTX2Loader(ktx).setMeshoptDecoder(MeshoptDecoder);await MeshoptDecoder.ready;
const roadRows=280,start=-1.3,end=1.8;
function strip(left,right,lift,mat){
 const pos=[],uv=[],coords=[],idx=[];
 for(let i=0;i<=roadRows;i++){const th=start+(end-start)*i/roadRows;
 for(let j=0;j<=1;j++){const l=j?right:left,p=atAngle(th,l,cfg);pos.push(p.x,profileHeight(th,cfg)+lift,p.z);uv.push(j,th*cfg.turnR/4);coords.push(l,th*cfg.turnR);}
 if(i>0){const k=(i-1)*2;idx.push(k,k+2,k+1,k+1,k+2,k+3);}
 }
 // Lateral grows toward +X, along grows toward +Z at theta 0, index gives upward facing normal.
 const geo=new T.BufferGeometry();geo.setAttribute('position',new T.Float32BufferAttribute(pos,3));geo.setAttribute('uv',new T.Float32BufferAttribute(uv,2));geo.setAttribute('roadCoord',new T.Float32BufferAttribute(coords,2));geo.setIndex(idx);geo.computeVertexNormals();
 const mesh=new T.Mesh(geo,mat);mesh.receiveShadow=true;scene.add(mesh);return mesh;
}
const road=strip(-cfg.width/2,cfg.width/2,0,roadMaterial(T,cfg.width,true));
function texture(kind){
 const canvas=document.createElement('canvas');canvas.width=canvas.height=384;const c=canvas.getContext('2d');c.fillStyle=kind==='walk'?'#a0a29e':'#728454';c.fillRect(0,0,384,384);
 for(let i=0;i<7600;i++){const x=(Math.sin(i*97.1)*43158.9%1+1)%1*384,y=(Math.cos(i*45.7)*21131.4%1+1)%1*384;c.fillStyle=i%2?'#22222210':'#eeeeee18';c.fillRect(x,y,i%3+1,i%4+1);}
 if(kind==='walk'){c.strokeStyle='#72756f77';c.lineWidth=1.3;for(let x=0;x<384;x+=48){c.beginPath();c.moveTo(x,0);c.lineTo(x,384);c.stroke();}for(let y=0;y<384;y+=48){c.beginPath();c.moveTo(0,y);c.lineTo(384,y);c.stroke();}}
 const t=new T.CanvasTexture(canvas);t.colorSpace=T.SRGBColorSpace;t.wrapS=t.wrapT=T.RepeatWrapping;t.anisotropy=2;return t;
}
const walkMat=new T.MeshStandardMaterial({map:texture('walk'),roughness:.98,color:0xb9b6b0});
const vergeMat=new T.MeshStandardMaterial({map:texture('grass'),roughness:1,color:0x98a884});
const curbMat=new T.MeshStandardMaterial({color:0xb6b6ad,roughness:.95});
for(const sign of [-1,1]){
 const one=(x,y)=>sign<0?[-y,-x]:[x,y];
 strip(...one(cfg.width/2+0.13,cfg.width/2+2.65),.135,walkMat);
 strip(...one(cfg.width/2,cfg.width/2+.13),.14,curbMat);
 // Actual curb face along edge, avoids floating sidewalk.
 const p=[],ind=[];for(let i=0;i<=roadRows;i++){const th=start+(end-start)*i/roadRows,t=atAngle(th,sign*(cfg.width/2+.015),cfg),h=profileHeight(th,cfg);p.push(t.x,h-.005,t.z,t.x,h+.14,t.z);if(i){const k=2*(i-1);ind.push(k,k+1,k+2,k+1,k+3,k+2);}}
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setIndex(ind);g.computeVertexNormals();scene.add(new T.Mesh(g,new T.MeshStandardMaterial({color:0xc5c3b9,roughness:.95,side:T.DoubleSide})));
 strip(...one(cfg.width/2+2.65,cfg.width/2+6.9),.025,vergeMat);
}
const ground=new T.Mesh(new T.PlaneGeometry(350,350).rotateX(-Math.PI/2),new T.MeshStandardMaterial({color:0x809263,map:texture('grass'),roughness:1}));ground.position.set(cfg.turnR*.15,-.02,25);ground.receiveShadow=true;scene.add(ground);
const models={};for(const name of Object.keys(BUS_PINS).filter(n=>n!=='non-step-city-bus')){
 models[name]=await loadPinnedModel({T,loader,name,url:base+name+'.glb'});
}
const provenance={};for(const [name,m] of Object.entries(models))provenance[name]={sha:m.sha,triangles:m.triangles};
const bus=await createCivilianCityBus({T,loader,url:base+'non-step-city-bus.glb',scene,road,seed});ktx.dispose();
provenance['non-step-city-bus']={sha:bus.sha,triangles:bus.triangles};
const buildingBounds={};for(const name of ['apartment-block','corner-shop-block']){const m=models[name].source;m.updateMatrixWorld(true);buildingBounds[name]=new T.Box3().setFromObject(m,true);}
let buildings=0,lamps=0,trees=0,shelters=0;
function cloneAt(name,theta,lat,yaw,groundY,scale=1){
 const o=models[name].source.clone(true),p=atAngle(theta,lat,cfg);o.position.set(p.x,groundY,p.z);o.rotation.y=yaw;o.scale.setScalar(scale);o.traverse(m=>{if(m.isMesh){m.receiveShadow=true;m.castShadow=name!=='city-street-lamp';}});scene.add(o);return o;
}
// Actual model dimensions and frontage determine placement, no overlapping boxes.
for(const sign of [-1,1]){
 let s=-64,idx=0;while(s<100){
  const name=(idx+((seed>>>3)%2)+ (sign>0?1:0))%2?'corner-shop-block':'apartment-block',b=buildingBounds[name],w=b.max.x-b.min.x,d=b.max.z-b.min.z;
  const th=(s+w/2)/(cfg.turnR+cfg.laneOffset-sign*12),yaw=th-sign*Math.PI/2;
  // source model front +Z faces the avenue. The frontmost wall sits 11.7 m from centerline.
  cloneAt(name,th,sign*(11.7+b.max.z),yaw,.01);buildings++;
  s+=w+(name==='apartment-block'?5:4);idx++;
 }
 for(let s=-46;s<75;s+=16){const th=s/cfg.turnR,lat=sign*(cfg.width/2+1.05);cloneAt('city-street-lamp',th,lat,th-sign*Math.PI/2,profileHeight(th,cfg)+.135);lamps++;}
 for(let s=-42;s<82;s+=13){const th=(s+(sign>0?2:0))/cfg.turnR;cloneAt('european-beech',th,sign*(cfg.width/2+4.3),th+Math.sin(s*17+seed%17),.01,.61+.12*Math.sin(s+seed%13));trees++;}
}
// One aligned shelter in left-side kerb grass verge, doors/windows on valid sidewalk.
const sth=.36;cloneAt('glass-bus-shelter',sth,cfg.width/2+3.1,sth-Math.PI/2,profileHeight(sth,cfg)+.12);shelters++;
scene.updateMatrixWorld(true);
const sky=new T.Mesh(new T.SphereGeometry(400,32,16),new T.ShaderMaterial({side:T.BackSide,depthWrite:false,vertexShader:`varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,fragmentShader:`
 varying vec3 d;float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
 void main(){vec3 v=normalize(d);float y=max(v.y,0.);vec3 c=mix(vec3(.72,.81,.89),vec3(.22,.46,.73),pow(y,.65));vec2 p=v.xz/(y+.20)*2.6;float f=.55*n(p)+.26*n(p*2.1)+.13*n(p*4.2)+.06*n(p*8.);c=mix(c,vec3(.98,.96,.92),smoothstep(.57,.75,f)*smoothstep(.03,.27,y));gl_FragColor=vec4(c,1.);
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
 }`}));
scene.add(sky);
bus.source.traverse(o=>{if(o.isMesh){o.castShadow=true;o.receiveShadow=true;}});
const offsets=[[5.8,2.65,18],[-3.5,2.6,15],[3.4,.7,8.9],[-4.0,3.0,-16],[4.4,5.8,-14]];
function frame(n,view=0){
 const st=bus.frame(n),target=bus.root.position.clone();target.add(new T.Vector3(0,1.55,2.305).applyAxisAngle(new T.Vector3(0,1,0),st.theta));
 const o=new T.Vector3(...offsets[view%5]).applyAxisAngle(new T.Vector3(0,1,0),st.theta);camera.position.copy(target).add(o);camera.lookAt(target);sky.position.copy(camera.position);
 sun.position.copy(target).add(new T.Vector3(-19,32,21));sun.target.position.copy(target);sun.target.updateMatrixWorld(true);renderer.render(scene,camera);
 return {...st,view,world:'quiet-city-bus-v1-'+seed,actor:null,pos:{x:st.position[0],y:st.position[1],z:st.position[2]},modelProvenance:provenance,buildings,lamps,trees,shelters,triangles:renderer.info.render.triangles,image:renderer.domElement.toDataURL('image/jpeg',.94).split(',')[1]};
}
window.frame=frame;window.motionEvidence=()=>bus.actualRows;
window.setup=q=>{if(q.city_bus!=='non-step-city-bus-v1'||q.scene!=='truck'||q.location!=='city'||q.light!=='day'||q.action!=='default'||q.actor_profile||q.crowd_count!==0||q.wet||q.parked||q.layout!==seed||!Number.isInteger(q.bus_group)||q.bus_group<0||!Number.isInteger(q.frames)||q.frames<1||q.frames>151||!['push','arc','pull'].includes(q.camera))throw Error('Unsupported city bus route');return {actor:null,world:'quiet-city-bus-v1-'+seed+'-'+q.bus_group,seed,modelProvenance:provenance,sourceDimensions:bus.dimensions,sourceTriangles:bus.triangles,buildings,lamps,trees,shelters,version:CITY_BUS_VERSION};};
window.drawFrame=(q,i,offset)=>{const meta=window.setup(q),n=i+offset,r=frame(n,({push:0,arc:1,pull:3})[q.camera]);const {image,...row}=r;return {...row,jpeg:image,world:meta.world,stepEvidence:bus.actualRows.slice(n===0?0:2*n-1,2*n+1)};};
window.previousCityBusState=n=>bus.frame(n);
window.ready=true;
