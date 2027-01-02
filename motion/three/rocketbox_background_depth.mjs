/** Original layered distant woodland backing. Existing exact CC0 Tevy
 * Scots pine LOD2 + existing audited terrain material; no actor/ground edits,
 * no new lights or shadows affecting the stage. */
export const BACKGROUND_DEPTH='woodland-backdrop-v1';
const PIN='56a64a57948d13d22ed859bcee0ce5e284159a069942d2ea0e3f0d2169a41a8b';
function rng(seed){let s=seed>>>0;return()=>{s=(s+0x6d2b79f5)>>>0;let t=s;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return((t^(t>>>14))>>>0)/4294967296;}}
export function createRocketboxBackdrop({T,scene,seed,source,objects,places,terrainMeshes,terrainMaterial,heightAt,center,pathWidth}){
 if(!Number.isInteger(seed)||source.sha256!==PIN||source.license!=='CC0-1.0'||source.triangles!==1942||!objects.length||terrainMeshes.length!==3)throw Error('Unverified backdrop source');
 const group=new T.Group();group.name=BACKGROUND_DEPTH;scene.add(group);
 const rand=rng(seed^0x5a437982),ray=new T.Raycaster(new T.Vector3(),new T.Vector3(0,-1,0));scene.updateMatrixWorld(true);
 const rows=[];let rayCount=0,maxAnchorError=0;const nearestExisting=(x,z)=>Math.min(100,...places.map(p=>Math.hypot(x-p.x,z-p.z)));
 // Wide, staggered forest belts. Deliberately preserve all foreground stage space.
 for(let j=0;j<5;j++)for(let i=0;i<25;i++){
  const z=[-35,-50,-68,-87,-105][j]+(rand()-.5)*4;
  const x=-70+i*(140/24)+(rand()-.5)*4+((j%2)*2.9);
  if(Math.hypot(x,z)<40||Math.abs(x)>73||z<-112||Math.abs(x-center(z))<pathWidth(z)+2.4||nearestExisting(x,z)<3.3||rows.some(p=>Math.hypot(x-p.x,z-p.z)<3.1))continue;
  ray.ray.origin.set(x,70,z);const hit=ray.intersectObjects(terrainMeshes,false)[0];if(!hit)continue;
  const y=hit.point.y,h=5.8+rand()*8.5+(j>2?1.5:0),scale=h/source.dimensions.y,turn=rand()*2*Math.PI;
  rows.push({x,y:y-.012,z,h,scale,turn});rayCount++;maxAnchorError=Math.max(maxAnchorError,Math.abs((y-.012)-hit.point.y+.012));
 }
 if(rows.length<65||rows.length>125||rayCount!==rows.length||maxAnchorError>.001)throw Error('Backdrop forest placement failed '+rows.length);
 const obj=new T.Object3D(),M=new T.Matrix4();
 let sourceTris=0;
 for(const ob of objects){
  const tri=(ob.geometry.index?.count??ob.geometry.attributes.position.count)/3;sourceTris+=tri;
  const inst=new T.InstancedMesh(ob.geometry,ob.material.clone(),rows.length);
  rows.forEach((p,i)=>{obj.position.set(p.x,p.y,p.z);obj.rotation.set(0,p.turn,0);obj.scale.setScalar(p.scale);obj.updateMatrix();inst.setMatrixAt(i,M.multiplyMatrices(obj.matrix,ob.matrixWorld));});
  inst.instanceMatrix.needsUpdate=true;inst.computeBoundingSphere();inst.castShadow=false;inst.receiveShadow=false;group.add(inst);
 }
 if(sourceTris!==1942)throw Error('Changed exact tree mesh topology');
 // Decorative terrain exists only beyond original mesh footprint (|x|>=85
 // or z<=-118), 2 broad wavelength geological ridges, no path intersections.
 const aN=150,rN=17,verts=[],uv=[],ind=[],colors=[],near=new T.Color(0x6f8758),far=new T.Color(0x86a29c);
 const phase=seed*.00009;
 for(let j=0;j<=rN;j++)for(let i=0;i<=aN;i++){
  const a=-Math.PI*.54+(i/aN)*Math.PI*1.08,ss=Math.sin(a),cc=Math.cos(a);
  const inner=Math.min(85/Math.max(.001,Math.abs(ss)),119/Math.max(.001,cc)),t=j/rN,r=inner+t*Math.min(74,214-inner),x=ss*r,z=-cc*r;
  const blend=Math.min(1,t*4),p=Math.sin(Math.PI*t*.94);
  const ridge=10+5*Math.sin(a*5.7+phase)+3.5*Math.cos(a*11.9-phase)+5*Math.sin(t*7+a*3.5)+9*t;
  const y=(1-blend)*(-.25)+p*Math.max(3,ridge)*blend;
  verts.push(x,y,z);uv.push(x*.07,z*.07);
  const hue=near.clone().lerp(far,t*.7).multiplyScalar(.94+.09*Math.sin(a*18+t*8));colors.push(hue.r,hue.g,hue.b);
 }
 for(let j=0;j<rN;j++)for(let i=0;i<aN;i++){const a=j*(aN+1)+i,b=a+1,c=a+aN+1,d=c+1;ind.push(a,b,c,b,d,c);}
 const geo=new T.BufferGeometry();geo.setAttribute('position',new T.Float32BufferAttribute(verts,3));geo.setAttribute('uv',new T.Float32BufferAttribute(uv,2));geo.setAttribute('color',new T.Float32BufferAttribute(colors,3));geo.setIndex(ind);geo.computeVertexNormals();
 const mat=terrainMaterial.clone();mat.color.setHex(0xb0b9a4);mat.vertexColors=true;mat.side=T.DoubleSide;mat.normalScale.set(.14,.14);const hills=new T.Mesh(geo,mat);hills.castShadow=false;hills.receiveShadow=false;group.add(hills);
 let sig=2166136261;for(const p of rows)for(const v of [p.x,p.y,p.z,p.h,p.turn])sig=Math.imul(sig^Math.round(v*1000),16777619);
 const stats={backgroundDepth:BACKGROUND_DEPTH,backgroundTrees:rows.length,backgroundTreeTriangles:rows.length*sourceTris,backgroundTreeRays:rayCount,backgroundTreeAnchorError:maxAnchorError,backgroundHillVertices:verts.length/3,backgroundHillTriangles:ind.length/3,backgroundNearest:Math.min(...rows.map(p=>Math.hypot(p.x,p.z))),backgroundLayoutHash:(sig>>>0).toString(16).padStart(8,'0'),backgroundSourceSha:PIN,backgroundNoCastShadow:true};
 return {group,stats,rows};
}
