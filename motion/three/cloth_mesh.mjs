// Renderer-side bridge for NEXUS: no textures/materials imported from source repos.
// Supports any Three.js-compatible double-sided fabric material approved by its caller.
import {createHangingCloth} from './cloth_motion.mjs';
export function createFabricMesh(T,options={},material=null){
 const sim=createHangingCloth(options),geo=new T.BufferGeometry();
 const position=new Float32Array(sim.positions.length),uv=new Float32Array((sim.nx+1)*(sim.ny+1)*2);
 for(let y=0;y<=sim.ny;y++)for(let x=0;x<=sim.nx;x++){const k=2*(y*(sim.nx+1)+x);uv[k]=x/sim.nx;uv[k+1]=1-y/sim.ny;}
 const attr=new T.BufferAttribute(position,3);attr.setUsage(T.DynamicDrawUsage);geo.setAttribute('position',attr);geo.setAttribute('uv',new T.BufferAttribute(uv,2));geo.setIndex(new T.BufferAttribute(sim.triangles,1));
 const mesh=new T.Mesh(geo,material??new T.MeshStandardMaterial({color:0xb59075,roughness:.88,side:T.DoubleSide}));mesh.castShadow=true;mesh.receiveShadow=true;
 let current=-1;
 function seekFrame(n){
  if(!Number.isInteger(n)||n<0||n<current)throw Error('Non-monotonic fabric source-frame');
  current=n;sim.seek(n*4);position.set(sim.positions);attr.needsUpdate=true;geo.computeVertexNormals();geo.computeBoundingSphere();
  let actualGeometryError=0;for(let i=0;i<position.length;i++)actualGeometryError=Math.max(actualGeometryError,Math.abs(position[i]-sim.positions[i]));
  return {...sim.metric(),actualGeometryError,vertices:position.length/3,triangles:geo.index.count/3};
 }
 seekFrame(0);
 return {mesh,seekFrame,sim};
}
