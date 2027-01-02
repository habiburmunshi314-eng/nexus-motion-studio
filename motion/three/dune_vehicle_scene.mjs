/** Unoccupied civilian sandrail physics laboratory. Original model/dynamics
 * from pinned public-domain source; no game, driver, source sound or network.
 */
import * as T from 'three';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
import {dune,detail} from './vendor/dunes-terrain/public/js/terrain-data.js';
import {createTriangleGrid} from './dune_vehicle_grid.mjs';
import {SandrailPhysics} from './vendor/dunes-terrain/public/js/vehicle-physics.js';
import {SandrailModel} from './vendor/dunes-terrain/public/js/sandrail-model.js';
const renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true,powerPreference:'high-performance'});renderer.setSize(innerWidth,innerHeight);renderer.setPixelRatio(1);renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=.90;renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap;document.body.appendChild(renderer.domElement);
const scene=new T.Scene();scene.background=new T.Color(0xd7c4b0);scene.fog=new T.FogExp2(0xd1b9a0,.00125);
const camera=new T.PerspectiveCamera(49,innerWidth/innerHeight,.06,2000);
const pmrem=new T.PMREMGenerator(renderer);scene.environment=pmrem.fromScene(new RoomEnvironment(),.06).texture;scene.environmentIntensity=.8;
scene.add(new T.HemisphereLight(0xb2c8e0,0xa1846a,1.35));
const sun=new T.DirectionalLight(0xffd1a0,3.5);sun.castShadow=true;sun.shadow.mapSize.set(1024,1024);Object.assign(sun.shadow.camera,{left:-14,right:14,top:14,bottom:-14,near:1,far:60});sun.shadow.normalBias=.018;scene.add(sun,sun.target);
const load=new T.TextureLoader(),textures={};
for(const n of ['aerial_beach_01_diff','sand_03_nor_gl','aerial_beach_01_rough']){let t=await load.loadAsync('./assets/dune/'+n+'_1k.jpg');t.wrapS=t.wrapT=T.RepeatWrapping;t.anisotropy=4;if(n.endsWith('_diff'))t.colorSpace=T.SRGBColorSpace;if(n==='sand_03_nor_gl')t.repeat.set(15,15);textures[n]=t;}
const groundMat=new T.MeshStandardMaterial({color:0xe9bd8a,map:textures.aerial_beach_01_diff,normalMap:textures.sand_03_nor_gl,roughnessMap:textures.aerial_beach_01_rough,roughness:1,metalness:0});
const axis=[];for(let x=-700;x<-45;x+=5)axis.push(x);for(let x=-45;x<=45;x+=.5)axis.push(x);for(let x=50;x<=700;x+=5)axis.push(x);
function h(x,z){const u=x*.97+z*.24+3400,v=-x*.24+z*.97-1220,depth=Math.hypot(x,z);const theta=Math.atan2(z,x);const duneY=1.45*dune(u,v).h+.4*detail(u,v).h+1.7*dune(u*.37+2200,v*.37-1700).h;const gate=Math.max(0,Math.min(1,(depth-130)/100));return duneY+gate*(58*Math.exp(-(((depth-(260+38*Math.sin(theta*3)))/66)**2))*(.68+.32*Math.cos(theta*7))+80*Math.exp(-(((depth-(460+38*Math.cos(theta*5)))/90)**2))*(.76+.24*Math.sin(theta*6))+95*Math.exp(-(((depth-680)/105)**2))*(.8+.2*Math.cos(theta*3)));}
const terrain=createTriangleGrid(T,h,axis),mesh=new T.Mesh(terrain.geometry,groundMat);mesh.receiveShadow=true;scene.add(mesh);
const sky=new T.Mesh(new T.SphereGeometry(1700,32,16),new T.ShaderMaterial({side:T.BackSide,depthWrite:false,fog:false,uniforms:{lo:{value:new T.Color(0xd6b69a)},hi:{value:new T.Color(0x719abe)}},vertexShader:'varying vec3 v;void main(){v=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:`varying vec3 v;uniform vec3 lo,hi;void main(){vec3 d=normalize(v);vec3 c=mix(lo,hi,smoothstep(0.,.72,max(0.,d.y)));gl_FragColor=vec4(c,1.);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}`}));
scene.add(sky);
scene.updateMatrixWorld(true);
const ray=new T.Raycaster(new T.Vector3(),new T.Vector3(0,-1,0));let meshError=0;
for(const [x,z] of [[0,0],[-10.23,18.71],[1.3,-8.8],[28.1,12.2],[-45.1,20.3],[34.4,42.6]]){ray.ray.origin.set(x,150,z);const hit=ray.intersectObject(mesh,false)[0];if(!hit)throw Error('Missing exact terrain hit');meshError=Math.max(meshError,Math.abs(terrain.height(x,z)-hit.point.y));}
if(meshError>1e-5)throw Error('Physics mesh mismatch: '+meshError);
const physics=new SandrailPhysics(terrain);physics.leaveTracks=false;physics.autoTrans=false;physics.softness=.42;
const model=new SandrailModel({tint:0x486c5a});model.mats.flames.map=null;model.mats.flames.color.set(0x486c5a);model.mats.flames.needsUpdate=true;model.mats.seatRed.color.set(0x3d3330);model.mats.beadRed.color.set(0x4f4f4f);scene.add(model.root);
physics.reset(0,0,Math.PI);
physics.gear=0;physics.input.brake=1;for(let k=0;k<1500;k++)physics.step(.001);physics.input.brake=0;physics.gear=1;
let tick=0,last=-1,peakHull=0,lastGround=0;
const v3=new T.Vector3();
function wheelEvidence(){
 const r=[];
 for(let j=0;j<model.wheelRigs.length;j++){const rig=model.wheelRigs[j],w=physics.wheels[j];let min=Infinity,count=0;
  rig.spinHolder.traverse(o=>{if(!o.isMesh||o.material!==model.mats.rubber)return;const p=o.geometry.attributes.position;if(!p)return;for(let i=0;i<p.count;i+=3){v3.fromBufferAttribute(p,i).applyMatrix4(o.matrixWorld);const gap=v3.y-terrain.height(v3.x,v3.z);min=Math.min(min,gap);count++;}});
  if(!Number.isFinite(min)||count<8)throw Error('Missing tire mesh evidence');
  r.push({id:w.id,rotation:w.angle,steer:w.steer,suspension:w.comp,contact:w.onGround,sink:w.sink,actualMinGap:min,samples:count});
 }
 return r;
}
window.frame=(i,view=0)=>{
 if(!Number.isInteger(i)||i<last||i>180)throw Error('Invalid fixed output clock');
 const end=Math.floor(i*1000/30);
 for(;tick<end;tick++){
  const t=tick/1000;physics.input.throttle=t<3.0?.23:0;physics.input.brake=t>3.0?.25:0;physics.input.steer=t>1.0&&t<2.5?.12:0;physics.step(.001);
  peakHull=Math.max(peakHull,physics.hullContact);
  if(physics.wheels.some(w=>w.onGround))lastGround=tick;
  if(!Number.isFinite(physics.pos.lengthSq())||physics.hullContact>.15)throw Error('Vehicle physical stability failure');
 }
 last=i;
 const state=physics.getState();model.root.position.copy(physics.pos);model.root.quaternion.copy(physics.quat);model.update(state.w,physics.steerAngle);scene.updateMatrixWorld(true);
 const fwd=new T.Vector3(0,0,1).applyQuaternion(physics.quat).setY(0).normalize(),left=new T.Vector3(1,0,0).applyQuaternion(physics.quat).setY(0).normalize();
 const off=[[7.0,-10.5,4.0],[11.0,2.3,3.7],[-6.4,10.8,3.8]][view]??[5,-7,3];
 camera.position.copy(physics.pos).addScaledVector(left,off[0]).addScaledVector(fwd,off[1]);camera.position.y=Math.max(physics.pos.y+off[2],terrain.height(camera.position.x,camera.position.z)+2.5);
 camera.lookAt(physics.pos.x,physics.pos.y+.55,physics.pos.z);sun.position.copy(physics.pos).add(new T.Vector3(-17,26,-8));sun.target.position.copy(physics.pos);
 const tires=wheelEvidence();renderer.render(scene,camera);
 return {frame:i,simTime:tick/1000,position:state.p,velocity:state.v,speed:physics.speed,hullContact:peakHull,meshError,tires,groundContacts:tires.filter(x=>x.contact).length,rpm:state.rpm,gear:state.gear,triangleCount:renderer.info.render.triangles,geometries:renderer.info.memory.geometries,unoccupiedProof:true,jpeg:renderer.domElement.toDataURL('image/jpeg',.95).split(',')[1]};
};
window.ready=true;
