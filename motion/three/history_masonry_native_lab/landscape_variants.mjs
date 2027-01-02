/** Original bounded landscape and atmospheric sky; source-backed textured fir prototype and CC0 daylight SH. */
import * as T from 'three';
import {firPrototype} from 'nexus-fir';
import {WOODLAND_SKY_COEFF} from 'nexus-daylight';
const req=(q,m)=>{if(!q)throw Error(m)};
function rnd(x,z,seed){let h=Math.imul(x,0x9e3779b9)^Math.imul(z,0x85ebca6b)^seed;h=Math.imul(h^(h>>>16),0x7feb352d);h=Math.imul(h^(h>>>15),0x846ca68b);return ((h^(h>>>16))>>>0)/4294967296}
export function coverNoise(x,z,s){const i=Math.floor(x),j=Math.floor(z),u=x-i,v=z-j,t=u*u*(3-2*u),q=v*v*(3-2*v);return T.MathUtils.lerp(T.MathUtils.lerp(rnd(i,j,s),rnd(i+1,j,s),t),T.MathUtils.lerp(rnd(i,j+1,s),rnd(i+1,j+1,s),t),q)}
export function addDistantTrees(scene,terrain,seed,{labOnly=false,townRadius=45,masks}={}){
 req(labOnly===true,'Dormant historic far vegetation only');scene.updateMatrixWorld(true);
 const proto=[firPrototype(T,(seed+1381)>>>0,0,2),firPrototype(T,(seed+2539)>>>0,1,2)],sets=[[],[]],ray=new T.Raycaster();
 // Seeded uneven stands on the real terrain; never occupy town roads or actor corridors.
 for(let i=-28;i<=28;i++)for(let j=-28;j<=28;j++){
  const x=(i+(rnd(i,j,seed+7)-.5)*.83)*6.5,z=(j+(rnd(i,j,seed+11)-.5)*.83)*6.5,r=Math.hypot(x,z);
  if(r<townRadius+3||r>180||masks.distance(x,z)<3.1||rnd(i,j,seed+19)>.26+.60*coverNoise(x/35,z/35,seed+37))continue;
  ray.set(new T.Vector3(x,170,z),new T.Vector3(0,-1,0));ray.far=200;const hit=ray.intersectObject(terrain,false)[0];if(!hit)continue;
  if(hit.face.normal.y<.74)continue;
  const scale=.62+.60*rnd(i,j,seed+49);sets[(i+j+200)%2].push({x,z,y:hit.point.y,scale,yaw:rnd(i,j,seed+31)*Math.PI*2});
 }
 let trees=0,triangles=0,maxGroundError=0;const obj=new T.Object3D();let minTownClearance=Infinity;
 for(let k=0;k<2;k++){const list=sets[k];req(list.length>40,'Sparse distant tree stand');const p=proto[k],m=new T.InstancedMesh(p.geometry,p.materials,list.length);
  for(let i=0;i<list.length;i++){const q=list[i];obj.position.set(q.x,q.y-.045,q.z);obj.rotation.set(0,q.yaw,0);obj.scale.set(q.scale*.70,q.scale,q.scale*.70);obj.updateMatrix();m.setMatrixAt(i,obj.matrix);m.setColorAt(i,new T.Color().setScalar(.76+.27*rnd(i,k,seed+75)));ray.set(new T.Vector3(q.x,170,q.z),new T.Vector3(0,-1,0));ray.far=200;const hit=ray.intersectObject(terrain,false)[0];maxGroundError=Math.max(maxGroundError,Math.abs(hit.point.y-q.y));minTownClearance=Math.min(minTownClearance,Math.hypot(q.x,q.z)-townRadius);}
  m.instanceMatrix.needsUpdate=true;m.computeBoundingSphere();m.receiveShadow=true;scene.add(m);trees+=list.length;triangles+=list.length*p.stats.tris;
 }
 req(maxGroundError<1e-5&&trees>100&&triangles<900000,'Distant tree support or budget gate');
 return {trees,triangles,rootRayChecks:trees,maxGroundError,minTownClearance};
}
export function addLabSky(scene,{labOnly=false,sunDirection=new T.Vector3(-.5,.74,.44)}={}){
 req(labOnly===true,'Dormant historic sky only');
 const sh=new T.SphericalHarmonics3();WOODLAND_SKY_COEFF.forEach((c,i)=>sh.coefficients[i].set(...c));scene.add(new T.LightProbe(sh,.62));
 const mat=new T.ShaderMaterial({side:T.BackSide,depthWrite:false,fog:false,uniforms:{sun:{value:sunDirection.clone().normalize()}},
 vertexShader:`varying vec3 vp;void main(){vp=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
 fragmentShader:`varying vec3 vp;uniform vec3 sun;float h(vec2 a){return fract(sin(dot(a,vec2(127.1,311.7)))*43758.5453);}float nz(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+1.),f.x),f.y);}void main(){vec3 d=normalize(vp);float y=max(0.,d.y);vec3 col=mix(vec3(.75,.79,.79),vec3(.24,.45,.68),pow(y,.43));float sunGlow=pow(max(dot(d,sun),0.),15.);col+=vec3(.18,.10,.035)*sunGlow;vec2 p=d.xz/max(.10,d.y)*1.6;float cloud=.55*nz(p)+.27*nz(p*2.2+17.)+.12*nz(p*5.-8.)+.06*nz(p*11.);float mask=smoothstep(.50,.69,cloud)*smoothstep(.04,.23,y);col=mix(col,vec3(.93,.92,.83),mask*.80);gl_FragColor=vec4(col,1.);}`});
 const sky=new T.Mesh(new T.SphereGeometry(430,32,20),mat);sky.frustumCulled=false;sky.renderOrder=-100;scene.add(sky);return {source:'original procedural clouds plus exact CC0 baked daylight SH',coeffCount:27,skyTriangles:sky.geometry.index.count/3};
}
