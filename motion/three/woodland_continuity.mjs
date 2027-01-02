/** Original continuity-safe woodland side/depth scenery. Exact CC0 Tevy
 * botanical source, actual terrain support. No cast, props, camera or near
 * terrain modified; all new meshes non-collision and non-shadow-casting.
 */
import * as T from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {KTX2Loader} from 'three/addons/loaders/KTX2Loader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
export const WOODLAND_CONTINUITY='woodland-side-depth-v1';
function rng(seed){let s=seed>>>0;return()=>{s=(s+0x6d2b79f5)>>>0;let t=s;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return((t^(t>>>14))>>>0)/4294967296;}}
const smooth=(a,b,x)=>{let t=Math.min(1,Math.max(0,(x-a)/(b-a)));return t*t*(3-2*t);};
function terrainSig(meshes){let h=2166136261;for(const m of meshes){for(const a of [m.geometry.attributes.position.array,m.geometry.index.array])for(const v of new Uint8Array(a.buffer,a.byteOffset,a.byteLength))h=Math.imul(h^v,16777619);}return (h>>>0).toString(16).padStart(8,'0');}
async function loadModels(renderer,{root,pinsURL,basisRoot}){
 const rows=await fetch(pinsURL).then(r=>{if(!r.ok)throw Error('Missing continuity asset pins');return r.json()});
 const wanted=['grey-alder:1','grey-alder:2','hazel-shrub:1','hazel-shrub:2','heather-clump:1','heather-clump:2','rowan:2'];
 if(rows.length!==7||rows.map(r=>r.slug+':'+r.lod).sort().join(',')!==wanted.join(','))throw Error('Unexpected botanical set');
 const ktx=new KTX2Loader().setTranscoderPath(basisRoot).detectSupport(renderer),loader=new GLTFLoader().setKTX2Loader(ktx).setMeshoptDecoder(MeshoptDecoder);await MeshoptDecoder.ready;
 const models=new Map();
 for(const r of rows){
  if(r.license!=='CC0-1.0'||r.file!==r.slug+'-lod'+r.lod+'.glb'||r.path!==('/models/'+r.slug+'/v1/lod'+r.lod+'.glb'))throw Error('Invalid pinned botanical row');
  let data=await fetch(root+r.file).then(q=>{if(!q.ok)throw Error('Missing '+r.file);return q.arrayBuffer()});
  let sha=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',data)),n=>n.toString(16).padStart(2,'0')).join('');if(data.byteLength!==r.bytes||sha!==r.sha256)throw Error('Changed botanical source '+r.file);
  let g=await loader.parseAsync(data,root);if(g.animations.length)throw Error('Unexpected botanical animation');g.scene.updateMatrixWorld(true);
  let meshes=[],tri=0,lowest=null;const tmp=new T.Vector3();
  g.scene.traverse(o=>{if(o.isMesh){tri+=(o.geometry.index?.count??o.geometry.attributes.position.count)/3;meshes.push(o);let a=o.geometry.attributes.position;for(let i=0;i<a.count;i++){tmp.fromBufferAttribute(a,i).applyMatrix4(o.matrixWorld);if(!lowest||tmp.y<lowest.y)lowest=tmp.clone();}}});
  let box=new T.Box3().setFromObject(g.scene,true),size=box.getSize(new T.Vector3());if(tri!==r.triangles||!lowest||Math.abs(size.y-r.dimensions.y)>r.dimensions.y*.22)throw Error('Changed physical botanical geometry '+r.file);
  let radius=Math.max(Math.abs(box.min.x),Math.abs(box.max.x),Math.abs(box.min.z),Math.abs(box.max.z));radius=Math.hypot(Math.max(Math.abs(box.min.x),Math.abs(box.max.x)),Math.max(Math.abs(box.min.z),Math.abs(box.max.z)));
  let lowRadius=radius;
  if(r.slug==='grey-alder'||r.slug==='rowan'){lowRadius=0;const cutoff=box.min.y+size.y*(r.slug==='rowan'?.53:.41);for(const o of meshes){const a=o.geometry.attributes.position;for(let i=0;i<a.count;i++){tmp.fromBufferAttribute(a,i).applyMatrix4(o.matrixWorld);if(tmp.y<=cutoff)lowRadius=Math.max(lowRadius,Math.hypot(tmp.x,tmp.z));}}}
  models.set(r.slug+':'+r.lod,{r,meshes,tri,box,size,radius,lowRadius,lowest,rows:[]});
 }
 ktx.dispose();return {models,rows};
}
function outerRadius(a){const x=Math.abs(Math.sin(a)),z=-Math.cos(a);return Math.min(86/Math.max(x,.0001),(z<0?120:21)/Math.max(Math.abs(z),.0001));}
function addRidges(scene,group,seed,terrainMaterial){
 let p=[],uv=[],colors=[],ix=[],rN=22,aN=180,near=new T.Color(0x54744c),far=new T.Color(0x789891),ph=(seed%719)*.03;
 for(let j=0;j<=rN;j++)for(let i=0;i<=aN;i++){
  const a=-Math.PI+(i/aN)*Math.PI*2,t=j/rN,inner=outerRadius(a),r=inner+t*Math.min(100,218-inner),x=Math.sin(a)*r,z=-Math.cos(a)*r;
  let envelope=Math.sin(t*Math.PI*.91),ridge=11.5+5.5*Math.sin(a*4.2+ph)+3.7*Math.sin(a*9.3+ph*1.1+t*7)+2*Math.sin(t*19+a*7);
  let y=-.22+smooth(0,.16,t)*envelope*Math.max(4,ridge)+2*t;let c=near.clone().lerp(far,t*.52).multiplyScalar(.88+.16*Math.sin(a*10.1+t*8+ph));
  p.push(x,y,z);uv.push(x*.095,z*.095);colors.push(c.r,c.g,c.b);
 }
 for(let j=0;j<rN;j++)for(let i=0;i<aN;i++){let a=j*(aN+1)+i,b=a+1,c=a+aN+1,d=c+1;ix.push(a,b,c,b,d,c);}
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));g.setAttribute('color',new T.Float32BufferAttribute(colors,3));g.setIndex(ix);g.computeVertexNormals();
 let mat=terrainMaterial.clone();mat.color.setHex(0xa2b4a2);mat.vertexColors=true;mat.side=T.DoubleSide;mat.normalScale.set(.19,.19);
 let m=new T.Mesh(g,mat);m.name='continuity-decorative-ridges-no-collider';m.castShadow=m.receiveShadow=false;group.add(m);m.updateMatrixWorld(true);
 return {mesh:m,vertices:p.length/3,triangles:ix.length/3};
}
function addSky(scene,group){
 // A visually richer sky only, no physical illumination or fog changes.
 let orig=scene.children.find(o=>o.isMesh&&o.material?.isShaderMaterial&&o.geometry?.type==='SphereGeometry'&&o.geometry.parameters.radius===220);
 if(!orig)throw Error('Expected audited stationary/clearing sky');
 const m=new T.ShaderMaterial({side:T.BackSide,depthWrite:false,fog:false,uniforms:{sun:{value:new T.Vector3(-8,13,8).normalize()}},vertexShader:'varying vec3 v;void main(){v=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:`
 varying vec3 v;uniform vec3 sun;
 float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
 float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1.,0.)),f.x),mix(h(i+vec2(0.,1.)),h(i+vec2(1.,1.)),f.x),f.y);}
 void main(){vec3 p=normalize(v);float y=max(0.,p.y);vec3 c=mix(vec3(.76,.83,.81),vec3(.28,.51,.70),pow(y,.62));
 vec2 q=p.xz/(y+.21)*3.8;float f=.54*n(q)+.27*n(q*2.01+2.)+.13*n(q*4.1)+.06*n(q*8.2+6.);
 float cloud=smoothstep(.52,.72,f)*smoothstep(.015,.19,y);c=mix(c,mix(vec3(.70,.76,.78),vec3(.96,.96,.90),smoothstep(.58,.77,f)),cloud*.83);
 float halo=pow(max(0.,dot(p,sun)),18.);c+=vec3(.09,.056,.024)*halo;gl_FragColor=vec4(c,1.);
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
 }`});
 const sky=new T.Mesh(orig.geometry,m);sky.name='continuity-visual-sky';sky.frustumCulled=false;group.add(sky);orig.visible=false;return {original:orig,sky};
}
export async function makeWoodlandContinuity({scene,renderer,seed,terrainMeshes,terrainMaterial,treeAnchors,center,pathWidth,assetRoot='./assets/continuity_woodland/',pinsURL='./continuity_woodland_pins.json',basisRoot='./vendor/node_modules/three/examples/jsm/libs/basis/'}){
 if(!Number.isInteger(seed)||terrainMeshes.length!==3||treeAnchors.length!==48)throw Error('Invalid audited continuity base');
 const before=terrainSig(terrainMeshes),ra=rng(seed^0xe92681),group=new T.Group();group.name=WOODLAND_CONTINUITY;scene.add(group);
 const loaded=await loadModels(renderer,{root:assetRoot,pinsURL,basisRoot}),{models}=loaded;
 const ridge=addRidges(scene,group,seed,terrainMaterial),sky=addSky(scene,group);scene.updateMatrixWorld(true);
 let rows=[],ray=new T.Raycaster(new T.Vector3(),new T.Vector3(0,-1,0)),maxErr=0,minClear=Infinity,minLowClear=Infinity,minOrigin=Infinity,farRoots=0,existingRoots=0,deepTrailRoots=0,types={};
 function surface(x,z,far){ray.ray.origin.set(x,250,z);return ray.intersectObjects(far?[ridge.mesh]:terrainMeshes,false)[0]?.point.y;}
 function available(x,z,id,h,far,mode){
  const p=models.get(id),scale=h/p.size.y,r=p.radius*scale,lr=p.lowRadius*scale,clear=Math.abs(x-center(z))-pathWidth(z)-r,lowClear=Math.abs(x-center(z))-pathWidth(z)-lr;
  if(!far){
   // Deep (>17m behind stage) tree crowns may overhang trail only above
   // physically reachable height; actual below-2.4m mesh radial extent
   // must still preserve the trail and no near set is ever moved.
   if(mode==='deep-crown'&&(z>=-17||lowClear<.65||Math.hypot(x,z)-r<10))return false;
   if(mode==='side-shrub'&&(clear<.55||Math.hypot(x,z)-r<6.5))return false;
   if(mode==='ordinary'&&(clear<2.4||Math.hypot(x,z)<6.5+r))return false;
   if(treeAnchors.some(a=>Math.hypot(a.x-x,a.z-z)<(id.includes('shrub')||id.includes('heather')?1.35:3.45)))return false;
  }
  if(rows.some(a=>Math.hypot(a.x-x,a.z-z)<((id.includes('heather')||a.id.includes('heather'))?.92:(id.includes('shrub')||a.id.includes('shrub'))?2.2:4.0)))return false;
  return true;
 }
 function add(x,z,id,h,far=false,mode='ordinary'){
  const p=models.get(id);if(!available(x,z,id,h,far,mode))return false;const scale=h/p.size.y,turn=ra()*6.283,root=p.lowest.clone().multiplyScalar(scale).applyAxisAngle(new T.Vector3(0,1,0),turn);
  const actual=surface(x+root.x,z+root.z,far);if(!Number.isFinite(actual))return false;
  const y=actual-root.y-.012,clear=Math.abs(x-center(z))-pathWidth(z)-p.radius*scale,lowClear=Math.abs(x-center(z))-pathWidth(z)-p.lowRadius*scale;
  const row={x,y,z,h,scale,turn,id,far,mode,clear,lowClear,root:[x+root.x,actual,z+root.z]};
  p.rows.push(row);rows.push(row);types[id]=(types[id]??0)+1;maxErr=Math.max(maxErr,Math.abs(y+root.y+.012-actual));
  if(far)farRoots++;else{existingRoots++;if(mode==='deep-crown')deepTrailRoots++;minClear=Math.min(minClear,clear);minLowClear=Math.min(minLowClear,lowClear);minOrigin=Math.min(minOrigin,Math.hypot(x,z)-p.radius*scale);}return true;
 }
 // Irregular groves with several species and tree sizes, plus hazel and
 // heather strata in staggered patches. Existing path/actor/camera stage
 // remains empty; shrub extent not just root must clear it.
 let count=0;
 // Fill the previously bald central horizon, behind the full actor stage.
 // Tree roots remain off-trail; only elevated canopy can overlap lane.
 for(let i=0;i<1600&&count<27;i++){let side=i%2?1:-1,z=-21-ra()*51,x=center(z)+side*(3.7+ra()*5.6),h=7.2+ra()*5.1,id=count%3?'grey-alder:2':'rowan:2';if(add(x,z,id,h,false,'deep-crown'))count++;}
 count=0;for(let i=0;i<1600&&count<25;i++){let side=i%2?1:-1,z=-7-ra()*29,x=center(z)+side*(3.65+ra()*6.3),h=1.3+ra()*1.55,id=count<12?'hazel-shrub:1':'hazel-shrub:2';if(add(x,z,id,h,false,'side-shrub'))count++;}
 count=0;for(let i=0;i<1600&&count<29;i++){let side=i%2?1:-1,z=-7-ra()*21,x=center(z)+side*(3.05+ra()*4.9),h=.50+ra()*.65,id=count<19?'heather-clump:1':'heather-clump:2';if(add(x,z,id,h,false,'side-shrub'))count++;}
 count=0;for(let i=0;i<1400&&count<12;i++){let side=i%2?1:-1,z=-34+ra()*47,x=center(z)+side*(9+ra()*9),h=6.2+ra()*3.8;if(add(x,z,'grey-alder:1',h))count++;}
 count=0;for(let i=0;i<1300&&count<17;i++){let side=i%2?1:-1,z=-48+ra()*61,x=center(z)+side*(11+ra()*24),h=4.6+ra()*4.8;if(add(x,z,'rowan:2',h))count++;}
 count=0;for(let i=0;i<1800&&count<25;i++){let side=i%2?1:-1,z=-91+ra()*105,x=center(z)+side*(21+ra()*50),h=7.8+ra()*6.1;if(add(x,z,'grey-alder:2',h))count++;}
 count=0;for(let i=0;i<1200&&count<14;i++){let side=i%2?1:-1,z=-39+ra()*52,x=center(z)+side*(6.4+ra()*14),h=1.1+ra()*1.6,id='hazel-shrub:2';if(add(x,z,id,h))count++;}
 // Distant actual 3D roots on new decorative mesh, only outside existing
 // physical terrain envelope. Layered silhouettes right/left/rear.
 count=0;for(let i=0;i<1400&&count<32;i++){let a=-Math.PI*.75+ra()*Math.PI*1.5,inner=outerRadius(a),r=inner+9+ra()*Math.min(73,205-inner),x=Math.sin(a)*r,z=-Math.cos(a)*r,h=6.5+ra()*7.0,id=i%3?'grey-alder:2':'rowan:2';if(add(x,z,id,h,true))count++;}
 if(existingRoots<105||farRoots<25||deepTrailRoots<15||minLowClear<.54||maxErr>.001)throw Error('Continuity root/corridor coverage insufficient '+JSON.stringify({existingRoots,farRoots,deepTrailRoots,minClear,minLowClear,maxErr,types}));
 const obj=new T.Object3D(),M=new T.Matrix4();let triangles=0,groups=0;
 // Small spatial batches allow real culling in different side-camera views.
 for(const p of models.values()){
  const buckets=new Map();for(const r of p.rows){let k=Math.floor(r.x/32)+':'+Math.floor(r.z/32),a=buckets.get(k)??[];a.push(r);buckets.set(k,a);triangles+=p.tri;}
  for(const a of buckets.values()){groups++;for(const o of p.meshes){let inst=new T.InstancedMesh(o.geometry,o.material.clone(),a.length);
   a.forEach((r,i)=>{obj.position.set(r.x,r.y,r.z);obj.rotation.set(0,r.turn,0);obj.scale.setScalar(r.scale);obj.updateMatrix();const wp=p.lowest.clone().applyMatrix4(obj.matrix);maxErr=Math.max(maxErr,Math.abs(wp.y-r.root[1]+.012),Math.abs(wp.x-r.root[0]),Math.abs(wp.z-r.root[2]));inst.setMatrixAt(i,M.multiplyMatrices(obj.matrix,o.matrixWorld));});
   inst.instanceMatrix.needsUpdate=true;inst.computeBoundingSphere();inst.castShadow=false;inst.receiveShadow=false;group.add(inst);
  }}
 }
 if(maxErr>.001)throw Error("Actual instance root transform mismatch");const after=terrainSig(terrainMeshes);if(before!==after)throw Error('Original path/contact terrain changed');
 let sig=2166136261;for(const r of rows)for(const v of [r.x,r.y,r.z,r.h,r.turn])sig=Math.imul(sig^Math.round(v*1000),16777619);
 const stats={version:WOODLAND_CONTINUITY,seed,sourceCount:loaded.rows.length,actualRoots:rows.length,existingRoots,farRoots,deepTrailRoots,types,botanicalTriangles:triangles,ridgeVertices:ridge.vertices,ridgeTriangles:ridge.triangles,groundRayCount:rows.length,rootError:maxErr,minLaneExtentClear:minClear,minLowLaneClear:minLowClear,minOriginExtentClear:minOrigin,originalTerrainBefore:before,originalTerrainAfter:after,noCastShadow:true,localGroups:groups,layoutHash:(sig>>>0).toString(16).padStart(8,'0')};
 function setVisible(on){group.visible=!!on;sky.original.visible=!on;return stats;}
 return{group,stats,setVisible,rows};
}
