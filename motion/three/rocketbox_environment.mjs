/** Bounded woodland walking trail / stationary clearing. Reuses already
 * approved CC0 Tevy trees and Poly Haven surfaces, exact-byte checked.
 * Original deterministic placement, mesh terrain, grass and sky. */
import * as T from 'three';
import {createRocketboxBackdrop} from './rocketbox_background_depth.mjs';
import {makeWoodlandContinuity} from './woodland_continuity.mjs';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {KTX2Loader} from 'three/addons/loaders/KTX2Loader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {exactBytes} from './rocketbox_cast.mjs';
function rng(seed){let s=seed>>>0;return()=>{s=s+0x6d2b79f5>>>0;let t=s;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return((t^(t>>>14))>>>0)/4294967296;}}
const clamp=(x,a,b)=>Math.min(b,Math.max(a,x)),smooth=(a,b,x)=>{let t=clamp((x-a)/(b-a),0,1);return t*t*(3-2*t);};
const center=z=>z>=-4?0:Math.sin((-z-4)*.073)*3.8*smooth(-4,-26,z);
function pathWidth(z){return 1.8+Math.sin(z*.25)*.10;}
function heightAt(x,z,seed){
 const dist=Math.max(0,Math.abs(x-center(z))-pathWidth(z)),far=smooth(12,45,Math.hypot(x,z));
 return smooth(0,2.0,dist)*(.17+.07*Math.sin(x*.27+z*.21+seed*.001)+.08*Math.cos(x*.21-z*.19)+far*(.8+1.1*Math.sin(x*.038+seed*.005)+.9*Math.cos(z*.057+seed*.007)));
}
async function loadSurface(pins,root,name,repeat){
 const files=['Diffuse','nor_gl','Rough'].map(k=>pins.find(p=>p.file===name+'_'+k+'.jpg'));
 if(files.some(r=>r?.license!=='CC0'))throw Error('Missing existing CC0 texture');
 const loader=new T.TextureLoader(),maps=[];
 for(const pin of files){const data=await exactBytes(root,pin),url=URL.createObjectURL(new Blob([data],{type:'image/jpeg'}));try{const t=await loader.loadAsync(url);t.wrapS=t.wrapT=T.RepeatWrapping;t.anisotropy=4;t.repeat.set(repeat,repeat);maps.push(t);}finally{URL.revokeObjectURL(url);}}
 maps[0].colorSpace=T.SRGBColorSpace;return new T.MeshStandardMaterial({map:maps[0],normalMap:maps[1],normalScale:new T.Vector2(.52,.52),roughnessMap:maps[2],roughness:1});
}
function pathStrip(seed,which,material){
 const rows=160,cols=which===0?8:20,verts=[],uv=[],inds=[];
 for(let j=0;j<=rows;j++){
  const z=18-(j/rows)*136,c=center(z),w=pathWidth(z);
  for(let i=0;i<=cols;i++){
   const t=i/cols,x=which===0?c+w*(2*t-1):c+which*(w+Math.pow(t,1.6)*78);
   verts.push(x,which===0?0:heightAt(x,z,seed),z);uv.push(x*.25,z*.25);
  }
 }
 for(let j=0;j<rows;j++)for(let i=0;i<cols;i++){const a=j*(cols+1)+i,b=a+1,c=a+cols+1,d=c+1;if(which<0)inds.push(a,c,b,b,c,d);else inds.push(a,b,c,b,d,c);}
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(verts,3));g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));g.setIndex(inds);g.computeVertexNormals();
 const mesh=new T.Mesh(g,material);mesh.receiveShadow=true;return mesh;
}
function makeSky(scene){
 const sky=new T.Mesh(new T.SphereGeometry(220,30,16),new T.ShaderMaterial({side:T.BackSide,depthWrite:false,uniforms:{top:{value:new T.Color(0x87a8c2)},horizon:{value:new T.Color(0xd8e1da)}},vertexShader:'varying vec3 vP;void main(){vP=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:'varying vec3 vP;uniform vec3 top;uniform vec3 horizon;void main(){vec3 p=normalize(vP);float h=max(0.,p.y);vec3 c=mix(horizon,top,smoothstep(0.,.85,h));float a=sin(p.x*8.+sin(p.z*5.)*2.2)+sin(p.z*12.7+p.x*4.)*.5;float cloud=smoothstep(.65,1.35,a)*smoothstep(.04,.22,h)*(1.-smoothstep(.35,.72,h));c=mix(c,vec3(.82,.86,.83),cloud*.35);gl_FragColor=vec4(c,1.);}' }));sky.frustumCulled=false;scene.add(sky);
}
function makeGrass(scene,seed){
 const r=rng(seed^0xac32fe),n=8500,mat=new T.MeshStandardMaterial({color:0x81904f,roughness:.95,side:T.DoubleSide,vertexColors:false});
 // Original tapered curved blades, 3D root; no billboards.
 const p=[],inds=[];
 for(let b=0;b<3;b++){const a=b*Math.PI/1.5,dx=Math.cos(a),dz=Math.sin(a),base=p.length/3;
  for(let j=0;j<4;j++){const f=j/3,w=.013*(1-f),h=f*.38,lean=f*f*.19;p.push(dx*lean-dz*w,h,dz*lean+dx*w,dx*lean+dz*w,h,dz*lean-dx*w);if(j)inds.push(base+(j-1)*2,base+(j-1)*2+1,base+j*2,base+(j-1)*2+1,base+j*2+1,base+j*2);}
 }
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setIndex(inds);g.computeVertexNormals();
 const mesh=new T.InstancedMesh(g,mat,n),obj=new T.Object3D(),c=new T.Color();let i=0;
 for(let j=0;j<n*3&&i<n;j++){const z=10-r()*40,x=center(z)+(j%2?1:-1)*(pathWidth(z)+.12+Math.pow(r(),1.7)*11),y=heightAt(x,z,seed);obj.position.set(x,y-.005,z);obj.rotation.y=r()*Math.PI*2;obj.scale.set(.5+r()*.8,.20+r()*.95,.60+r()*.6);obj.updateMatrix();mesh.setMatrixAt(i,obj.matrix);c.setHSL(.21+r()*.065,.24+r()*.18,.26+r()*.20);mesh.setColorAt(i,c);i++;}
 mesh.count=i;mesh.receiveShadow=true;mesh.instanceMatrix.needsUpdate=true;mesh.instanceColor.needsUpdate=true;mesh.computeBoundingSphere();scene.add(mesh);return i;
}
async function makeTrees(scene,renderer,seed,pins,root,basisRoot,backgroundDepth,terrainMeshes,terrainMaterial){
 const wanted=['european-beech-lod1.glb','silver-birch-lod1.glb','scots-pine-lod2.glb'],ktx=new KTX2Loader().setTranscoderPath(basisRoot).detectSupport(renderer),loader=new GLTFLoader().setKTX2Loader(ktx).setMeshoptDecoder(MeshoptDecoder);await MeshoptDecoder.ready;
 const r=rng(seed^0x7b993),detailed=[];let trees=0,triangles=0,backdrop=null;
 for(let j=0;j<wanted.length;j++){
  const source=pins.find(x=>x.file==='tevy/'+wanted[j]);if(source?.license!=='CC0-1.0')throw Error('Missing exact tree source');
  const g=await loader.parseAsync(await exactBytes(root+'tevy/',{...source,file:wanted[j]}),root+'tevy/');if(g.animations.length)throw Error('Unexpected tree animation');g.scene.updateMatrixWorld(true);
  let tri=0;const list=[];g.scene.traverse(o=>{if(o.isMesh){tri+=(o.geometry.index?.count||o.geometry.attributes.position.count)/3;list.push(o);}});
  if(tri!==source.triangles)throw Error('Tree triangle count mismatch');
  const places=[],count=j<2?9:30;
  for(let i=0;i<count;i++){
   const z=j<2?-6-i*2.9-r()*1.1-(j?1.2:0):-25-r()*77;
   let x=((i+j)%2?1:-1)*(j<2?2.95+r()*2.2:3.8+r()*18)+center(z);
   // Preserve both foreground view corridor and a natural opening; trees behind only.
   if(detailed.some(p=>Math.hypot(x-p.x,z-p.z)<2.2))x+=((i+j)%2?1:-1)*2.6;
   const y=heightAt(x,z,seed),h=j<2?8.8+r()*5.4:9+r()*9,scale=h/source.dimensions.y,turn=r()*Math.PI*2;
   places.push([x,y-.01,z,scale,turn]);detailed.push({x,z});
  }
  const obj=new T.Object3D(),M=new T.Matrix4();
  for(const o of list){
   const mesh=new T.InstancedMesh(o.geometry,o.material.clone(),places.length);
   places.forEach(([x,y,z,s,turn],i)=>{obj.position.set(x,y,z);obj.rotation.set(0,turn,0);obj.scale.setScalar(s);obj.updateMatrix();mesh.setMatrixAt(i,M.multiplyMatrices(obj.matrix,o.matrixWorld));});
   mesh.instanceMatrix.needsUpdate=true;mesh.computeBoundingSphere();mesh.castShadow=j<2;mesh.receiveShadow=true;scene.add(mesh);
  }
  trees+=places.length;triangles+=places.length*tri;
  if(j===2&&backgroundDepth)backdrop=createRocketboxBackdrop({T,scene,seed,source,objects:list,places:detailed,terrainMeshes,terrainMaterial,heightAt:(x,z)=>heightAt(x,z,seed),center,pathWidth});
 }
 ktx.dispose();return{trees,treeTriangles:triangles,backdrop,treeAnchors:detailed};
}
export async function createRocketboxClearing({scene,renderer,seed,assetRoot='./assets/',basisRoot='./vendor/node_modules/three/examples/jsm/libs/basis/',backgroundDepth=false,continuityDepth=false}){
 if(!Number.isInteger(seed)||seed<0||seed>0xffffffff)throw Error('Bad clearing seed');
 const pins=await fetch('./rocketbox_environment_pins.json').then(r=>{if(!r.ok)throw Error('Missing environment pins');return r.json();});
 scene.background=new T.Color(0xb7cad1);scene.fog=new T.FogExp2(0xd2dcd6,.008);makeSky(scene);
 const [trail,grass]=await Promise.all([loadSurface(pins,assetRoot,'rocky_trail',1),loadSurface(pins,assetRoot,'aerial_grass_rock',1)]);
 trail.color.setHex(0xc7bda7);grass.color.setHex(0x9db67b);
 const ground=pathStrip(seed,0,trail),sideL=pathStrip(seed,-1,grass),sideR=pathStrip(seed,1,grass);scene.add(ground,sideL,sideR);scene.updateMatrixWorld(true);
 const {backdrop,treeAnchors,...treeStats}=await makeTrees(scene,renderer,seed,pins,assetRoot,basisRoot,backgroundDepth,[ground,sideL,sideR],grass),grassClusters=makeGrass(scene,seed);
 const hemi=new T.HemisphereLight(0xd9e8f5,0xaaa281,2.4);scene.add(hemi);const sun=new T.DirectionalLight(0xffebc8,3.7);sun.position.set(-8,13,8);sun.castShadow=true;sun.shadow.mapSize.set(1024,1024);Object.assign(sun.shadow.camera,{left:-9,right:9,bottom:-9,top:9,near:1,far:40});sun.shadow.normalBias=.018;sun.shadow.bias=-.00005;scene.add(sun);sun.target.position.set(0,0,0);scene.add(sun.target);
 const fill=new T.DirectionalLight(0xc6e2ee,.48);fill.position.set(5,2,4);scene.add(fill);
 const continuity=continuityDepth?await makeWoodlandContinuity({scene,renderer,seed,terrainMeshes:[ground,sideL,sideR],terrainMaterial:grass,treeAnchors,center,pathWidth,basisRoot}):null;
 scene.updateMatrixWorld(true);
 return{ground,backdrop,continuity,counts:{...treeStats,grassClusters,environment:'woodland-clearing-v1',license:'CC0',terrainMeshes:3,...(backdrop?backdrop.stats:{})}};
}
