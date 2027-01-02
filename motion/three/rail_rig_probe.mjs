import * as T from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {KTX2Loader} from 'three/addons/loaders/KTX2Loader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const renderer=new T.WebGLRenderer({antialias:false});const ktx=new KTX2Loader().setTranscoderPath('./vendor/node_modules/three/examples/jsm/libs/basis/').detectSupport(renderer),loader=new GLTFLoader().setKTX2Loader(ktx).setMeshoptDecoder(MeshoptDecoder);
const rows=[],p=new T.Vector3(),m=new T.Matrix4();
for(const name of ['steam-locomotive','steam-tender']){
 const source=await fetch('./assets/rail/'+name+'.glb').then(r=>r.arrayBuffer());
 const {scene}=await loader.parseAsync(source,'./assets/rail/');scene.updateMatrixWorld(true);
 scene.traverse(o=>{if(!/^(driver|wheelset)_[0-9]+$/.test(o.name))return;
  const inv=o.matrixWorld.clone().invert(),points=[];
  o.traverse(mesh=>{if(!mesh.isMesh||!mesh.name.includes('_mesh'))return;const a=mesh.geometry.attributes.position;m.multiplyMatrices(inv,mesh.matrixWorld);for(let i=0;i<a.count;i++){p.fromBufferAttribute(a,i).applyMatrix4(m);points.push(p.toArray());}});
  const bands=[];for(const x of [.683,.7,.715,.73,.745,.76,.775,.79,.805,.82,.835,.85]){let max=0,min=100,ct=0;for(const [px,y,z] of points){if(Math.abs(Math.abs(px)-x)>.017)continue;const r=Math.hypot(y,z);if(r<.3)continue;max=Math.max(max,r);min=Math.min(min,r);ct++;}if(ct)bands.push({x,ct,max,min});}
  const contacts=[],ray=new T.Raycaster(new T.Vector3(),new T.Vector3(0,1,0));const center=o.getWorldPosition(new T.Vector3());let wheelMeshes=[];o.traverse(q=>{if(q.isMesh&&q.name.includes('_mesh'))wheelMeshes.push(q);});const orig=o.rotation.x;
for(let i=0;i<12;i++){o.rotation.x=i*(Math.PI/6);o.updateMatrixWorld(true);for(const x of [-.75,.75]){ray.ray.origin.set(center.x+x,-.1,center.z);const hit=ray.intersectObjects(wheelMeshes,false)[0];contacts.push({x,angle:o.rotation.x,y:hit?.point.y??null});}}o.rotation.x=orig;o.updateMatrixWorld(true);
rows.push({model:name,name:o.name,points:points.length,bands,contacts});
 });
}
ktx.dispose();window.result=rows;window.ready=true;
