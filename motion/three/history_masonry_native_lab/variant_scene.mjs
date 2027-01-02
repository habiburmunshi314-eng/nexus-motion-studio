/* Isolated dormant native test; no route or production import. */
import * as T from 'three';
import {variantProfile,structuralFinishes,roofVariant} from './facade_variants.mjs';
import {coverNoise,addDistantTrees,addLabSky} from './landscape_variants.mjs';
import {addTownGroundcover} from './town_groundcover.mjs';
const V=(x,y,z)=>new T.Vector3(x,y,z);
const req=(ok,msg)=>{if(!ok)throw Error(msg)};
const length=(a,b)=>Math.hypot(b[0]-a[0],b[1]-a[1]);
const mix=(a,b,t)=>a.map((v,i)=>v+(b[i]-v)*t);
const smooth=(a,b,x)=>{const v=T.MathUtils.clamp((x-a)/(b-a),0,1);return v*v*(3-2*v)};
function randomHash(x,z,seed){return ((Math.imul(x,374761393)+Math.imul(z,668265263)+Math.imul(seed,1274126177))>>>0)/4294967296;}
function noise(x,z,seed){const i=Math.floor(x),j=Math.floor(z),u=smooth(0,1,x-i),v=smooth(0,1,z-j);return T.MathUtils.lerp(T.MathUtils.lerp(randomHash(i,j,seed),randomHash(i+1,j,seed),u),T.MathUtils.lerp(randomHash(i,j+1,seed),randomHash(i+1,j+1,seed),u),v);}
function height(x,z,seed){const r=Math.hypot(x,z),env=smooth(58,152,r);return env*(4+32*coverNoise(x/115,z/115,seed)+14*coverNoise(x/53,z/53,seed+15)+4*coverNoise(x/18,z/18,seed+33));}
function materialMaps(meta,key,basePath,tint=0xffffff){const l=new T.TextureLoader(),set=meta.sets[key];req(set,'Missing pinned PBR '+key);const promises=[];function map(s){const name=key+'_'+s+'.png';req(meta.output[name],'Missing proven map');return new Promise((resolve,reject)=>l.load(basePath+name,t=>{t.wrapS=t.wrapT=T.RepeatWrapping;t.anisotropy=8;t.colorSpace=s==='BC'?T.SRGBColorSpace:T.NoColorSpace;resolve(t)},undefined,reject));}return Promise.all(['BC','N','R'].map(map)).then(([map,normalMap,roughnessMap])=>new T.MeshStandardMaterial({map,normalMap,roughnessMap,roughness:1,color:tint,normalScale:new T.Vector2(.55,.55),side:T.DoubleSide}));}
function packedMesh(entries,mat){
 const pos=[],norm=[],uv=[],patchUV=[];
 for(const g0 of entries){const g=g0.index?g0.toNonIndexed():g0;pos.push(...g.attributes.position.array);norm.push(...g.attributes.normal.array);uv.push(...g.attributes.uv.array);if(g.attributes.patchUV)patchUV.push(...g.attributes.patchUV.array);g.dispose();if(g!==g0)g0.dispose();}
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(pos,3));g.setAttribute('normal',new T.Float32BufferAttribute(norm,3));g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));if(patchUV.length===uv.length)g.setAttribute('patchUV',new T.Float32BufferAttribute(patchUV,2));const m=new T.Mesh(g,mat);m.castShadow=true;m.receiveShadow=true;return m;
}
function meshGeometry(vertices,faces,uvs){const p=[],uv=[];for(const f of faces)for(const id of f){p.push(...vertices[id]);uv.push(...uvs[id]);}const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));g.computeVertexNormals();return g;}
function sidePoint(f,x,y,d){let u=[(f.b[0]-f.a[0])/f.width,(f.b[1]-f.a[1])/f.width];return [f.a[0]+u[0]*x+f.normal[0]*d,y,f.a[1]+u[1]*x+f.normal[1]*d]}
function box(f,r,d0,d1,tile,patch=null){const w=r.x1-r.x0,h=r.y1-r.y0,dep=d1-d0;req(w>0&&h>0&&dep>0,'box size');const g=new T.BoxGeometry(w,h,dep);g.translate((r.x0+r.x1)/2,(r.y0+r.y1)/2,(d0+d1)/2);const p=g.attributes.position,n=g.attributes.normal,uv=g.attributes.uv,pu=patch?new Float32Array(p.count*2):null;for(let i=0;i<p.count;i++){const x=p.getX(i),y=p.getY(i),d=p.getZ(i);const nx=n.getX(i),ny=n.getY(i),nz=n.getZ(i);const a=sidePoint(f,x,y,d);p.setXYZ(i,...a);const ux=(f.b[0]-f.a[0])/f.width,uz=(f.b[1]-f.a[1])/f.width;n.setXYZ(i,ux*nx+f.normal[0]*nz,ny,uz*nx+f.normal[1]*nz);uv.setXY(i,(Math.abs(nx)>.5?d:x)/tile,(Math.abs(ny)>.5?d:y)/tile);if(pu){pu[2*i]=T.MathUtils.clamp((x+(Math.abs(nx)>.5?d:0))/patch.width,0,1);pu[2*i+1]=T.MathUtils.clamp((y+(Math.abs(ny)>.5?d:0))/patch.height,0,1);}}if(pu)g.setAttribute('patchUV',new T.BufferAttribute(pu,2));
 // The facade tangent/outward basis reverses handedness: reverse index triangle winding.
 const ids=g.index.array;for(let i=0;i<ids.length;i+=3){const temp=ids[i+1];ids[i+1]=ids[i+2];ids[i+2]=temp;}g.index.needsUpdate=true;return g;}
