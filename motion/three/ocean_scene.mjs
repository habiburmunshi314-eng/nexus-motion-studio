/** Original fictional coastal ocean, one civilian fishing vessel exterior. MIT
 * water-three-js wave spectrum/inversion, CC0 Mint generic fishing boat. No audio. */
import * as T from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
import {spectrum,surfaceSample,makeWaveMesh} from './ocean_spectrum.mjs';
const seed=Number(new URLSearchParams(location.search).get('seed')||671492);
if(!Number.isInteger(seed)||seed<0||seed>0xffffffff)throw Error('Invalid coastal seed');
const spec=spectrum(seed),scene=new T.Scene(),renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true,powerPreference:'high-performance'});
renderer.setSize(innerWidth,innerHeight);renderer.setPixelRatio(1);renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.05;document.body.appendChild(renderer.domElement);
const camera=new T.PerspectiveCamera(48,innerWidth/innerHeight,.08,2200);
const sunDirection=new T.Vector3(-.44,.7,.56).normalize();
const skyMat=new T.ShaderMaterial({side:T.BackSide,depthWrite:false,uniforms:{sun:{value:sunDirection},time:{value:0}},vertexShader:'varying vec3 vDir;void main(){vDir=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:`
varying vec3 vDir;uniform vec3 sun;uniform float time;
float hash(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
float noise(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hash(i),hash(i+vec2(1.,0.)),f.x),mix(hash(i+vec2(0.,1.)),hash(i+1.),f.x),f.y);}
void main(){vec3 d=normalize(vDir);float h=max(d.y,0.);vec3 col=mix(vec3(.68,.77,.79),vec3(.19,.44,.73),pow(h,.55));vec2 p=d.xz/(h+.20)*2.4+vec2(time*.009,0.);
float a=.53*noise(p)+.26*noise(p*2.1)+.13*noise(p*4.3)+.08*noise(p*9.);
float clouds=smoothstep(.54,.74,a)*smoothstep(.025,.16,h);col=mix(col,mix(vec3(.69,.75,.79),vec3(1.,.96,.86),smoothstep(.60,.77,a)),clouds*.92);
float cosSun=max(0.,dot(d,sun));col+=vec3(1.,.86,.60)*(.17*pow(cosSun,14.)+2.5*pow(cosSun,1400.));
gl_FragColor=vec4(col,1.);
#include <tonemapping_fragment>
#include <colorspace_fragment>
}`});
const sky=new T.Mesh(new T.SphereGeometry(1500,48,24),skyMat);scene.add(sky);
const waterMat=new T.ShaderMaterial({side:T.DoubleSide,uniforms:{sun:{value:sunDirection},time:{value:0},boat:{value:new T.Vector3()}},vertexShader:`
varying vec3 vWorld;varying vec3 vNorm;
void main(){vWorld=(modelMatrix*vec4(position,1.)).xyz;vNorm=normalize(mat3(modelMatrix)*normal);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
fragmentShader:`
varying vec3 vWorld;varying vec3 vNorm;uniform vec3 sun;uniform float time;uniform vec3 boat;
float hash(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
float n2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hash(i),hash(i+vec2(1.,0.)),f.x),mix(hash(i+vec2(0.,1.)),hash(i+1.),f.x),f.y);}
vec3 skyColor(vec3 d){float h=max(d.y,0.);return mix(vec3(.68,.77,.79),vec3(.19,.44,.73),pow(h,.55));}
void main(){vec3 V=normalize(cameraPosition-vWorld),N=normalize(vNorm);
float dist=length(cameraPosition-vWorld);float detail=1.-smoothstep(25.,160.,dist);
vec2 micro=vWorld.xz*3.2+vec2(-time*.7,time*.3);
vec2 micro2=vWorld.xz*1.7+vec2(time*.37,time*.45);
N=normalize(N+detail*.07*vec3(n2(micro+vec2(.19,0.))-n2(micro-vec2(.19,0.))+.5*(n2(micro2+vec2(.21,0.))-n2(micro2-vec2(.21,0.))),0.,n2(micro+vec2(0.,.19))-n2(micro-vec2(0.,.19))+.5*(n2(micro2+vec2(0.,.21))-n2(micro2-vec2(0.,.21)))));
float nv=max(0.,dot(N,V)),fresnel=.02+.98*pow(1.-nv,5.0);
vec3 R=reflect(-V,N),refl=skyColor(R);
float swell=.45+.55*smoothstep(-.9,1.,vWorld.y);
vec3 base=mix(vec3(.006,.045,.085),vec3(.012,.105,.145),swell*.7);
float sparkle=pow(max(0.,dot(R,sun)),85.)*1.8+pow(max(0.,dot(R,sun)),260.)*2.0;
vec3 col=mix(base,refl,fresnel)+sparkle*vec3(1.,.86,.60);
float foam=(1.-smoothstep(.63,.82,N.y))*smoothstep(.25,.65,vWorld.y)*smoothstep(.60,.78,n2(vWorld.xz*1.8+time*.23));
float aft=boat.z-vWorld.z,side=abs(vWorld.x-boat.x);
float hullDist=length(vec2((vWorld.x-boat.x)/2.5,(vWorld.z-boat.z)/5.6));
float hullShade=1.-smoothstep(.80,1.27,hullDist);col*=1.-.34*hullShade;
float contactFoam=(1.-smoothstep(.055,.15,abs(hullDist-1.0)))*smoothstep(.47,.8,n2(vWorld.xz*2.8-time*.6));float wake=(1.-smoothstep(.08,.35,abs(side-(1.2+.21*max(0.,aft)))))*smoothstep(1.,4.,aft)*(1.-smoothstep(9.,19.,aft));
wake*=smoothstep(.32,.72,n2(vWorld.xz*2.1+vec2(0.,time*.8)));
col=mix(col,vec3(.81,.89,.86),clamp(foam*.55+wake*.27+contactFoam*.22,0.,.8));
float fog=1.-exp(-dist*.00165);col=mix(col,vec3(.68,.77,.79),fog);
gl_FragColor=vec4(col,1.);
#include <tonemapping_fragment>
#include <colorspace_fragment>
}`});
const surface=makeWaveMesh(T,spec,waterMat);scene.add(surface.mesh);
const hemi=new T.HemisphereLight(0xd4e9ff,0x537080,2),sun=new T.DirectionalLight(0xffe4bd,3.6);sun.position.copy(sunDirection).multiplyScalar(30);scene.add(hemi,sun);
const pmrem=new T.PMREMGenerator(renderer);scene.environment=pmrem.fromScene(new RoomEnvironment(),.1).texture;scene.environmentIntensity=.65;
// Distant original island meshes; terrain heights are illustrative, no land physics.
const landTexture=await new T.TextureLoader().loadAsync('./assets/aerial_grass_rock_Diffuse.jpg');landTexture.colorSpace=T.SRGBColorSpace;landTexture.wrapS=landTexture.wrapT=T.RepeatWrapping;landTexture.repeat.set(5,5);
function island(x,z,sx,sz,height,phase){const g=new T.PlaneGeometry(sx*2,sz*2,70,45).rotateX(-Math.PI/2),a=g.attributes.position,cols=[];
 for(let i=0;i<a.count;i++){const u=a.getX(i)/sx,v=a.getZ(i)/sz,rad=Math.hypot(u,v),ridge=.48+.27*Math.sin(u*6+phase)*Math.cos(v*5+phase)+.14*Math.sin(u*15-v*9+phase)+.08*Math.cos(u*23+v*17),h=Math.max(-3,height*Math.max(0,1-rad)**1.15*(.66+.48*ridge)-3);a.setY(i,h);const color=new T.Color(h<1.0?0xb1ac81:h<height*.35?0x708263:0x71807a);cols.push(color.r,color.g,color.b);}
 g.setAttribute('color',new T.Float32BufferAttribute(cols,3));g.computeVertexNormals();const mesh=new T.Mesh(g,new T.MeshStandardMaterial({map:landTexture,vertexColors:true,roughness:1}));mesh.position.set(x,0,z);scene.add(mesh);}
