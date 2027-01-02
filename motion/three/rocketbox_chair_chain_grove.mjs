/** Extra one-world camera-far woodland grove for the chair chain.
 * Uses the same exact pinned source assets and actual terrain ray grounding as the
 * existing CC0 clearing; no new downloadable source or approximate collision plane. */
import * as T from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {KTX2Loader} from 'three/addons/loaders/KTX2Loader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
export async function addChairChainGrove({scene,renderer,pins,assetRoot,basisRoot,exactBytes}){
 // Existing side strips, actual rendered triangulated terrain. All trees stay on
 // camera-far side (negative x), beyond the actor/chair/camera movement envelope.
 const sides=scene.children.filter(o=>o.isMesh&&o.geometry.attributes.position.count===3381);if(sides.length!==2)throw Error('Actual woodland side terrain missing');
 const placements=[[-5.8,-3.5,10.8,.44],[-6.2,.2,12.4,1.6],[-5.0,3.8,11.6,2.6],[-6.4,8.1,13.1,.75],[-5.3,12.5,9.6,1.9],[-9.0,-5.0,13.5,2.8],[-9.6,-1.7,12.0,4.5],[-8.7,4.4,12.8,3.3],[-9.4,10.5,13.8,.9],[-12.8,-3.8,13.4,4.2],[-12.8,2.2,12.2,2.8],[-13.7,7.8,14.4,3.4],[-13.2,14.0,13.7,5.8],[-16.8,-6.2,14.1,.3],[-17.7,.0,13.4,4.0],[-16.4,5.1,15.2,3.9],[-19.1,10.9,14.5,.6],[-16.9,15.4,14.0,2.3]];
 const names=['european-beech-lod1.glb','silver-birch-lod1.glb','scots-pine-lod2.glb'],ray=new T.Raycaster(new T.Vector3(),new T.Vector3(0,-1,0),0,30),ktx=new KTX2Loader().setTranscoderPath(basisRoot).detectSupport(renderer),loader=new GLTFLoader().setKTX2Loader(ktx).setMeshoptDecoder(MeshoptDecoder);await MeshoptDecoder.ready;
 const rows=[];let triangles=0,minClearance=Infinity;const protectedActor=new T.Box3(new T.Vector3(-1.2,0,-3),new T.Vector3(1.2,2.1,1.2)),protectedCamera=new T.Box3(new T.Vector3(2.5,1.2,-6),new T.Vector3(8,2.1,8));const group=new T.Group();group.name='chair-chain-far-grove-v1';scene.add(group);const mat=new T.Matrix4(),obj=new T.Object3D();
 try{for(let j=0;j<names.length;j++){
 const file=names[j],pin=pins.find(p=>p.file==='tevy/'+file);if(pin?.license!=='CC0-1.0')throw Error('Exact CC0 forest pin missing');const gltf=await loader.parseAsync(await exactBytes(assetRoot+'tevy/',{...pin,file}),assetRoot+'tevy/');gltf.scene.updateMatrixWorld(true);let count=0;const meshes=[];gltf.scene.traverse(o=>{if(o.isMesh){meshes.push(o);count+=(o.geometry.index?.count||o.geometry.attributes.position.count)/3;}});if(count!==pin.triangles||gltf.animations.length)throw Error('Far grove exact source mismatch');const places=placements.filter((_,i)=>i%names.length===j).map(([x,z,h,yaw])=>{ray.ray.origin.set(x,20,z);const hit=ray.intersectObjects(sides,false)[0];if(!hit||!Number.isFinite(hit.point.y))throw Error('Far grove terrain support missing');const y=hit.point.y;const s=h/pin.dimensions.y;rows.push({file:pin.file,sha256:pin.sha256,x,y,z,yaw,scale:s,groundPoint:hit.point.toArray()});return{x,y,z,s,yaw};});
 for(const m of meshes){const inst=new T.InstancedMesh(m.geometry,m.material.clone(),places.length);places.forEach(({x,y,z,s,yaw},i)=>{obj.position.set(x,y-.01,z);obj.rotation.set(0,yaw,0);obj.scale.setScalar(s);obj.updateMatrix();mat.multiplyMatrices(obj.matrix,m.matrixWorld);m.geometry.computeBoundingBox();const bb=m.geometry.boundingBox.clone().applyMatrix4(mat);for(const zone of [protectedActor,protectedCamera]){if(bb.intersectsBox(zone))throw Error('Far grove instance bound enters protected actor/camera volume');minClearance=Math.min(minClearance,bb.distanceToPoint(zone.getCenter(new T.Vector3())));}inst.setMatrixAt(i,mat);});inst.instanceMatrix.needsUpdate=true;inst.computeBoundingSphere();inst.receiveShadow=true;inst.castShadow=false;group.add(inst);}triangles+=places.length*count;
 }
 } finally{ktx.dispose();}
 return{groveVersion:'chair-chain-far-grove-v1',trees:rows.length,triangles,protectedVolumeIntersections:0,minimumVolumeCenterDistance:minClearance,placements:rows,license:'CC0-1.0'};
}