function roofTransform(p,[x,y,z]){const c=Math.cos(p.yaw),s=Math.sin(p.yaw);return [p.x+c*x+s*z,y,p.z-s*x+c*z];}
function roofVertices(p,roof){return roof.vertices_local.map(v=>roofTransform(p,v))}
function terrainMesh(seed,meta,soil){
 const n=181,size=860;const g=new T.PlaneGeometry(size,size,n-1,n-1);g.rotateX(-Math.PI/2);
 const p=g.attributes.position,uv=g.attributes.uv,colors=[];
 for(let i=0;i<p.count;i++){const x=p.getX(i),z=p.getZ(i),h=height(x,z,seed);p.setY(i,h);uv.setXY(i,x/5,z/5);
 const mixVal=smooth(0.28,.78,noise(x/21,z/21,seed+6));const col=new T.Color().lerpColors(new T.Color('#a89b76'),new T.Color('#78915d'),mixVal);colors.push(col.r,col.g,col.b);}
 g.setAttribute('color',new T.Float32BufferAttribute(colors,3));g.computeVertexNormals();const mat=soil.clone();mat.vertexColors=true;mat.color.set('#e3dcc7');const m=new T.Mesh(g,mat);m.receiveShadow=true;m.userData.nexusGrid={rows:n,cols:n};return m;
}
export async function build(data,scene,{labOnly=false,basePath='./maps/'}={}){
 req(labOnly===true,'Dormant history geometry requires explicit labOnly opt-in');
 const {plan,facade,density,materials:meta,joinery}=data;req(joinery?.status==='PASS_DATA_JOINERY'&&joinery.seed===plan.seed,'Source joinery gate failed');const joined=new Map();for(const q of joinery.sections){const key=q.building+':'+q.side;const a=joined.get(key)||[];a.push(q);joined.set(key,a);}req(plan.seed===facade.seed&&plan.seed===density.seed,'Seed mismatch');req(density.after.frontage_ratio>=.6&&density.after.route_length_m>=25,'Dense source route gate');
 const names=['Plaster','Wood','Stone','Planks','RoofRed','RoofGreen','RoofBlue','Soil'];
 const mm=Object.fromEntries(await Promise.all(names.map(async n=>[n,await materialMaps(meta,'T_VK_'+n,basePath)])));
 mm.Wood.color.set('#af9072');mm.Planks.color.set('#a88c6c');mm.Stone.color.set('#dbcfb8');
 const black=new T.MeshStandardMaterial({color:'#231911',roughness:1,side:T.DoubleSide});
 const glaze=new T.MeshStandardMaterial({color:'#263b39',roughness:.8,metalness:.05,side:T.DoubleSide});
 const groups=new Map(),wallGroups=new Map(),joinedGroups=new Map(),stoneFaces=new Map(),openings=[],variantCounts={},roofCounts={};let nativePanels=0,trim=0,doors=0,windows=0,roofCount=0,braceCount=0,structuralAreaChecks=0,joinedPosts=0,joinedBearingChecks=0,joinedMeshTriangles=0;
 function add(g,m){if(!groups.has(m))groups.set(m,[]);groups.get(m).push(g);}
 for(let i=0;i<facade.buildings.length;i++){
 const b=facade.buildings[i],p=plan.plots.find(p=>p.id===b.id);req(p,'Missing authoritative plot');
 const profile=variantProfile(plan.seed,p.id,p.stories);variantCounts[profile.family]=(variantCounts[profile.family]||0)+1;roofCounts[profile.roofType]=(roofCounts[profile.roofType]||0)+1;const wall=mm.Plaster.clone();wall.color.set(profile.wallTint);const stone=mm.Stone.clone();stone.color.set(profile.stoneTint);const timber=mm.Wood.clone();timber.color.set(profile.trimTint);const wallEntries=[],stoneEntriesByFace=[],jointEntries=[];
 for(const f of b.facades){
 const panels=structuralFinishes(f,p,profile),stoneEntries=[],stonePanels=[];structuralAreaChecks++;for(const r of panels){const g=box(f,r,-f.wall_thickness_m,0,r.finish==='stone'?1.18:1.5,r.finish==='stone'?{width:f.width,height:p.height}:null);if(r.finish==='stone'){stoneEntries.push(g);stonePanels.push(r);}else wallEntries.push(g);nativePanels++;}if(stoneEntries.length)stoneEntriesByFace.push({f,stoneEntries,stonePanels});
 // Reuse true source rail trim below; instantiate only verified manifold posts and braces.
 if(['stoneBase','timberBase'].includes(profile.family))for(const q of joined.get(b.id+':'+f.side)||[]){
 const ids=new Set(q.members.filter(m=>m.role!=='source_rail').map(m=>m.id));for(const j of q.joints)if(ids.has(j.member)){req(j.bearingArea_m2>=.0045,'Invalid source physical bearing');joinedBearingChecks++;}
 for(const m of q.members){if(m.role==='source_rail')continue;const local=m.mesh.vertices_xyz;const vv=local.map(([x,y,z])=>sidePoint(f,x,y,z));const faces=m.mesh.triangles.map(t=>[t[0],t[2],t[1]]);const uv=local.map(([x,y,z])=>[x/1.6,y/1.6]);jointEntries.push(meshGeometry(vv,faces,uv));joinedMeshTriangles+=faces.length;if(m.role==='post')joinedPosts++;else braceCount++;}
 }
 
 for(const t of f.trim){const mat=t.role==='plinth'||t.role==='window_sill'||t.role==='door_threshold'?stone:timber;add(box(f,t.rect,0,t.outward_depth_m,1.6),mat);trim++;}
 for(const o of f.preexisting_openings){
 const r={x0:o.x0,y0:o.y0,x1:o.x1,y1:o.y1};
 const samples=[];for(const u of [.22,.5,.78])for(const v of [.25,.55,.8])samples.push({x:T.MathUtils.lerp(r.x0,r.x1,u),y:T.MathUtils.lerp(r.y0,r.y1,v)});
 openings.push({b:b.id,f,samples});
 if(o.kind==='door'){doors++;add(box(f,r,-.27,-.20,1.6),mm.Planks);
 const mx=(r.x0+r.x1)/2;for(const y of [r.y0+.42,r.y1-.45])add(box(f,{x0:r.x0+.035,x1:r.x1-.035,y0:y,y1:y+.065},-.20,-.16,1.6),timber);}
 else {windows++;add(box(f,r,-.28,-.245,1.6),black);const inset={x0:r.x0+.055,y0:r.y0+.055,x1:r.x1-.055,y1:r.y1-.055};add(box(f,inset,-.245,-.23,1.6),glaze);
 const mid=(r.x0+r.x1)/2,my=(r.y0+r.y1)/2;
 add(box(f,{x0:mid-.023,x1:mid+.023,y0:r.y0,y1:r.y1},-.23,-.17,1.6),timber);
 add(box(f,{x0:r.x0,x1:r.x1,y0:my-.02,y1:my+.02},-.23,-.17,1.6),timber);}
 }
 }
 if(jointEntries.length){const m=packedMesh(jointEntries,timber);joinedGroups.set(p.id,m);scene.add(m);}const walls=new T.Group();if(wallEntries.length)walls.add(packedMesh(wallEntries,wall));for(const q of stoneEntriesByFace){const m=packedMesh(q.stoneEntries,stone.clone());walls.add(m);stoneFaces.set(p.id+':'+q.f.side,{mesh:m,f:q.f,p,panels:q.stonePanels});}wallGroups.set(p.id,walls);scene.add(walls);
 const prof=roofVariant(p,b.roof,profile);const v=prof.verts.map(x=>roofTransform(p,x));const uv=prof.verts.map(([x,y,z])=>[z/2.5,(x<0?-1:1)*Math.hypot(x,b.roof.ridge_m-y)/2.5]);
 const rm=[mm.RoofRed,mm.RoofGreen,mm.RoofBlue][profile.roofVariant];const tris=fs=>fs.flatMap(f=>f.slice(1,-1).map((c,i)=>[f[0],c,f[i+2]]));
 add(meshGeometry(v,tris(prof.faces),uv),rm);roofCount+=prof.faces.length;
 const gv=prof.gables.map(x=>roofTransform(p,x));add(meshGeometry(gv,tris(prof.gableFaces),prof.gables.map(([x,y])=>[x/1.5,y/1.5])),wall);
 for(const [a,c] of prof.edges){const q=V(...v[a]),end=V(...v[c]),d=end.clone().sub(q);const geo=new T.BoxGeometry(.095,d.length(),.12);geo.applyQuaternion(new T.Quaternion().setFromUnitVectors(V(0,1,0),d.clone().normalize()));geo.translate(...q.add(end).multiplyScalar(.5));add(geo,timber);}
 
 }
 for(const [mat,items] of groups)scene.add(packedMesh(items,mat));
 // Native wall-only ray preflight proves actual scene holes in all orientations.
 scene.updateMatrixWorld(true);let rays=0,joinedApertureRays=0;const ray=new T.Raycaster();
 for(const a of openings){const mesh=wallGroups.get(a.b);for(const s of a.samples){const src=sidePoint(a.f,s.x,s.y,.30);ray.set(V(...src),V(-a.f.normal[0],0,-a.f.normal[1]));ray.near=0;ray.far=.56;req(ray.intersectObject(mesh,true).length===0,'Native wall occludes aperture '+a.b);const timber=joinedGroups.get(a.b);if(timber){req(ray.intersectObject(timber,false).length===0,'Actual timber occludes aperture '+a.b);joinedApertureRays++;}rays++;}}
 const road=facade.road_data.pavement_mesh;const v=road.vertices_xz.map(([x,z])=>[x,.014,z]);const roadG=meshGeometry(v,road.triangles,road.global_paving_uv);const roadM=mm.Stone.clone();roadM.color.set('#c3b6a0');for(const k of ['map','normalMap','roughnessMap']){roadM[k]=roadM[k].clone();roadM[k].repeat.set(2,4/3);roadM[k].needsUpdate=true;}const pavement=new T.Mesh(roadG,roadM);pavement.receiveShadow=true;scene.add(pavement);
 let uvChecks=0,uvMax=0;for(const tri of road.triangles)for(let i=0;i<3;i++){const a=tri[i],b=tri[(i+1)%3];const x=road.global_paving_uv[a],y=road.global_paving_uv[b];const d=length(road.vertices_xz[a],road.vertices_xz[b]);const e=Math.abs(Math.hypot((y[0]-x[0])*1.12,(y[1]-x[1])*.96)-d)/d;uvChecks++;uvMax=Math.max(uvMax,e);}req(uvMax<1e-5,'UV scale mismatch');
 for(const [x,z] of road.vertices_xz)req(Math.abs(height(x,z,plan.seed))<1e-6,'Road not supported by flat terrain');
 for(const p of plan.plots)for(const [x,z] of p.footprint)req(Math.abs(height(x,z,plan.seed))<1e-6,'Building not grounded');
 const terrain=terrainMesh(plan.seed,meta,mm.Soil);scene.add(terrain);scene.updateMatrixWorld(true);let supportChecks=0;for(const [x,z] of [...road.vertices_xz,...plan.plots.flatMap(p=>p.footprint)]){ray.set(V(x,3,z),V(0,-1,0));ray.far=4;const h=ray.intersectObject(terrain,false)[0];req(h&&Math.abs(h.point.y)<.0001,'Actual mesh support gap');supportChecks++;}
 const mantle=addTownGroundcover(terrain,plan,road,{labOnly:true});const distant=addDistantTrees(scene,terrain,plan.seed,{labOnly:true,townRadius:mantle.masks.townMaxRadius,masks:mantle.masks});const sky=addLabSky(scene,{labOnly:true});
 scene.updateMatrixWorld(true);
 // Candidate camera survey along authoritative dense route. Score genuine front doors visible by ray + frustum.
 const cam=new T.PerspectiveCamera(63,16/9,.1,850),candidates=[];
 for(const seg of density.route)for(const t of [.10,.25,.45,.65,.82])for(const rev of [false,true])for(const skew of [-.28,0,.28]){
 const p=mix(seg.a,seg.b,t),a=rev?seg.b:seg.a,b=rev?seg.a:seg.b;
 const u=[(b[0]-a[0])/seg.length,(b[1]-a[1])/seg.length];cam.position.set(p[0],1.78,p[1]);cam.lookAt(p[0]+u[0]*10-u[1]*10*skew,2.65,p[1]+u[1]*10+u[0]*10*skew);cam.updateMatrixWorld(true);
 let visible=[];for(const bld of facade.buildings){const f=bld.facades[bld.frontage_index],door=f.preexisting_openings.find(o=>o.kind==='door'),dest=V(...sidePoint(f,(door.x0+door.x1)/2,1.25,.04));const delta=dest.clone().sub(cam.position),dist=delta.length();if(dist>42||dist<2||delta.x*f.normal[0]+delta.z*f.normal[1]>=-.7)continue;
 const v=dest.clone().project(cam);if(Math.abs(v.x)>.92||Math.abs(v.y)>.88||v.z<-1||v.z>1)continue;
 ray.set(cam.position,delta.normalize());ray.far=dist-.08;if(ray.intersectObjects([...wallGroups.values()],true).length===0)visible.push({id:bld.id,distance:dist});}
 candidates.push({position:cam.position.toArray(),quaternion:cam.quaternion.toArray(),visible,score:visible.length*10+visible.reduce((n,x)=>n+Math.min(2,9/x.distance),0)});
 }
 candidates.sort((a,b)=>b.score-a.score);req(candidates[0].visible.length>=3,'Actual camera sees fewer than three front doors');
 // Survey poses on the same actual dense route; choose only real visible stone surfaces.
 function surveyStone(pose,actual){
 cam.position.fromArray(pose.position);cam.quaternion.fromArray(pose.quaternion);cam.updateMatrixWorld(true);const found=[];
 for(const [id,q] of stoneFaces){const f=q.f,mid=V(...sidePoint(f,f.width*.5,q.p.height*.45,.03)),to=cam.position.clone().sub(mid),dist=to.length();if(dist<1.2||dist>45||(to.x*f.normal[0]+to.z*f.normal[1])/dist<.20)continue;
 let seen=0,all=0,score=0;for(const r of q.panels){const area=(r.x1-r.x0)*(r.y1-r.y0);if(area<.07)continue;const dest=V(...sidePoint(f,(r.x0+r.x1)/2,(r.y0+r.y1)/2,.025));const delta=dest.clone().sub(cam.position),distance=delta.length(),screen=dest.clone().project(cam);all++;if(Math.abs(screen.x)>.97||Math.abs(screen.y)>.96||screen.z<-1||screen.z>1||distance<1.1)continue;
 if(actual){ray.set(cam.position,delta.normalize());ray.far=distance-.045;if(ray.intersectObjects([...wallGroups.values(),...joinedGroups.values()],true).length!==0)continue;}seen++;score+=area/(distance*distance);}
 if(seen>=1&&score>0)found.push({id,building:q.p.id,side:f.side,width:f.width,height:q.p.height,visiblePanelSamples:seen,totalPanelSamples:all,score,distance:dist});
 }return found.sort((a,b)=>b.score-a.score);}
 const best=candidates[0],candidatesStone=surveyStone(best,true);req(candidatesStone.length>=3,'HOLD: fewer than three actually visible stone facades');const second=candidates.find(c=>length([c.position[0],c.position[2]],[best.position[0],best.position[2]])>6&&c.visible.length>=3);
  const metrics={stoneCandidates:candidatesStone,variantCounts,roofCounts,braceCount,joinedPosts,joinedBearingChecks,joinedMeshTriangles,joinedApertureRays,structuralAreaChecks,stoneMetric:{wallTile_m:1.18,pavingSourcePeriod_m:[1.12,.96],pavingSampleRepeat:[2,4/3],effectivePavingTile_m:[.56,.72]},mantle:mantle.metrics,distant,sky,nativeWallPanels:nativePanels,trim,doors,windows,roofCount,actualWallRayChecks:rays,uvChecks,uvMax,buildingCount:facade.buildings.length,terrainSupport:true,supportChecks,best,candidateCount:candidates.length,second:second||null};
 return {metrics,cameras:[best,...(second?[second]:[])],stoneFaces};
}