island(-155,285,135,80,55,(seed%29)*.3);island(155,310,125,68,41,(seed%13)*.3);island(-245,-260,150,65,68,(seed%19)*.31);island(210,-345,110,65,39,(seed%17)*.3);
const blob=await fetch('./assets/ocean/fishing-boat.glb').then(r=>{if(!r.ok)throw Error('Missing audited civilian boat');return r.arrayBuffer()});
const sha=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',blob)),x=>x.toString(16).padStart(2,'0')).join('');
if(sha!=='9c0f582916f85eeca4995e682bb6ef66a58bea8e98af27e401c5881a99ba1c30')throw Error('Changed original model bytes');
const {scene:model}=await new GLTFLoader().parseAsync(blob,'./assets/ocean/'),boat=new T.Group();model.scale.setScalar(6.25);model.position.y=.55*6.25;boat.add(model);scene.add(boat);
const up=new T.Vector3(0,1,0),normal=new T.Vector3(),q=new T.Quaternion(),temp={};let tick=-1,bodyY=0,vy=0,normalX=0,normalZ=0;
const support=[[-1.8,-3.4],[1.8,-3.4],[-1.8,3.4],[1.8,3.4]],records=[];
function sampleSupport(z,t){return support.map(([x,dz])=>surfaceSample(spec,x,z+dz,t,{}));}
function advance(f){for(let k=tick+1;k<=f*2;k++){
 const t=k/60,z=1.6*t,h=sampleSupport(z,t).map(a=>a.h),target=h.reduce((a,b)=>a+b,0)/4;
 const sx=((h[1]+h[3])-(h[0]+h[2]))/(4*1.8),sz=((h[2]+h[3])-(h[0]+h[1]))/(4*3.4);
 if(k===0){bodyY=target;normalX=-sx;normalZ=-sz;}else{vy+=(28*(target-bodyY)-9*vy)/60;bodyY+=vy/60;normalX+=( -sx-normalX)*.14;normalZ+=(-sz-normalZ)*.14;}
 tick=k;boat.position.set(0,bodyY,z);normal.set(normalX,1,normalZ).normalize();q.setFromUnitVectors(up,normal);boat.quaternion.copy(q);
 if(k%2===0)records.push({frame:k/2,z,bodyY,target,normal:normal.toArray(),support:h,heaveError:Math.abs(bodyY-target)});
 }}
