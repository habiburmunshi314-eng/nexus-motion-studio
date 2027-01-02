import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {KTX2Loader} from 'three/addons/loaders/KTX2Loader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
/** Original placement and deterministic canopy texture bake. Only exact
 * official CC0 Tevy assets. No downloaded background, sound or other media. */
export async function addLicensed(T,renderer,scene,world,seed,{root='./assets/',pinsURL='./assets/pins.json',transcoder='/nexus_motion_quality/motion/three/vendor/node_modules/three/examples/jsm/libs/basis/'}={}){
 const pins=await fetch(pinsURL).then(r=>r.json()),ktx=new KTX2Loader().setTranscoderPath(transcoder).detectSupport(renderer),loader=new GLTFLoader().setKTX2Loader(ktx).setMeshoptDecoder(MeshoptDecoder),cache=new Map();
 const expected=['bamboo-clump:2','banana-plant:1','long-hanging-vine:1','split-leaf-monstera:1','strangler-fig:1','strangler-fig:2','tree-fern:1','tree-fern:2'];
 if(pins.length!==8||pins.map(r=>r.slug+':'+r.lod).sort().join(',')!==expected.join(','))throw Error('Unexpected tropical asset manifest');
 await MeshoptDecoder.ready;
 for(const r of pins){
  if(r.license!=='CC0-1.0'||r.file!==r.slug+'-lod'+r.lod+'.glb'||r.path!==('/models/'+r.slug+'/v1/lod'+r.lod+'.glb'))throw Error('Invalid Tevy provenance');
  let b=await fetch(root+r.file).then(r=>{if(!r.ok)throw Error('Missing exact plant');return r.arrayBuffer()});let sha=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),x=>x.toString(16).padStart(2,'0')).join('');if(b.byteLength!==r.bytes||sha!==r.sha256)throw Error('Asset differs');
  let gltf=await loader.parseAsync(b,root);if(gltf.animations.length)throw Error('Unexpected source animation');
  gltf.scene.updateMatrixWorld(true);let bounds=new T.Box3().setFromObject(gltf.scene,true),size=bounds.getSize(new T.Vector3()),meshes=[];let tri=0;
  gltf.scene.traverse(o=>{if(o.isMesh){meshes.push(o);tri+=(o.geometry.index?.count??o.geometry.attributes.position.count)/3;}});
  if(tri!==r.triangles||Math.abs(size.y-r.dimensions.y)>r.dimensions.y*.25)throw Error('Model mismatch '+r.file);
  cache.set(r.slug+':'+r.lod,{meshes,size,bounds,tri,r,rows:[]});
 }
 let rng=(()=>{let x=seed>>>0;return()=>{x=(Math.imul(1664525,x)+1013904223)>>>0;return x/4294967296;};})();
 let anchors=[],realCount=0,triangles=0,stemSupports=0,trees=[],shadowed=0,actualVines=[];
 function allowed(x,z,rad){return Math.abs(x-world.field.riverX(z))>world.field.riverWidth(z)+rad+3;}
 function matrix(proto,x,y,z,h,turn){let scale=h/proto.size.y,o=new T.Object3D();o.position.set(x,y-proto.bounds.min.y*scale,z);o.rotation.y=turn;o.scale.setScalar(scale);o.updateMatrix();return o.matrix.clone();}
 function add(k,x,z,h,treeRoot=null){let proto=cache.get(k);if(!proto)throw Error('No asset '+k);let y=treeRoot??world.ground(x,z),mat=matrix(proto,x,y,z,h,rng()*6.283);proto.rows.push({mat,x,z});triangles+=proto.tri;realCount++;if(treeRoot===null)anchors.push([x,y,z]);else stemSupports++;return mat;}
 // Spacing and exclusion use actual terrain and river corridor, not blind
 // random drops. Preserve near high detail in left/right foreground.
 let planned=0;
 for(let j=0;j<2400&&trees.length<98;j++){
  let z=-147+rng()*248,x=(rng()-.5)*225,h=18+rng()*11,near=z>4&&Math.abs(x)<95;
  const rad=near?10:8.6;if(!allowed(x,z,rad*.45)||trees.some(t=>Math.hypot(t.x-x,t.z-z)<rad))continue;
  let k='strangler-fig:'+(near&&planned<10?1:2);if(near&&planned<10)planned++;
  const treeMat=add(k,x,z,h),y=world.ground(x,z);trees.push({x,z,h,y,k});
  if(k.endsWith(':1')&&actualVines.length<10){
   const proto=cache.get(k),M=new T.Matrix4();
   // Select real surface intersections inside the tree; no unsupported vines.
   let hit=null;
   for(let r=0;r<5&&!hit;r++){
    const a=r*1.256+1.2,hp=y+h*(.40+.09*r),rv=new T.Vector3(Math.cos(a),0,Math.sin(a));
    const rr=new T.Raycaster(new T.Vector3(x+rv.x*6,hp,z+rv.z*6),rv.clone().negate(),0,7);
    const hits=[];
    for(let mesh of proto.meshes){let clone=new T.Mesh(mesh.geometry,mesh.material);clone.matrixAutoUpdate=false;clone.matrixWorld.copy(M.multiplyMatrices(treeMat,mesh.matrixWorld));hits.push(...rr.intersectObject(clone,false));}
    hits.sort((a,b)=>a.distance-b.distance);if(hits[0])hit=hits[0].point;
   }
   if(hit){let len=Math.min(4.5,hit.y-world.ground(hit.x,hit.z)-.5);if(len>1.8){add('long-hanging-vine:1',hit.x,hit.z,len,hit.y-len);actualVines.push(hit.toArray());}}
  }
 }
 if(trees.length<80||actualVines.length<3)throw Error('Near vegetation/vines sparse '+trees.length+' '+actualVines.length);
 // Understory clustered by side; these represent generic modern plant forms
 // for fictional rainforest illustration, not paleobotanical exactness.
 let used=0,places=[];
 for(let j=0;j<600&&used<52;j++){
  let x=(rng()-.5)*158,z=-25+rng()*118;
  if(!allowed(x,z,3)||places.some(p=>Math.hypot(p[0]-x,p[1]-z)<4.2)||trees.some(p=>Math.hypot(p.x-x,p.z-z)<2.0))continue;
  let k=used%4;if(k===0)add('tree-fern:'+(used<16?1:2),x,z,4.4+rng()*3);else if(k===1)add('banana-plant:1',x,z,3+rng()*1.8);else if(k===2)add('bamboo-clump:2',x,z,4+rng()*2);else add('split-leaf-monstera:1',x,z,1+rng());used++;places.push([x,z]);
 }
 // Local batches improve real renderer frustum culling, rather than one
 // scene-wide instance with a massive bounding sphere.
 const M=new T.Matrix4();let groups=0;
 for(const p of cache.values()){
  const buckets=new Map();for(let r of p.rows){let id=Math.floor(r.x/42)+':'+Math.floor(r.z/42),a=buckets.get(id)??[];a.push(r.mat);buckets.set(id,a);}
  for(const [id,mats] of buckets){groups++;for(const o of p.meshes){
   const im=new T.InstancedMesh(o.geometry,o.material,mats.length);mats.forEach((m,i)=>im.setMatrixAt(i,M.multiplyMatrices(m,o.matrixWorld)));im.instanceMatrix.needsUpdate=true;im.computeBoundingSphere();im.receiveShadow=true;im.castShadow=false;scene.add(im);
  }}
 }
 let err=0,contactCount=0;const ray=new T.Raycaster(new T.Vector3(),new T.Vector3(0,-1,0));for(let j=0;j<anchors.length;j+=3){let [x,y,z]=anchors[j];ray.ray.origin.set(x,2000,z);let h=ray.intersectObject(world.mesh,false)[0];if(!h)throw Error('No actual vegetation ground');err=Math.max(err,Math.abs(h.point.y-y));contactCount++;}
 if(err>.001)throw Error('Licensed root contact mismatch');
 // Bake actual fig foliage as repeatable tile to sample on the distant 3D
 // canopy; no third-party screenshot. Periodic tree centers repeat across
 // all four tile edges, so edge crowns match when the texture tiles.
 const source=cache.get('strangler-fig:1'),tile=38,bakeSeed=(seed^0x5253)>>>0;
 let brng=(()=>{let x=bakeSeed;return()=>{x=(Math.imul(1664525,x)+1013904223)>>>0;return x/4294967296;};})();
 const bakeScene=new T.Scene();bakeScene.background=new T.Color(0x173c1d);bakeScene.add(new T.HemisphereLight(0xe2edd4,0x1e361c,1.55));const sun=new T.DirectionalLight(0xfff3ca,2.4);sun.position.set(-24,70,-22);bakeScene.add(sun);
 const bakeCamera=new T.OrthographicCamera(-tile/2,tile/2,tile/2,-tile/2,.1,180);bakeCamera.position.set(0,100,0);bakeCamera.up.set(0,0,-1);bakeCamera.lookAt(0,0,0);
 let bakeInstances=0;
 for(let j=0;j<12;j++){
  const x=(j%4)*tile/4-tile/2+(brng()-.5)*4,z=Math.floor(j/4)*tile/3-tile/2+(brng()-.5)*5,h=16+brng()*10,turn=brng()*6.283;
  for(let dx of [-tile,0,tile])for(let dz of [-tile,0,tile]){
   if(Math.abs(x+dx)>tile/2+12||Math.abs(z+dz)>tile/2+12)continue;let matrix0=matrix(source,x+dx,0,z+dz,h,turn);const group=new T.Group();group.matrixAutoUpdate=false;group.matrix.copy(matrix0);
   for(const o of source.meshes){let mesh1=new T.Mesh(o.geometry,o.material);mesh1.matrixAutoUpdate=false;mesh1.matrix.copy(o.matrixWorld);group.add(mesh1);}bakeScene.add(group);bakeInstances++;
  }
 }
 const prev=renderer.getRenderTarget(),prevTone=renderer.toneMapping,prevExposure=renderer.toneMappingExposure;
 const rt=new T.WebGLRenderTarget(384,384,{depthBuffer:true,minFilter:T.LinearMipmapLinearFilter,magFilter:T.LinearFilter,generateMipmaps:true});
 rt.texture.wrapS=rt.texture.wrapT=T.RepeatWrapping;
 renderer.setRenderTarget(rt);renderer.toneMapping=T.NoToneMapping;renderer.toneMappingExposure=1;renderer.render(bakeScene,bakeCamera);renderer.setRenderTarget(prev);renderer.toneMapping=prevTone;renderer.toneMappingExposure=prevExposure;
 world.setFoliageBake(rt.texture);
 // Keep target alive for use by world material; all source meshes reused.
 world.canopy.userData.foliageTarget=rt;
 // Exact fig silhouette LOD: a distant-only fixed-direction impostor representation
 // rendered from the verified fig itself at three authored orientations, no stock
 // image, no camera-facing billboards. Near actual meshes are untouched.
 const silhouetteSource=cache.get('strangler-fig:1'),span=29;
 const createSilhouette=(angle,overhead=false)=>{
  const bs=new T.Scene();bs.add(new T.HemisphereLight(0xe2edd4,0x344625,1.3));const sl=new T.DirectionalLight(0xfff1ce,2.8);sl.position.set(-24,45,19);bs.add(sl);
  for(const o of silhouetteSource.meshes){const m=new T.Mesh(o.geometry,o.material);m.matrixAutoUpdate=false;m.matrix.copy(o.matrixWorld);bs.add(m);}
  const bc=new T.OrthographicCamera(-span/2,span/2,span/2,-span/2,.1,130),center=silhouetteSource.bounds.getCenter(new T.Vector3());
  if(overhead){bc.position.copy(center).add(new T.Vector3(0,60,0));bc.up.set(0,0,-1);}else bc.position.copy(center).add(new T.Vector3(Math.cos(angle)*55,4.5,Math.sin(angle)*55));
  bc.lookAt(center);
  const old=renderer.getRenderTarget(),oldA=renderer.getClearAlpha(),oldC=renderer.getClearColor(new T.Color()).clone(),oldTM=renderer.toneMapping;
  const rt0=new T.WebGLRenderTarget(192,192,{depthBuffer:true,minFilter:T.LinearMipmapLinearFilter,magFilter:T.LinearFilter,generateMipmaps:true});
  renderer.setClearColor(0x000000,0);renderer.toneMapping=T.NoToneMapping;renderer.setRenderTarget(rt0);renderer.clear();renderer.render(bs,bc);renderer.setRenderTarget(old);renderer.setClearColor(oldC,oldA);renderer.toneMapping=oldTM;return rt0;
 };
 const dirs=[0,Math.PI/3,Math.PI*2/3],cards=dirs.map(a=>createSilhouette(a));
 world.canopy.userData.silhouetteTargets=cards;
 const distant=[],tmp=new T.Object3D(),green0=new T.Color();
 let drng=(()=>{let x=(seed^0x266ae4)>>>0;return()=>{x=(Math.imul(1664525,x)+1013904223)>>>0;return x/4294967296;};})();
 // Jittered nonuniform band; roots remain on verified geometry. Far beyond
 // 1600m the continuous canopy itself supplies boundary and dense detail.
 let candidate=0;for(let z=-1550;z<-133;z+=z<-700?18:12.5)for(let x=-690;x<690;x+=z<-700?18:12.5){
  let xx=x+(drng()-.5)*16,zz=z+(drng()-.5)*16;
  if(world.cover(xx,zz)<.45||drng()<.18)continue;let y=world.ground(xx,zz),h=16+drng()*17;
  if(world.canopyH(xx,zz)>y+h-2)h=Math.min(38,world.canopyH(xx,zz)-y+3+drng()*5);
  let scale=h/silhouetteSource.size.y,angle=drng()*Math.PI*2;
  distant.push({x:xx,z:zz,y,h,scale,angle,k:Math.floor(drng()*3),v:.78+drng()*.18});candidate++;
 }
 let distantTriangles=0;const plane=new T.PlaneGeometry(span,span);
 for(let k=0;k<cards.length;k++){
  // Fixed directional impostors face nominal vista center, not camera per
  // frame. All roots and perspective remain in world space; no crossed-card
  // edge lines. Alpha edge correction undoes black-target mipmap bleed.
  const mat=new T.MeshBasicMaterial({map:cards[k].texture,side:T.DoubleSide,alphaTest:.55,alphaToCoverage:true,depthWrite:true,transparent:false,fog:true});
  mat.onBeforeCompile=s=>{s.fragmentShader=s.fragmentShader.replace('#include <map_fragment>',`vec4 f0=texture2D(map,vMapUv);f0.rgb=min(vec3(1.),f0.rgb/max(.01,f0.a));diffuseColor*=f0;`);};mat.customProgramCacheKey=()=> 'tropical-distant-fig-impostor-v53';
  const buckets=new Map();for(const r of distant){if(r.k!==k)continue;let name=Math.floor(r.x/180)+':'+Math.floor(r.z/180),rows=buckets.get(name)??[];rows.push(r);buckets.set(name,rows);}
  for(const rows of buckets.values()){
   const im=new T.InstancedMesh(plane,mat,rows.length);rows.forEach((r,i)=>{
    tmp.position.set(r.x,r.y+r.h*.50,r.z);const fixedAngle=Math.atan2(-r.x,110-r.z);tmp.rotation.set(0,fixedAngle,0);
    tmp.scale.set(r.scale*(.85+.18*Math.sin(r.angle)),r.scale,r.scale);tmp.updateMatrix();im.setMatrixAt(i,tmp.matrix);
    green0.setRGB(r.v,.83+.17*r.v,r.v*.94);im.setColorAt(i,green0);
   });im.instanceMatrix.needsUpdate=true;im.computeBoundingSphere();scene.add(im);distantTriangles+=rows.length*2;
  }
 }
 let distantProbe=0,distantError=0;for(let i=0;i<distant.length;i+=Math.max(1,Math.floor(distant.length/25))){const p=distant[i];ray.ray.origin.set(p.x,2000,p.z);const hit=ray.intersectObject(world.mesh,false)[0];if(!hit)throw Error('Distant foliage anchor outside mesh');distantError=Math.max(distantError,Math.abs(hit.point.y-p.y));distantProbe++;}
 if(distantError>.001||distant.length<1000)throw Error('Distant foliage proof failed');
 ktx.dispose();return {realCount,licensedTriangles:triangles,licensedGroundProbes:contactCount,licensedMaxAnchorError:err,vineSupports:actualVines.length,sourceCount:pins.length,localMeshGroups:groups,figTrees:trees.length,understory:used,foliageBakeSize:384,bakeInstances,distantFoliageCards:distant.length,distantTreeRoots:distant.length,distantFoliageTriangles:distantTriangles,distantGroundProbes:distantProbe,distantMaxGroundError:distantError,silhouetteBakes:cards.length};
}
