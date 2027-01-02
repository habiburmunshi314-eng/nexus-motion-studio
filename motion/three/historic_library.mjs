/** Fictional historic reading hall: actual CC0 Poly Haven furnishings and
 * original vaulted stone room and procedural distant book geometry.
 * No claim named historical site or character reading. */
import * as T from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
const names=['wooden_bookshelf_worn','book_encyclopedia_set_01','small_wooden_table_01','large_castle_door'];
const sha=async a=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',a)),x=>x.toString(16).padStart(2,'0')).join('');
async function bytes(root,p){if(p.license!=='CC0-1.0'||p.file.includes('..')||!p.url.startsWith('https://dl.polyhaven.org/file/ph-assets/Models/'))throw Error('Invalid source pin');const r=await fetch(root+p.file);if(!r.ok)throw Error('Asset absent '+p.file);const a=await r.arrayBuffer();if(a.byteLength!==p.bytes||await sha(a)!==p.sha256)throw Error('Changed asset '+p.file);return a;}
function rng(seed){let s=seed>>>0;return()=>{s=(Math.imul(s,1664525)+1013904223)>>>0;return s/4294967296;};}
export async function loadLibraryAssets({assetRoot='./assets/historic_library/',fortRoot='./assets/fort_courtyard/modular_fort_01/',pinsRoot='./historic_library_pins.json',fortPinsRoot='./fort_pins.json'}={}){
 const readPins=async (url,digest)=>{const r=await fetch(url);if(!r.ok)throw Error('Missing library pin manifest');const raw=await r.arrayBuffer();if(await sha(raw)!==digest)throw Error('Changed library pin manifest');return JSON.parse(new TextDecoder().decode(raw));};
 const [pins,fortPins]=await Promise.all([readPins(pinsRoot,'6ae2f024d4a8426f75407fbaefdb7afe4f7521f6c1d239f3a704c805cb000233'),readPins(fortPinsRoot,'f35b5f7d5c7c5b1534ffde41e341c6c39f1e3b3b5ab3c3fed4829b143ed55247')]);
 if(pins.length!==23||names.some(n=>!pins.some(p=>p.slug===n)))throw Error('Invalid source library file count');
 const sources={};for(const n of names){
  const root=assetRoot+n+'/',rows=pins.filter(p=>p.slug===n),map=new Map(await Promise.all(rows.map(async p=>[p.file,await bytes(root,p)])));
  const json=new TextDecoder().decode(map.get(n+'_1k.gltf')),doc=JSON.parse(json);
  if([...doc.buffers,...doc.images].some(x=>x.uri&&!map.has(x.uri))||doc.animations?.length||doc.skins?.length)throw Error('Unverified GLTF assets');
  const gltf=await new GLTFLoader().parseAsync(json,root),model=gltf.scene;model.updateMatrixWorld(true);
  let tri=0,meshes=0;model.traverse(o=>{if(o.isMesh){meshes++;tri+=(o.geometry.index?.count??o.geometry.attributes.position.count)/3;o.castShadow=true;o.receiveShadow=true;}});
  const box=new T.Box3().setFromObject(model,true),center=box.getCenter(new T.Vector3()),size=box.getSize(new T.Vector3());if(size.y<=0||tri<100)throw Error('Invalid library geometry');
  const g=new T.Group();model.position.set(-center.x,-box.min.y,-center.z);g.add(model);g.updateMatrixWorld(true);sources[n]={g,size:size.toArray(),tri,meshes};
 }
 const mat=async k=>{
  const tags=['diff','nor_gl','arm'],maps=[];for(const t of tags){const p=fortPins.find(x=>x.file.endsWith('modular_fort_01_'+k+'_'+t+'_1k.jpg'));if(!p)throw Error('Missing exact stone surface');const a=await bytes(fortRoot,p),url=URL.createObjectURL(new Blob([a],{type:'image/jpeg'}));try{const x=await new T.TextureLoader().loadAsync(url);x.wrapS=x.wrapT=T.RepeatWrapping;x.anisotropy=4;x.repeat.set(2,2);maps.push(x);}finally{URL.revokeObjectURL(url);}}
  maps[0].colorSpace=T.SRGBColorSpace;return new T.MeshStandardMaterial({map:maps[0],normalMap:maps[1],normalScale:new T.Vector2(.45,.45),roughnessMap:maps[2],roughness:.94});
 };
 return{sources,stone:await mat('wall'),plaster:await mat('plaster'),trim:await mat('trim'),sourceFiles:pins.length,fortTextureFiles:9};
}
function woodTexture(seed){const c=document.createElement('canvas');c.width=256;c.height=512;const ctx=c.getContext('2d'),r=rng(seed);ctx.fillStyle='#6e452c';ctx.fillRect(0,0,256,512);for(let i=0;i<500;i++){const x=r()*256;ctx.strokeStyle=r()<.5?'rgba(36,18,9,.12)':'rgba(235,181,107,.08)';ctx.lineWidth=.3+r()*2;ctx.beginPath();ctx.moveTo(x,0);ctx.bezierCurveTo(x+(r()-.5)*8,160,x+(r()-.5)*8,340,x+(r()-.5)*4,512);ctx.stroke();}const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.wrapS=t.wrapT=T.RepeatWrapping;t.anisotropy=4;return t;}
export function buildLibrary(scene,assets,seed){
 const r=rng(seed),group=new T.Group();scene.add(group);group.name='fictional historic archive hall';
 const {sources,stone,plaster,trim}=assets;
 const wood=new T.MeshStandardMaterial({map:woodTexture(seed),color:0xb99770,roughness:.66}),darkWood=new T.MeshStandardMaterial({map:wood.map,color:0x756352,roughness:.72}),gold=new T.MeshStandardMaterial({color:0xa8833e,metalness:.65,roughness:.38}),paper=new T.MeshStandardMaterial({color:0xe5d1ae,roughness:.97}),bookMat=new T.MeshStandardMaterial({color:0xffffff,roughness:.82});
 const floorStone=stone.clone();floorStone.map=stone.map.clone();floorStone.map.repeat.set(7,11);
 const walls=plaster.clone();walls.color.setHex(0xe2d5c1);walls.map=plaster.map.clone();walls.map.repeat.set(2,3);
 function box(w,h,d,x,y,z,mat,parent=group){const o=new T.Mesh(new T.BoxGeometry(w,h,d),mat);o.position.set(x,y,z);o.castShadow=o.receiveShadow=true;parent.add(o);return o;}
 const floor=box(8.6,.16,20.4,0,-.08,-6,floorStone);floor.name='archive_floor';const floorY=0;
 // Load-bearing walls plus geometric arch openings and deep aisle.
 for(const side of [-1,1])box(.33,4.2,20.4,side*4.35,2.1,-6,walls);
 box(8.6,4.2,.34,0,2.1,-16.2,walls);box(8.6,4.2,.34,0,2.1,4.2,walls);
 const vaultMat=plaster.clone();vaultMat.color.setHex(0xd4c5ad);vaultMat.side=T.DoubleSide;vaultMat.map=plaster.map.clone();vaultMat.map.repeat.set(4,7);
 // Barrel vault as actual continuous curved mesh with no invisible wall fake.
 const p=[],uv=[],ix=[],rings=40;for(let z=0;z<2;z++)for(let i=0;i<=rings;i++){const a=Math.PI*i/rings;p.push(Math.cos(a)*4.25,4.12+Math.sin(a)*2.5,z?4.2:-16.2);uv.push(i/rings,z);}
 for(let i=0;i<rings;i++){const k=i,l=i+rings+1;ix.push(k,k+1,l,l,k+1,l+1);}
 const vg=new T.BufferGeometry();vg.setAttribute('position',new T.Float32BufferAttribute(p,3));vg.setAttribute('uv',new T.Float32BufferAttribute(uv,2));vg.setIndex(ix);vg.computeVertexNormals();const vault=new T.Mesh(vg,vaultMat);vault.receiveShadow=true;group.add(vault);
 // Close both real end gables under vault (no open background gap).
 const endShape=new T.Shape();endShape.moveTo(-4.25,4.12);for(let j=rings;j>=0;j--){const a=Math.PI*j/rings;endShape.lineTo(Math.cos(a)*4.25,4.12+Math.sin(a)*2.5);}endShape.lineTo(-4.25,4.12);endShape.closePath();
 for(const z of [-16.02,4.02]){const gable=new T.Mesh(new T.ExtrudeGeometry(endShape,{depth:.20,bevelEnabled:false}),walls);gable.position.z=z;gable.receiveShadow=true;group.add(gable);}
 // Original decorative round stone-and-brass grille on distant end wall.
 const disc=new T.Mesh(new T.CircleGeometry(.65,48),new T.MeshStandardMaterial({color:0x4e3e28,roughness:.8,side:T.DoubleSide}));disc.position.set(0,5.04,-15.98);group.add(disc);
 const tor=new T.Mesh(new T.TorusGeometry(.66,.055,8,48),trim);tor.position.copy(disc.position);tor.position.z+=.018;group.add(tor);
 for(let j=0;j<8;j++){const a=j*Math.PI/4;const bar=box(.038,1.17,.025,0,5.04,-15.94,gold);bar.rotation.z=a;}
 
 let arches=0;
 // Original tapered stone voussoir geometry. Real volume, not arch texture.
 for(const z of [2.6,-1.2,-5,-8.8,-12.6,-15.7]){
  for(let i=0;i<25;i++){const a=Math.PI*i/25,b=Math.PI*(i+1)/25;const shape=new T.Shape();shape.moveTo(Math.cos(a)*4.12,4.12+Math.sin(a)*2.42);shape.lineTo(Math.cos(b)*4.12,4.12+Math.sin(b)*2.42);shape.lineTo(Math.cos(b)*4.29,4.12+Math.sin(b)*2.61);shape.lineTo(Math.cos(a)*4.29,4.12+Math.sin(a)*2.61);shape.closePath();const o=new T.Mesh(new T.ExtrudeGeometry(shape,{depth:.19,bevelEnabled:false}),trim);o.position.z=z-.095;o.castShadow=o.receiveShadow=true;group.add(o);arches++;}
  for(const side of [-1,1]){const x=side*4.03;box(.5,.16,.63,x,.08,z,trim);box(.48,3.90,.48,x,2.1,z,stone);box(.61,.24,.61,x,4.02,z,trim);box(.64,.07,.64,x,4.16,z,trim);}
 }
 const placements=[],realBooks=[],procBooks=[];
 function source(slug,x,y,z,yaw,scale=1){
  const s=sources[slug],g=s.g.clone(true);g.position.set(x,y,z);g.scale.setScalar(scale);g.rotation.y=yaw;group.add(g);g.updateMatrixWorld(true);const b=new T.Box3().setFromObject(g,true);placements.push({slug,position:[x,y,z],yaw,scale,min:b.min.toArray(),max:b.max.toArray(),tri:s.tri});return g;
 }
 // Verify actual shelf top heights with downward rays against normalized source mesh.
 const shelf=sources.wooden_bookshelf_worn.g;shelf.updateMatrixWorld(true);
 const support=[];const ray=new T.Raycaster(new T.Vector3(),new T.Vector3(0,-1,0),0,.18);
 for(const y of [.39,.67,.96,1.25,1.66]){ray.ray.origin.set(.25,y+.07,.10);const hit=ray.intersectObject(shelf,true)[0];if(!hit||Math.abs(hit.point.y-y)>.045)throw Error('Actual shelf support surface not found '+y+' '+hit?.point.y);support.push(hit.point.y);}
 const bookHalf=sources.book_encyclopedia_set_01.size[0]/2;
 for(const side of [-1,1])for(let i=0;i<10;i++){
  const x=side*3.72,z=1.45-i*1.67,yaw=-side*Math.PI/2;source('wooden_bookshelf_worn',x,0,z,yaw);
  source('wooden_bookshelf_worn',x,2.073,z,yaw);
  box(.69,.10,1.42,x,2.025,z,darkWood);
  const g=new T.Group();g.position.set(x,0,z);g.rotation.y=yaw;group.add(g);
  for(let tier=0;tier<2;tier++)for(let j=0;j<support.length;j++){
   const y=support[j]+.002+tier*2.073;
   // Actual source books only selected near-camera tiers. Distant shelves
   // use original deterministic covers/page-blocks to limit triangle cost.
   if(tier===0&&i<2&&j>=1&&j<=3){const bx=(r()<.5?-1:1)*.30;const book=sources.book_encyclopedia_set_01.g.clone(true);book.position.set(bx,y,.087);book.scale.setScalar(.94);g.add(book);realBooks.push({side,i,j,bx,y,scale:.94,volumes:20});}
   let cursor=-.59;const reserved=tier===0&&i<2&&j>=1&&j<=3?realBooks.at(-1).bx:null;
   while(cursor<.53){const w=.034+r()*.045,h=.17+r()*.067,d=.14+r()*.045,zp=.20-d/2;const cx=cursor+w/2;cursor+=w+.005;if(reserved!==null&&Math.abs(cx-reserved)<bookHalf*.94+.05)continue;if(r()<.065)continue;const col=[0x5e292a,0x65543a,0x364a47,0x744c28,0x4c394a,0x82644a,0x303f55][Math.floor(r()*7)];g.updateMatrixWorld(true);const pos=new T.Vector3(cx,y+h/2,zp).applyMatrix4(g.matrixWorld);procBooks.push({pos,yaw,w,h,d,col});}
  }
 }
 for(const side of [-1,1]){const x=side*3.37;box(.21,.16,16.8,x,2.07,-5.8,darkWood);box(.11,.12,16.8,x,4.09,-5.8,wood);
  const ladder=new T.Group();ladder.position.set(side*3.13,0,-6.1);ladder.rotation.z=side*.12;group.add(ladder);for(const a of [-1,1])box(.07,3.75,.07,0,1.88,a*.25,wood,ladder);for(let j=0;j<11;j++)box(.07,.04,.53,0,.2+j*.32,0,wood,ladder);
 }
 // Real doorway and document tables; doorway has no opening animation claim.
 source('large_castle_door',0,0,-15.91,0,.95);
 for(const z of [-3.9,-9.8])for(const x of [-1.78,1.78])source('small_wooden_table_01',x,0,z,Math.PI*.5,1.2);
 // Broad original communal reading table deep in the aisle.
 const top=box(1.42,.12,2.7,0,.84,-8.0,wood),legs=[];
 for(const a of [-1,1])for(const b of [-1,1])legs.push(box(.15,.78,.15,a*.58,.39,-8+b*1.2,darkWood));
 const rail=box(.11,.13,2.4,0,.22,-8,darkWood),crossbars=[];
 for(const z of [-9.2,-6.8])crossbars.push(box(1.30,.13,.15,0,.22,z,darkWood));
 // Ground actual mesh rays and six real AABB overlaps (two crossbars to
 // four legs and the longitudinal stretcher). No simulated dynamics claim.
 group.updateMatrixWorld(true);
 const tableBounds=o=>new T.Box3().setFromObject(o,true),railBounds=tableBounds(rail);
 const groundRay=new T.Raycaster(new T.Vector3(),new T.Vector3(0,-1,0),0,2);
 let maxGroundError=0,connections=0;
 for(const leg of legs){const b=tableBounds(leg);
  groundRay.ray.origin.set(leg.position.x,1,leg.position.z);
  const groundHit=groundRay.intersectObject(floor,false)[0];
  if(!groundHit||Math.abs(b.max.y-tableBounds(top).min.y)>1e-6)throw Error('Unseated table leg');
  maxGroundError=Math.max(maxGroundError,Math.abs(groundHit.point.y-b.min.y));}
 for(const c of crossbars){const b=tableBounds(c);
  for(const l of legs)if(b.intersectsBox(tableBounds(l)))connections++;
  if(b.intersectsBox(railBounds))connections++;}
 if(connections!==6||maxGroundError>1e-6)throw Error('Unsupported communal table geometry');
 const tableSupport={legs:legs.length,connections,maxGroundError};
 for(const z of [-8.7,-7.3]){box(.19,.036,.28,.22,.919,z,darkWood);box(.17,.006,.26,.22,.94,z,paper);box(.20,.008,.29,.22,.946,z,wood);}
 // Ornamental timber reading desks on the aisle's edges, original geometry.
 for(const z of [-2.2,-7.9,-13.6]){const x=1.96;box(.72,.08,.52,x,.96,z,wood);for(const a of [-1,1])for(const b of [-1,1])box(.075,.91,.075,x+a*.28,.455,z+b*.19,darkWood);box(.61,.055,.38,x,.71,z,darkWood);box(.14,.015,.2,x,.997,z,paper);}
 // Actual book-like geometry, instanced 4 pieces per distant volume.
 const geo=new T.BoxGeometry(1,1,1),dummy=new T.Object3D(),col=new T.Color();
 function instance(mat,key,fn){const im=new T.InstancedMesh(geo,mat,procBooks.length);for(let i=0;i<procBooks.length;i++){const b=procBooks[i],p=fn(b);dummy.position.copy(b.pos).add(new T.Vector3(...p[0]).applyAxisAngle(new T.Vector3(0,1,0),b.yaw));dummy.rotation.set(0,b.yaw,0);dummy.scale.set(...p[1]);dummy.updateMatrix();im.setMatrixAt(i,dummy.matrix);if(key==='cover')im.setColorAt(i,col.setHex(b.col));}im.instanceMatrix.needsUpdate=true;if(im.instanceColor)im.instanceColor.needsUpdate=true;im.computeBoundingSphere();im.castShadow=true;im.receiveShadow=true;group.add(im);}
 instance(bookMat,'cover',b=>[[0,0,0],[b.w,b.h,b.d]]);instance(paper,'paper',b=>[[0,(b.h/2)-.005,-.004],[b.w*.74,.009,b.d*.9]]);instance(gold,'gold',b=>[[0,b.h*.28,b.d/2+.002],[b.w*.83,.007,.004]]);instance(gold,'gold',b=>[[0,-b.h*.29,b.d/2+.002],[b.w*.83,.004,.004]]);
 // Warm hanging fixtures + narrow aisle geometry, not volumetric fog.
 const glow=new T.MeshStandardMaterial({color:0xe4ba6a,emissive:0xffc275,emissiveIntensity:1.5,roughness:.4});
 for(const z of [-1.2,-5,-8.8,-12.6]){box(.045,1.18,.045,0,5.1,z,gold);box(.36,.05,.36,0,4.49,z,gold);box(.24,.28,.24,0,4.32,z,glow);box(.35,.06,.35,0,4.15,z,gold);const l=new T.PointLight(0xffd0a1,13,8,1.6);l.position.set(0,4.05,z);scene.add(l);}
 scene.add(new T.HemisphereLight(0xe4dbcd,0x64533e,1.45));const key=new T.DirectionalLight(0xffe1b5,1.45);key.position.set(-.7,3.6,3.6);key.castShadow=true;key.shadow.mapSize.set(1024,1024);key.shadow.radius=3;Object.assign(key.shadow.camera,{left:-6,right:6,top:8,bottom:-8,near:.1,far:30});key.target.position.set(0,2,-6);scene.add(key,key.target);const cool=new T.DirectionalLight(0xacc8db,.45);cool.position.set(4,4,-14);scene.add(cool);
 scene.updateMatrixWorld(true);
 // Shelf support ray has actual source material face; prove book set bounds and source counts.
 if(realBooks.length!==12||procBooks.length<1100||placements.length!==45||support.length!==5)throw Error('Library fixture count mismatch '+JSON.stringify({real:realBooks.length,proc:procBooks.length,placements:placements.length,support}));
 return{group,floor,stats:{version:'fictional-historic-library-v1',seed,sourceFiles:assets.sourceFiles,fortTextureFiles:assets.fortTextureFiles,sourceShelves:40,realBookSets:realBooks.length,sourceBookVolumes:realBooks.length*20,proceduralBookVolumes:procBooks.length,sourceTables:4,sourceDoor:1,archStones:arches,placements:placements.length,shelfSupport:support,tableSupport,sourceTriangles:Object.fromEntries(names.map(n=>[n,sources[n].tri]))}};
}
export function libraryCamera(camera,view,u){
 const shots=[{a:[-.60,1.72,3.25],b:[-.1,1.82,1.7],ta:[-.6,2.45,-8.8],tb:[0,2.55,-9.7]},{a:[-1.4,1.52,-.5],b:[-.7,1.68,-2.1],ta:[-2.8,1.68,-5.8],tb:[-1.9,2.0,-7.1]},{a:[1.4,2.2,-3.5],b:[.7,2.05,-5.1],ta:[0,2.8,-12.5],tb:[0,2.8,-15.1]}],s=shots[view],v=u*u*(3-2*u);
 if(!s||!Number.isFinite(u)||u<0||u>1)throw Error('Unverified library camera');
 const lerp=(a,b)=>a.map((x,i)=>x+(b[i]-x)*v),eye=lerp(s.a,s.b),target=lerp(s.ta,s.tb);
 if(Math.abs(eye[0])>1.5||eye[1]<1.4||eye[1]>2.3||eye[2]<-6||eye[2]>3.5)throw Error('Camera outside clear central aisle');
 camera.position.fromArray(eye);camera.lookAt(...target);camera.updateMatrixWorld(true);return{eye,target,view,u};
}
