/** Original material adaptation of exact CC0 cart, retaining all source wheel/body geometry.
 * Rob Tuytel/Poly Haven fine_grained_wood CC0 exact 1K source maps; body groups from audited welded source mesh.
 */
import * as T from 'three';
export async function weatherCart(cart,remove,faceMap,root='./'){
 const pins=await fetch('./carriage_wood_pins.json').then(r=>r.json());
 const expected=['d171f45ef01bc6e239b00dfaa4961bcd27f7d8e93e3962da3bd3d0ce703d802c','ba95eadc009818e161d0f753191f1bacc3fc861e593be0bc6d82b437f9ec8044','f281f682e62fe322303dfeaa13dac18b5cb9e113617fe0aca43605b49161d82b'];
 const maps={};for(const [i,pin]of pins.entries()){
  if(pin.sha256!==expected[i]||pin.license!=='CC0-1.0')throw Error('Wood pin list changed');
  const b=await fetch(root+pin.file).then(r=>r.arrayBuffer()),sha=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),x=>x.toString(16).padStart(2,'0')).join('');
  if(sha!==pin.sha256||b.byteLength!==pin.bytes)throw Error('Wrong wood source');
  const im=await createImageBitmap(new Blob([b],{type:'image/jpeg'}),{imageOrientation:'flipY'}),tx=new T.Texture(im);tx.colorSpace=i===0?T.SRGBColorSpace:T.NoColorSpace;tx.wrapS=tx.wrapT=T.RepeatWrapping;tx.flipY=false;tx.needsUpdate=true;maps[pin.file]=tx;
 }
 const wood=new T.MeshStandardMaterial({name:'CC0 fine grained weathered timber',color:0xe9d8be,map:maps['wood_Diffuse.jpg'],normalMap:maps['wood_nor_gl.jpg'],normalScale:new T.Vector2(.7,.7),roughnessMap:maps['wood_Rough.jpg'],roughness:1,metalness:0});
 const lightWood=wood.clone();lightWood.color.set(0xf1dec5);
 const body=cart.getObjectByName('horse-cart_body'),old=body.material.clone();old.color.multiplyScalar(.68);old.roughness=Math.max(.85,old.roughness);old.metalness=.25;
 const rm=new Set(remove),original=body.geometry,idx=original.index.array,p=original.attributes.position,n=original.attributes.normal,uv=original.attributes.uv;
 const vertices=[],normals=[],uvs=[],groups=[];
 function pushFace(i,type,axis,seed){
  const ia=idx[3*i],ib=idx[3*i+1],ic=idx[3*i+2],a=new T.Vector3().fromBufferAttribute(p,ia),b=new T.Vector3().fromBufferAttribute(p,ib),c=new T.Vector3().fromBufferAttribute(p,ic);
  const normal=b.clone().sub(a).cross(c.clone().sub(a)).normalize(),na=[Math.abs(normal.x),Math.abs(normal.y),Math.abs(normal.z)],no=na.indexOf(Math.max(...na));let along=axis;
  if(along===no)along=[0,1,2].find(a=>a!==no);const cross=[0,1,2].find(a=>a!==no&&a!==along);const offset=(seed*.371)%1;
  for(const j of [ia,ib,ic]){const v=new T.Vector3().fromBufferAttribute(p,j);vertices.push(...v.toArray());normals.push(n.getX(j),n.getY(j),n.getZ(j));if(type===1)uvs.push(v.getComponent(cross)/.6+offset,v.getComponent(along)/.6+offset*.31);else uvs.push(uv.getX(j),uv.getY(j));}
 }
 // Group by material; retained triangle count and positions remain identical.
 let start=0;for(const t of [0,1]){for(let i=0;i<idx.length/3;i++){if(rm.has(i))continue;const row=faceMap.faceMap[i];if(!row)throw Error('Unclassified retained triangle '+i);if((row[0]===1?1:0)!==t)continue;pushFace(i,t,row[1],row[2]);}groups.push({start,count:vertices.length/3-start,materialIndex:t});start=vertices.length/3;}
 const bg=new T.BufferGeometry();bg.setAttribute('position',new T.Float32BufferAttribute(vertices,3));bg.setAttribute('normal',new T.Float32BufferAttribute(normals,3));bg.setAttribute('uv',new T.Float32BufferAttribute(uvs,2));for(const g of groups)bg.addGroup(g.start,g.count,g.materialIndex);bg.computeBoundingBox();bg.computeBoundingSphere();body.geometry=bg;body.material=[old,wood];
 if(bg.attributes.position.count/3!==idx.length/3-rm.size)throw Error('Unexpected geometry loss');
 function grainMesh(o,kind){
  const g=o.geometry.index?o.geometry.toNonIndexed():o.geometry.clone(),a=g.attributes.position,uvs=[];
  if(kind==='rim'){
   for(let i=0;i<a.count;i+=3){const va=[];for(let j=0;j<3;j++)va.push(Math.atan2(a.getY(i+j),a.getZ(i+j)));for(let j=1;j<3;j++){while(va[j]-va[0]>Math.PI)va[j]-=2*Math.PI;while(va[j]-va[0]<-Math.PI)va[j]+=2*Math.PI;}for(let j=0;j<3;j++){const k=i+j;uvs.push((a.getX(k)+Math.hypot(a.getY(k),a.getZ(k)))/.6,va[j]*.58/.6);}}
  }else if(kind==='spokes'){
   for(let i=0;i<a.count;i+=3){let cy=0,cz=0;for(let j=0;j<3;j++){cy+=a.getY(i+j);cz+=a.getZ(i+j);}const theta=Math.round(Math.atan2(cy,cz)/(Math.PI/6))*Math.PI/6;for(let j=0;j<3;j++){const k=i+j,y=a.getY(k),z=a.getZ(k);uvs.push((a.getX(k)+y*Math.cos(theta)-z*Math.sin(theta))/.6,(y*Math.sin(theta)+z*Math.cos(theta))/.6);}}
  }else{
   for(let i=0;i<a.count;i+=3){const p0=new T.Vector3().fromBufferAttribute(a,i),p1=new T.Vector3().fromBufferAttribute(a,i+1),p2=new T.Vector3().fromBufferAttribute(a,i+2),n=p1.clone().sub(p0).cross(p2.clone().sub(p0)).normalize(),na=[Math.abs(n.x),Math.abs(n.y),Math.abs(n.z)],no=na.indexOf(Math.max(...na)),along=no===0?2:0,cross=[0,1,2].find(k=>k!==no&&k!==along);for(let j=0;j<3;j++){const q=new T.Vector3().fromBufferAttribute(a,i+j);uvs.push(q.getComponent(cross)/.6,q.getComponent(along)/.6);}}
  }
  g.setAttribute('uv',new T.Float32BufferAttribute(uvs,2));g.deleteAttribute('tangent');g.computeBoundingSphere();o.geometry=g;o.material=kind==='rim'||kind==='spokes'?wood:lightWood;
 }
 const weatheredNodes=[];cart.traverse(o=>{if(!o.isMesh||o===body)return;const name=o.material.name||'';
  if(name.includes('wheel_rim')){grainMesh(o,'rim');weatheredNodes.push(name);}
  else if(name.includes('wheel_spokes')){grainMesh(o,'spokes');weatheredNodes.push(name);}
  else if(name.includes('wheel_hub')){grainMesh(o,'hub');weatheredNodes.push(name);}
  else if(name.includes('tailboard')||name.includes('crate')){grainMesh(o,'tail');weatheredNodes.push(name);}
  else if(name.includes('iron')){o.material=o.material.clone();o.material.color.set(0x41413d);o.material.roughness=.83;o.material.metalness=.48;}
 });
 return {weatheredNodes,woodTriangles:groups[1].count/3,preservedTriangles:groups[0].count/3,removed:rm.size};
}
