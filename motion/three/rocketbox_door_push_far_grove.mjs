/** Original scenic-positive-Z extension; no actor or door path contact. Exact CC0
 * trees reused, boundary of real rendered terrain sampled before extension. */
import * as T from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {KTX2Loader} from 'three/addons/loaders/KTX2Loader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {exactBytes} from './rocketbox_cast.mjs';
export async function addDoorFarGrove(scene,renderer,assetRoot,basisRoot){
 const strips=scene.children.filter(o=>o.isMesh&&[1449,3381].includes(o.geometry.attributes.position.count));if(strips.length!==3)throw Error('Exact rendered terrain strips not found');
 const grass=strips.find(x=>x.geometry.attributes.position.count===3381).material;
 const ray=new T.Raycaster(new T.Vector3(),new T.Vector3(0,-1,0),0,30);
 const rayY=(x,z,meshes)=>{ray.ray.origin.set(x,20,z);const h=ray.intersectObjects(meshes,false)[0];if(!h)throw Error('Missing actual far terrain support '+x+','+z);return h.point.y;};
 const verts=[],uv=[],inds=[],N=70,M=54,width=70,depth=43,boundary=[];
 for(let i=0;i<=N;i++){const x=-width/2+width*i/N;boundary.push(rayY(x,18-1e-5,strips));}
 for(let j=0;j<=M;j++){const z=18+depth*j/M,t=j/M,blend=t*t*(3-2*t);for(let i=0;i<=N;i++){const x=-width/2+width*i/N;const hill=1.4+1.1*Math.sin(x*.085+z*.057)+.8*Math.cos(z*.11-x*.09);verts.push(x,boundary[i]+blend*Math.max(.15,hill),z);uv.push(x*.25,z*.25);}}
 for(let j=0;j<M;j++)for(let i=0;i<N;i++){const a=j*(N+1)+i,b=a+1,c=a+N+1,d=c+1;inds.push(a,c,b,b,c,d);}
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(verts,3));g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));g.setIndex(inds);g.computeVertexNormals();const far=new T.Mesh(g,grass.clone());far.name='door-far-landscape-v1';far.receiveShadow=true;scene.add(far);scene.updateMatrixWorld(true);
 const pins=await fetch('./rocketbox_environment_pins.json').then(r=>r.json()),names=['european-beech-lod1.glb','silver-birch-lod1.glb','scots-pine-lod2.glb'];
 const ktx=new KTX2Loader().setTranscoderPath(basisRoot).detectSupport(renderer),loader=new GLTFLoader().setKTX2Loader(ktx).setMeshoptDecoder(MeshoptDecoder);await MeshoptDecoder.ready;
 const root=new T.Group();root.name='door-far-grove-v1';scene.add(root);
 const placements=[[-5.2,8.0,11.2,.7],[7.0,10.5,10.7,2.6],[-5.4,9.7,13.2,4.1],[5.0,10.4,11.8,1.2],[-3.4,13.0,10.3,2.9],[4.4,15.4,13.1,.2],[-7.6,11.8,13.6,5.4],[7.4,13.3,14.0,4.4],[-6.2,16.0,14.0,1.1],[8.0,17.2,13.4,3.0],[-3.0,20.6,11.7,.4],[3.7,21.5,12.3,1.8],[-8.1,21.3,13.6,2.5],[8.4,22.1,14.8,4.7],[-1.5,26.6,12.4,2.3],[4.8,28.1,13.7,3.7],[-7.4,29.2,15.1,5.1],[-12.6,25.1,13.4,4.1],[13.7,25.9,15.2,.9],[-4.0,35.7,13.5,2.7],[2.1,34.5,14.8,4.8],[-10.9,34.1,14.7,1.3],[10.5,36.4,13.3,5.4],[-1.6,42.0,15.0,.2],[7.6,45.1,15.5,2.2],[-8.7,46.2,13.9,4.2],[-13.4,45.0,14.8,.8],[14.6,43.8,15.0,3.6],[-4.7,52.0,16.1,1.9],[4.6,51.5,15.8,4.5]];
 const poses=[],o=new T.Object3D(),matrix=new T.Matrix4(),protectedBox=new T.Box3(new T.Vector3(-2.2,0,-4.2),new T.Vector3(2.2,2.25,5.3));let tris=0,nearbyIntersection=0;
 try{for(let k=0;k<names.length;k++){const file=names[k],pin=pins.find(x=>x.file==='tevy/'+file);if(pin?.license!=='CC0-1.0')throw Error('Missing CC0 tree pin');const gltf=await loader.parseAsync(await exactBytes(assetRoot+'tevy/',{...pin,file}),assetRoot+'tevy/');gltf.scene.updateMatrixWorld(true);let tri=0;const meshes=[];gltf.scene.traverse(m=>{if(m.isMesh){meshes.push(m);tri+=(m.geometry.index?.count||m.geometry.attributes.position.count)/3;}});if(tri!==pin.triangles||gltf.animations.length)throw Error('Changed exact tree asset');
 const places=placements.filter((_,i)=>i%3===k).map(([x,z,h,yaw])=>{const y=rayY(x,z,z>=18?[far]:strips),scale=h/pin.dimensions.y;const q={file:pin.file,sha256:pin.sha256,x,y,z,yaw,scale,groundPoint:[x,y,z]};poses.push(q);return q;});
 for(const m of meshes){const inst=new T.InstancedMesh(m.geometry,m.material.clone(),places.length);m.geometry.computeBoundingBox();places.forEach(({x,y,z,yaw,scale},i)=>{o.position.set(x,y-.01,z);o.rotation.set(0,yaw,0);o.scale.setScalar(scale);o.updateMatrix();matrix.multiplyMatrices(o.matrix,m.matrixWorld);const bb=m.geometry.boundingBox.clone().applyMatrix4(matrix);if(bb.intersectsBox(protectedBox))throw Error('Far grove overlap '+JSON.stringify({file,x,z,bb:{min:bb.min.toArray(),max:bb.max.toArray()}}));inst.setMatrixAt(i,matrix);});inst.instanceMatrix.needsUpdate=true;inst.computeBoundingSphere();inst.castShadow=false;inst.receiveShadow=true;root.add(inst);}tris+=tri*places.length;
 }}finally{ktx.dispose();}
 if(nearbyIntersection)throw Error('Far grove enters actor/camera envelope '+nearbyIntersection);
 return {trees:poses.length,treeTriangles:tris,exactGroundedRows:poses,protectedVolumeIntersections:nearbyIntersection,terrainStartZ:18,terrainEndZ:61,boundarySamples:boundary.length,terrainTriangles:inds.length/3,heightMax:Math.max(...verts.filter((_,i)=>i%3===1))};
}
