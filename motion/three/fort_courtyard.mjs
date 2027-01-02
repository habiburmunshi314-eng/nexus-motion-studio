/** Original fictional fortified courtyard with actual modular Poly Haven CC0 architecture. */
const PREFIX='modular_fort_01_';
const FILES=11, MODEL='modular_fort_01_1k.gltf';
export async function loadFort(T,base,pins){
 if(!Array.isArray(pins)||pins.length!==FILES||pins.some(p=>p.slug!=='modular_fort_01'||p.license!=='CC0-1.0'||p.file.includes('..')||!p.url.startsWith('https://dl.polyhaven.org/file/ph-assets/Models/')))throw Error('Unapproved fort asset manifest');
 const files=new Map();
 for(const p of pins){const a=await fetch(base+p.file).then(r=>{if(!r.ok)throw Error('Missing pinned fort '+p.file);return r.arrayBuffer()});const hash=Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256",a)),b=>b.toString(16).padStart(2,'0')).join('');if(a.byteLength!==p.bytes||hash!==p.sha256)throw Error('Changed exact fort '+p.file);files.set(p.file,a);}
 const text=new TextDecoder().decode(files.get(MODEL)),json=JSON.parse(text);
 if([...(json.images??[]),...(json.buffers??[])].some(p=>p.uri&&!files.has(p.uri))||json.animations?.length||json.skins?.length)throw Error('Invalid fort dependencies');
 const {GLTFLoader}=await import('three/addons/loaders/GLTFLoader.js'),gltf=await new GLTFLoader().parseAsync(text,base);
 const templates={};let tris=0;
 for(const row of json.nodes.filter(n=>n.mesh!=null)){
  const name=row.name.replace(PREFIX,'');const ob=gltf.scene.getObjectByName(row.name);
  if(!ob)throw Error('Missing original fort module '+name);
  const clone=ob.clone(true);clone.position.set(0,0,0);clone.quaternion.identity();clone.scale.setScalar(1);
  let t=0;clone.traverse(m=>{if(m.isMesh){m.castShadow=true;m.receiveShadow=true;t+=(m.geometry.index?.count??m.geometry.attributes.position.count)/3;if(!m.material.map||!m.material.normalMap||!m.material.roughnessMap)throw Error('Source PBR incomplete '+name);}});
  tris+=t;templates[name]={clone,tris:t};
 }
 if(tris!==28218||Object.keys(templates).length!==22)throw Error('Changed source fort mesh topology '+tris+'/'+Object.keys(templates).length);
 return {templates,tris};
}
function random(s){return()=>{s=Math.imul(s^s>>>15,0x2c1b3c6d);s=Math.imul(s^s>>>12,0x297a2d39);return ((s^s>>>15)>>>0)/2**32;}}
export function buildFort(T,scene,source,{seed=671492,mode='detailed',height=0}={}){
 if(!Number.isInteger(seed)||!['detailed','base'].includes(mode))throw Error('Invalid courtyard seed/mode');
 const group=new T.Group();group.name='fictional-stone-courtyard';scene.add(group);const rows=[],mat=new T.MeshStandardMaterial({color:0x968675,roughness:1}),rng=random(seed);
 function place(name,x,z,yaw,scale=1){
  const ref=source.templates[name];if(!ref)throw Error('Unknown pinned module');
  const clone=ref.clone.clone(true);clone.rotation.y=yaw;clone.scale.setScalar(scale);clone.updateMatrixWorld(true);
  const box=new T.Box3().setFromObject(clone,true),size=box.getSize(new T.Vector3()),c=box.getCenter(new T.Vector3());
  clone.position.set(x-c.x,height-box.min.y-.012,z-c.z);clone.updateMatrixWorld(true);
  if(mode==='detailed')group.add(clone);else{
   const g=new T.Group();g.position.set(x,height+size.y*.5-.012,z);
   if(name.includes('gate')){
    for(const side of [-1,1]){const m=new T.Mesh(new T.BoxGeometry(size.x*.28,size.y,size.z),mat);m.position.x=side*size.x*.36;m.castShadow=m.receiveShadow=true;g.add(m);}const m=new T.Mesh(new T.BoxGeometry(size.x*.44,size.y*.36,size.z),mat);m.position.y=size.y*.32;m.castShadow=m.receiveShadow=true;g.add(m);
   }else{const geo=name==='tower_round'?new T.CylinderGeometry(size.x*.5,size.x*.5,size.y,24):new T.BoxGeometry(size.x,size.y,size.z);const m=new T.Mesh(geo,mat);m.castShadow=m.receiveShadow=true;g.add(m);}
   group.add(g);
  }
  const placed=new T.Box3().setFromObject(clone,true);
  rows.push({name,x,z,yaw,scale,min:placed.min.toArray(),max:placed.max.toArray(),triangles:ref.tris});return clone;
 }
 const depth=10,back=-19.5,sides=14.7,tower=0.70+rng()*.08;
 // Front gate module naturally spans 7.41m along its long axis.
 const gate=place('wall_thin_gate_01',0,depth,Math.PI*.5);
 for(const side of [-1,1]){
  place('wall_thin_straight_04',side*7.40,depth,Math.PI*.5);
  place('wall_thin_straight_03',side*14.75,depth,Math.PI*.5);
  place('wall_thick_straight_01',side*sides,2.58,0);
  place('wall_thin_straight_01',side*sides,-12.05,Math.PI);
  place('tower_round',side*sides,depth,0,tower);
  place('tower_round',side*sides,back,0,tower);
 }
 for(let i=-1;i<=1;i++)place(i%2===0?'wall_walkway_straight_01':'wall_thin_straight_01',i*14.79,back,Math.PI*.5);
 scene.updateMatrixWorld(true);
 // Gate doorway is mesh geometry, not a decorative texture. Test only actual source gate before camera placement.
 const ray=new T.Raycaster(new T.Vector3(),new T.Vector3(0,0,-1));let aperture=0;
 for(const x of [-1,-.5,0,.5,1])for(const y of [1,1.65,2.1]){ray.ray.origin.set(x,y,depth+5);ray.far=9;const hits=ray.intersectObject(gate,true);if(!hits.length)aperture++;}
 if(aperture<12)throw Error('Actual gate aperture too narrow '+aperture+'/15');
 return {group,rows,stats:{version:'modular-fort-courtyard-v1',fixtures:rows.length,triangles:rows.reduce((s,r)=>s+r.triangles,0),aperture,sourceTriangles:source.tris,halfWidth:sides,gateDepth:depth,ground:height}};
}
export function fortCamera(seed,view,p){
 const a=[{eye:[4,2.7,22],target:[0,3.8,9]},{eye:[0,2.1,15],target:[0,3,-5]},{eye:[7,12,2],target:[-5,3,-15]}][view];
 if(!a||!Number.isFinite(p))throw Error('Invalid fort camera');
 return {eye:[a.eye[0]+.6*p,a.eye[1]+.1*p,a.eye[2]-.9*p],target:a.target};
}
