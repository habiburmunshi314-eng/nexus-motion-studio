/** Candidate only: textured MIT fir LOD2 as an explicit alternative for the
 * existing distant conifer groups. Same scatter/root sampler, original
 * broadleaf and Tevy near models untouched. No impostor or external assets.
 * Exact upstream core and mechanical transforms are in vendor_core/.
 */
import {generateFirTreeData} from './vendor/vegetation-fir/trees/fir.mjs';
import {prepareTextureMipmaps} from './vendor/vegetation-fir/textureMipmaps.mjs';
function texture(T,src,alpha=0){
 const prepared=prepareTextureMipmaps(src,alpha,false);
 const t=new T.DataTexture(src.data,src.width,src.height,T.RGBAFormat,T.UnsignedByteType);
 t.colorSpace=T.SRGBColorSpace;t.flipY=false;t.mipmaps=prepared.mipmaps??[];t.generateMipmaps=prepared.mipmaps===undefined;
 t.magFilter=T.LinearFilter;t.minFilter=T.LinearMipmapLinearFilter;t.wrapS=(src.wrapS??src.wrap)==='repeat'?T.RepeatWrapping:T.ClampToEdgeWrapping;t.wrapT=(src.wrapT??src.wrap)==='repeat'?T.RepeatWrapping:T.ClampToEdgeWrapping;t.needsUpdate=true;return t;
}
export function firPrototype(T,seed,variant=0,lod=2){
 if(![0,1,2].includes(lod)||!Number.isInteger(seed))throw Error('Only actual fir mesh LOD0..2 is allowed');
 const data=generateFirTreeData({seed,height:15,leafColor:variant?0x526e4e:0x466446,barkColor:0x918475}),mesh=data.lods[lod];
 const parts=data.parts.slice(0,2);if(mesh.groups.some(g=>g.partIndex>1)||!parts.every(p=>p.texture))throw Error('Unexpected impostor or material');
 const materials=parts.map(p=>new T.MeshStandardMaterial({color:p.colorizesTexture?0xffffff:p.defaultColor,map:texture(T,data.textures[p.texture],p.alphaTest),roughness:p.roughness??.95,alphaTest:p.alphaTest,transparent:false,side:p.name==='leaf'?T.DoubleSide:T.FrontSide,vertexColors:true,flatShading:false}));
 const geometry=new T.BufferGeometry();for(const [name,array,size] of [['position',mesh.positions,3],['normal',mesh.normals,3],['uv',mesh.uvs,2],['color',mesh.colors,3]])geometry.setAttribute(name,new T.BufferAttribute(array,size));
 geometry.setIndex(new T.BufferAttribute(mesh.indices,1));for(const g of mesh.groups)geometry.addGroup(g.start,g.count,g.partIndex);geometry.computeBoundingSphere();geometry.computeBoundingBox();
 let rootMin=Infinity,top=-Infinity,maxRadius=0;for(let i=0;i<mesh.positions.length;i+=3){const [x,y,z]=mesh.positions.subarray(i,i+3);if(![x,y,z].every(Number.isFinite))throw Error('Bad fir vertex');rootMin=Math.min(rootMin,y);top=Math.max(top,y);maxRadius=Math.max(maxRadius,Math.hypot(x,z));}
 const tris=mesh.indices.length/3;
 if(!(rootMin<0&&top>13&&top<16&&maxRadius>2&&maxRadius<12&&tris>100&&tris<1000))throw Error('Unexpected fir mesh bounds');
 // Source fir shape is deliberately broad; narrow its horizontal dimension
 // to 0.55 so mature firs have plausible proportions at 15 m height.
 return {geometry,materials,stats:{tris,vertices:mesh.positions.length/3,top,rootMin,maxRadius,scaledRadius:maxRadius*.55,leafAlpha:parts[1].alphaTest,leafMipLevels:materials[1].map.mipmaps.length,lod,seed}};
}
export function createNaturalFirStands({scene,THREE:T,seed,trail,terrainMeshes,places,growConifer,growTree,scatterStands,terrainGridHeight,minDepth=-120}){
 if(minDepth!==-120)throw Error('Fir stands only verified far scenic route');
 const surface=(x,z)=>terrainGridHeight(terrainMeshes,x,z),rows=scatterStands(seed,surface,trail,places,minDepth);
 if(rows.length<250)throw Error('Distant forest too sparse');
 const group=new T.Group(),obj=new T.Object3D(),color=new T.Color();group.name='nexus-far-natural-fir-v1';let tris=0,firTris=0;
 const conifer=rows.filter(p=>p.species===0),broad=rows.filter(p=>p.species===1);if(conifer.length<10||broad.length<10)throw Error('Missing species');
 const variants=[firPrototype(T,(seed+3841)>>>0,0),firPrototype(T,(seed+4859)>>>0,1)];
 for(let k=0;k<2;k++){
  const list=conifer.filter((p,i)=>i%2===k),proto=variants[k];if(!list.length)throw Error('Empty fir variant');
  const inst=new T.InstancedMesh(proto.geometry,proto.materials,list.length);
  for(let i=0;i<list.length;i++){const p=list[i];obj.position.set(p.x,p.y,p.z);obj.rotation.set(0,p.turn,0);obj.scale.set(p.scale*.55,p.scale,p.scale*.55);obj.updateMatrix();inst.setMatrixAt(i,obj.matrix);inst.setColorAt(i,color.setScalar(p.tone));}
  inst.instanceMatrix.needsUpdate=true;inst.computeBoundingSphere();inst.castShadow=false;inst.receiveShadow=true;group.add(inst);firTris+=proto.stats.tris*list.length;
 }
 tris+=firTris;
 const broadModel=growTree('oak',{seed:(seed+7193)>>>0,detail:'far',density:.8}),wood=new T.MeshStandardMaterial({vertexColors:true,roughness:.96}),leaf=new T.MeshStandardMaterial({vertexColors:true,roughness:.91,side:T.DoubleSide});
 for(const key of ['wood','leaves']){
  const g=broadModel[key],inst=new T.InstancedMesh(g,key==='wood'?wood:leaf,broad.length);
  for(let i=0;i<broad.length;i++){const p=broad[i];obj.position.set(p.x,p.y,p.z);obj.rotation.set(0,p.turn,0);obj.scale.setScalar(p.scale);obj.updateMatrix();inst.setMatrixAt(i,obj.matrix);inst.setColorAt(i,color.setScalar(p.tone));}
  inst.instanceMatrix.needsUpdate=true;inst.computeBoundingSphere();inst.castShadow=false;inst.receiveShadow=true;group.add(inst);tris+=(g.index?.count??g.attributes.position.count)/3*broad.length;
 }
 scene.add(group);scene.updateMatrixWorld(true);
 const ray=new T.Raycaster(new T.Vector3(),new T.Vector3(0,-1,0));let maxError=0,probes=0;
 for(let i=0;i<rows.length;i+=Math.max(1,Math.floor(rows.length/24))){const p=rows[i];ray.ray.origin.set(p.x,500,p.z);const h=ray.intersectObjects(terrainMeshes,false)[0];if(!h)throw Error('Root on invalid terrain');maxError=Math.max(maxError,Math.abs(h.point.y-p.y-.08));probes++;}
 if(maxError>.00015||probes<24||tris>900000)throw Error('Distant fir contact/budget failed');
 let hash=2166136261;for(const p of rows)for(const v of [p.x,p.y,p.z,p.scale,p.turn,p.species])hash=Math.imul(hash^Math.round(v*1000),16777619);
 const old= growConifer({seed:(seed+3841)>>>0,height:15,spread:3.9,whorls:16,arms:9}),oldPerTree=['wood','leaves'].reduce((n,k)=>n+(old[k].index?.count??old[k].attributes.position.count)/3,0);
 for(const k of ['wood','leaves'])old[k].dispose();
 if(firTris>=oldPerTree*conifer.length)throw Error('No fir triangle savings');
 return {group,stats:{standTrees:rows.length,standSpecies:[conifer.length,broad.length],standTriangles:tris,standRootError:maxError,standProbes:probes,standLayoutHash:(hash>>>0).toString(16).padStart(8,'0'),firTrees:conifer.length,firTriangles:firTris,firOldTriangles:oldPerTree*conifer.length,firPrototypes:variants.map(v=>v.stats),firMode:'yomotsu-lod2-v1'}};
}