const ray=new T.Raycaster(new T.Vector3(),new T.Vector3(0,-1,0));
window.frame=(f,view=0)=>{
 if(!Number.isInteger(f)||f<0||f>150||f*2<tick)throw Error('Invalid ocean frame');advance(f);const t=f/30;surface.update(t);waterMat.uniforms.time.value=skyMat.uniforms.time.value=t;waterMat.uniforms.boat.value.copy(boat.position);
 scene.updateMatrixWorld(true);const gaps=[];
 for(const [x,dz] of support){const z=boat.position.z+dz;ray.ray.origin.set(x,15,z);const hit=ray.intersectObject(surface.mesh,false)[0];if(!hit)throw Error('Boat support off visible ocean mesh');const expected=surfaceSample(spec,x,z,t,temp);const error=Math.abs(hit.point.y-expected.h);if(error>.12)throw Error('Wave mesh support mismatch '+error);gaps.push(error);}
 const off=[[11,5,-20],[-12,6,20],[14,8,18]][view];camera.position.copy(boat.position).add(new T.Vector3(...off));camera.lookAt(0,boat.position.y+2.7,boat.position.z);sky.position.copy(camera.position);
 renderer.render(scene,camera);const r=records.at(-1);
 return {frame:f,time:t,seed,sha,z:r.z,heave:r.bodyY,heaveError:r.heaveError,normal:r.normal,support:r.support,meshErrors:gaps,vertices:surface.vertices,triangles:renderer.info.render.triangles,view,actor:null,pos:{x:0,y:r.bodyY,z:r.z},physical:r,jpeg:renderer.domElement.toDataURL('image/jpeg',.94).split(',')[1]};
};
window.motionEvidence=()=>records;
window.previousOceanState=f=>{if(f*2<tick)throw Error('Ocean rewind');advance(f);return records.at(-1);};
window.setup=q=>{if(q.ocean_route!=='fishing-boat-v1'||q.layout!==seed||q.location!=='sea'||q.scene!=='ship'||q.light!=='day'||q.wet||q.parked||q.actor_profile||q.crowd_count)throw Error('Unsupported coastal plan');return {actor:null,world:'coastal-fishing-v1-'+seed+'-'+q.ocean_group,boatSha:sha,vertices:surface.vertices,wave_count:spec.waves.length,significantHeight:spec.significantHeight};};
window.drawFrame=(q,i,offset)=>{const m=window.setup(q),row=window.frame(i+offset,({push:0,arc:1,pull:2})[q.camera]??0);row.world=m.world;return row;};
window.ready=true;
