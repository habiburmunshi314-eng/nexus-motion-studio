/** Bounded original civilian historical market cloth route.
 * Uses existing verified town and deterministic 120 Hz cloth adapter.
 * Awnings: stationary sloped canvas + actually moving vertical valance.
 * Banners: truly moving vertical hanging merchant textile, not a flag/logo.
 * No actors, brand marks, music, modern advertising, or imported textures.
 */
import * as T from 'three';
import {townContext as town} from 'nexus-town';
import {createFabricMesh} from 'nexus-cloth';
const {renderer,scene,camera,world,stuffs,seed,paving,meta}=town;
window.ready=false;
const wanted=(new URLSearchParams(location.search).get('roles')||'awning').split(',').sort();
if(!wanted.length||new Set(wanted).size!==wanted.length||wanted.some(r=>!['awning','banner'].includes(r)))throw Error('Unsupported market cloth roles');
const groundRay=new T.Raycaster(new T.Vector3(),new T.Vector3(0,-1,0));
const surface=(x,z)=>{groundRay.ray.origin.set(x,30,z);const p=groundRay.intersectObject(paving,false)[0],t=groundRay.intersectObjects(world.terrainMeshes,false)[0];if(!t)throw Error('Stall outside actual town terrain');return Math.max(p?.point.y??-1e8,t.point.y);};
const boxFrom=v=>new T.Box3(new T.Vector3(...v.min),new T.Vector3(...v.max));
const staticWorld=meta.houses.map(h=>boxFrom(h.box)).concat(meta.goods.map(boxFrom));
const xGap=(a,b)=>Math.max(0,a.min.x-b.max.x,b.min.x-a.max.x);
const zGap=(a,b)=>Math.max(0,a.min.z-b.max.z,b.min.z-a.max.z);
const yGap=(a,b)=>Math.max(0,a.min.y-b.max.y,b.min.y-a.max.y);
const gap=(a,b)=>Math.hypot(xGap(a,b),yGap(a,b),zGap(a,b));
function rng(n){let a=n>>>0;return()=>{a=(Math.imul(a,1664525)+1013904223)>>>0;return a/4294967296;};}
function smoothNoise(r,scale){let a=0;for(let i=0;i<4;i++)a+=r();return (a*.5-1)*scale;}
const cl=(x)=>Math.max(0,Math.min(255,Math.round(x)));
function clothTexture(color,other,index,kind){
 const c=document.createElement('canvas');c.width=512;c.height=512;const x=c.getContext('2d'),r=rng(seed+index*109+8);
 const px=x.createImageData(c.width,c.height);
 const first=T.ColorManagement.convert(new T.Color(color),T.LinearSRGBColorSpace,T.SRGBColorSpace),second=T.ColorManagement.convert(new T.Color(other),T.LinearSRGBColorSpace,T.SRGBColorSpace);
 const base=[first.r*255,first.g*255,first.b*255],stripe=[second.r*255,second.g*255,second.b*255];
 for(let y=0;y<c.height;y++)for(let u=0;u<c.width;u++){
  const isStripe=kind==='awning' ? Math.floor(u/51)%2===1 : u<34||u>478||y<22||y>490;
  const k=(y*c.width+u)*4,v=(u%3===0?-4:2)+(y%3===0?-5:2)+Math.sin(u*.045+y*.018)*2.8+smoothNoise(r,5);
  const col=isStripe?stripe:base;
  for(let j=0;j<3;j++)px.data[k+j]=cl(col[j]+v);px.data[k+3]=255;
 }
 x.putImageData(px,0,0);
 x.strokeStyle='rgba(218,195,155,.74)';x.lineWidth=2;for(const q of [8,14,498,504]){x.beginPath();x.moveTo(q,0);x.lineTo(q,512);x.stroke();}
 x.strokeStyle='rgba(225,205,165,.7)';for(const q of [8,14,498,504]){x.beginPath();x.moveTo(0,q);x.lineTo(512,q);x.stroke();}
 if(kind==='banner'){
  // Generic original ornamental lozenge; no letter, emblem or identifiable insignia.
  x.strokeStyle='rgba(216,181,117,.83)';x.lineWidth=5;
  for(const [cx,cy,ra] of [[256,256,80],[256,256,56],[256,108,18],[256,404,18]]){x.beginPath();x.moveTo(cx,cy-ra);x.lineTo(cx+ra*.65,cy);x.lineTo(cx,cy+ra);x.lineTo(cx-ra*.65,cy);x.closePath();x.stroke();}
  x.strokeStyle='rgba(216,181,117,.4)';x.lineWidth=2;for(let k=0;k<12;k++){x.beginPath();x.moveTo(40+k*36,42);x.lineTo(55+k*36,55);x.stroke();}
 }
 const tx=new T.CanvasTexture(c);tx.colorSpace=T.SRGBColorSpace;tx.anisotropy=4;return tx;
}
function woodTexture(){
 const c=document.createElement('canvas');c.width=256;c.height=512;const ctx=c.getContext('2d'),r=rng(seed+127);
 const px=ctx.createImageData(c.width,c.height);
 for(let y=0;y<c.height;y++)for(let x=0;x<c.width;x++){
  const i=(y*c.width+x)*4,grain=Math.sin(x*.48+Math.sin(y*.036+x*.016)*2.9)*5+Math.sin(x*.085+Math.sin(y*.007)*1.2)*10+smoothNoise(r,6);
  px.data[i]=cl(94+grain);px.data[i+1]=cl(67+grain*.75);px.data[i+2]=cl(45+grain*.5);px.data[i+3]=255;
 }
 ctx.putImageData(px,0,0);const tx=new T.CanvasTexture(c);tx.colorSpace=T.SRGBColorSpace;tx.anisotropy=4;return tx;
}
const woodTx=woodTexture(),wood=new T.MeshStandardMaterial({map:woodTx,bumpMap:woodTx,bumpScale:.012,roughness:.93}),lightWood=new T.MeshStandardMaterial({color:0xa38a65,map:woodTx,bumpMap:woodTx,bumpScale:.008,roughness:.93}),iron=new T.MeshStandardMaterial({color:0x4d4234,metalness:.45,roughness:.6}),brass=new T.MeshStandardMaterial({color:0x9d794d,metalness:.7,roughness:.36});
const potteryColors=[0x805138,0xa77850,0x877b63,0x6f7c68,0x625b47],fruitColors=[0x9c5d29,0xb48836,0x8a4032,0x788546];
const palette=[[0x9c704f,0xc7b18a],[0x687d78,0xb9af92],[0x8d4c40,0xcba77e],[0x747664,0xc9b991],[0x9f815d,0xd0b998]];
const makeBlock=(g,geom,mat,name,x,y,z)=>{const m=new T.Mesh(geom,mat);m.name=name;m.position.set(x,y,z);m.castShadow=true;m.receiveShadow=true;g.add(m);return m;};
const box=(g,name,x,y,z,w,h,d,material=wood)=>makeBlock(g,new T.BoxGeometry(w,h,d),material,name,x,y,z);
function stick(g,name,a,b,r,material=wood){
 const va=new T.Vector3(...a),vb=new T.Vector3(...b),d=vb.clone().sub(va),m=makeBlock(g,new T.CylinderGeometry(r,r,d.length(),9),material,name,...va.clone().add(vb).multiplyScalar(.5).toArray());
 m.quaternion.setFromUnitVectors(new T.Vector3(0,1,0),d.normalize());return m;
}
function pot(g,x,y,z,h,r,col,wide=false){
 const m=new T.MeshStandardMaterial({color:col,roughness:.76,metalness:0});
 const pp=(wide?[[0,0],[.62,.015],[.9,.12],[1.0,.4],[.94,.67],[.98,.95],[1,.98],[.89,.98],[.86,.8],[.79,.55],[.53,.22],[0,.17]]:[[0,0],[.62,.02],[.68,.13],[.96,.32],[1,.50],[.84,.66],[.58,.8],[.56,.94],[.68,.96],[.7,1],[.56,1],[.45,.95],[.44,.75],[.64,.45],[.49,.20],[0,.16]]).map(([a,b])=>new T.Vector2(a*r,b*h));
 return makeBlock(g,new T.LatheGeometry(pp,20),m,'market-pot',x,y,z);
}
function canopy(g,mat,seam,top){
 const nx=24,nz=8,positions=[],uv=[],idx=[];
 for(let j=0;j<=nz;j++)for(let i=0;i<=nx;i++){
  const s=j/nz,u=i/nx,x=(u-.5)*2.30,y=top+.39*(1-s)-.029*Math.sin(Math.PI*s)*Math.abs(Math.sin(u*3*Math.PI)),z=-.62+(seam+.62)*s;
  positions.push(x,y,z);uv.push(u,s);
  if(i&&j){const a=j*(nx+1)+i,b=a-nx-1;idx.push(b-1,a-1,b,b,a-1,a);}
 }
 const geo=new T.BufferGeometry();geo.setAttribute('position',new T.Float32BufferAttribute(positions,3));geo.setAttribute('uv',new T.Float32BufferAttribute(uv,2));geo.setIndex(idx);geo.computeVertexNormals();const m=makeBlock(g,geo,mat,'fixed-canopy',0,0,0);return {mesh:m,minY:Math.min(...positions.filter((_,i)=>i%3===1)),front:positions.slice(-(nx+1)*3)};
}
const slots=[];
for(let side of [-1,1]){
 const hs=meta.houses.filter(h=>Math.sign(h.x)===side).sort((a,b)=>b.z-a.z);
 for(let k=0;k<hs.length-1;k++){
  const lo=hs[k+1].box.max[2],hi=hs[k].box.min[2],c=(lo+hi)/2;
  for(const off of [0,.22,-.22,.4,-.4]){
   const z=c+off,half=1.23,x=side*2.49;
   if(z-half<lo+.08||z+half>hi-.08)continue;
   const aa=side===1?[1.19,3.17]:[-3.17,-1.19],test=new T.Box3(new T.Vector3(aa[0],1.08,z-half),new T.Vector3(aa[1],4.35,z+half));
   if(staticWorld.some(b=>gap(b,test)<.055)||slots.some(s=>s.test.distanceToPoint(test.getCenter(new T.Vector3()))<1.6))continue;
   slots.push({side,x,z,test,gap:[lo,hi]});break;
  }
 }
}
slots.sort((a,b)=>b.z-a.z||a.side-b.side);
if(slots.length<4)throw Error('Not enough collision-free market pitches: '+slots.length);
const selected=slots.slice(0,4),stalls=[],r=rng(seed+913);
// A market camera sees distant trees through the narrow street. Compact only
// instances outside the actual camera frustum; retain all potentially visible
// instances with generous wind margin. Far trees cannot cast market shadows.
const marketSun=scene.children.find(o=>o.isDirectionalLight);
marketSun.shadow.mapSize.set(1024,1024);
marketSun.target.position.set(0,2,-17);
marketSun.position.set(-19,38,9);
Object.assign(marketSun.shadow.camera,{left:-24,right:24,top:24,bottom:-24,near:1,far:95});
marketSun.shadow.camera.updateProjectionMatrix();marketSun.shadow.normalBias=.028;
const forestGroup=scene.getObjectByName('nexus-tevy-cc0-forest'),forestInstances=[];
if(!forestGroup)throw Error('Missing actual background forest');
forestGroup.traverse(o=>{
 if(!o.isInstancedMesh)return;o.castShadow=false;
 o.geometry.computeBoundingSphere();
 const source=[];for(let i=0;i<o.count;i++){const m=new T.Matrix4();o.getMatrixAt(i,m);const sphere=o.geometry.boundingSphere.clone().applyMatrix4(m).applyMatrix4(o.matrixWorld);sphere.radius+=1.1;source.push({m,sphere});}
 forestInstances.push({mesh:o,source});
});
const frustum=new T.Frustum(),viewProj=new T.Matrix4();
function updateVisibleForest(){
 camera.updateMatrixWorld(true);viewProj.multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse);frustum.setFromProjectionMatrix(viewProj);
 let all=0,visible=0;for(const {mesh,source} of forestInstances){
  let n=0;for(const {m,sphere} of source){all++;if(!frustum.intersectsSphere(sphere))continue;mesh.setMatrixAt(n++,m);}
  mesh.count=n;mesh.instanceMatrix.needsUpdate=true;mesh.computeBoundingSphere();visible+=n;
 }
 return {all,visible};
}

const tri=new T.Triangle(),temp=new T.Vector3();
function localBounds(mesh){
 mesh.geometry.computeBoundingBox();mesh.updateMatrix();
 return mesh.geometry.boundingBox.clone().applyMatrix4(mesh.matrix);
}
function snapBox(box){return {min:box.min.toArray(),max:box.max.toArray()};}
function buildStall(slot,index){
 const role=wanted[index%wanted.length],group=new T.Group(),yaw=slot.side>0?-Math.PI/2:Math.PI/2,y=surface(slot.x,slot.z);
 group.position.set(slot.x,y,slot.z);group.rotation.y=yaw;scene.add(group);group.updateMatrixWorld(true);
 const [c,c2]=palette[(Math.floor(r()*palette.length)+index)%palette.length],tx=clothTexture(c,c2,index,role),mat=new T.MeshStandardMaterial({map:tx,bumpMap:tx,bumpScale:.012,roughness:.91,side:T.DoubleSide});
 const top=role==='awning'?2.42:2.62,seam=.68,front=.49,back=-.46,postX=1.05;
 const feet=[];
 for(const xx of [-postX,postX])for(const zz of [back,front]){
  const h=zz===back&&role==='awning'?top+.37:top+.12;
  const at=new T.Vector3(xx,0,zz).applyMatrix4(group.matrixWorld);
  const floor=surface(at.x,at.z),lift=Math.max(0,floor-y),drop=Math.max(0,y-floor);
  const post=box(group,'support-post',xx,(h-drop)/2,zz,.105,h+drop,.105);
  const b=localBounds(post),bottom=new T.Vector3(xx,b.min.y,zz).applyMatrix4(group.matrixWorld);
  feet.push({point:bottom.toArray(),ground:floor,error:Math.abs(bottom.y-floor)});
  for(const hy of [.13,.77])box(group,'iron-brace',xx,hy,zz,.114,.018,.114,iron);
 }
 const beamY=top+.055,beam=stick(group,'front-cloth-anchor-beam',[-1.12,beamY,seam],[1.12,beamY,seam],.031,wood);
 for(const xx of [-postX,postX]){
  stick(group,'front-arm',[xx,beamY,front],[xx,beamY,seam],.036,wood);
  stick(group,'front-brace',[xx,.96,front],[xx,1.50,back],.027,wood);
  stick(group,'rear-top-arm',[xx,top+.37,back],[xx,beamY,seam],.028,wood);
 }
 if(role==='awning')stick(group,'back-canopy-beam',[-1.12,top+.39,-.62],[1.12,top+.39,-.62],.028,wood);
 else stick(group,'rear-beam',[-1.06,top+.11,back],[1.06,top+.11,back],.028,wood);
 // Tabletop planks and basket shelf.
 for(let j=0;j<6;j++)box(group,'counter-plank',0,.99,-.45+j*.18,2.18,.07,.173,lightWood);
 box(group,'bottom-shelf',0,.22,0,2.10,.06,.83,lightWood);
 for(let i=0;i<8;i++)box(group,'back-panel',-1.01+i*.289,.60,-.46,.272,.65,.035,wood);
 const type=(index+Math.floor(seed%3))%3;
 if(type===0){
  for(const [i,x] of [-.78,-.35,.14,.61].entries()){
   const h=.23+r()*.21,rad=.11+r()*.07;pot(group,x,1.03,-.12,h,rad,potteryColors[(i+index)%potteryColors.length]);
   pot(group,x+.06,1.03,.25,.12+r()*.07,.105,potteryColors[(i+index+2)%potteryColors.length],true);
  }
  pot(group,-.68,.255,-.1,.38,.19,potteryColors[0]);
  pot(group,.58,.255,-.1,.42,.2,potteryColors[2]);
 }else if(type===1){
  for(const [i,cx] of [-.68,0,.68].entries()){
   box(group,'produce-crate-base',cx,1.045,0,.57,.035,.49,lightWood);
   for(const sign of [-1,1]){box(group,'crate-side',cx+sign*.274,1.115,0,.026,.15,.49,wood);box(group,'crate-end',cx,1.115,sign*.235,.55,.15,.022,wood);}
   const fm=new T.MeshStandardMaterial({color:fruitColors[(index+i)%fruitColors.length],roughness:.61});for(let j=0;j<3;j++)for(let k=0;k<3;k++){
    const fr=.063+.012*r(),f=makeBlock(group,new T.SphereGeometry(fr,9,7),fm,'fruit',cx+(j-1)*.15+(.5-r())*.025,1.12+fr,(k-1)*.137+(.5-r())*.02);f.scale.y=.87+r()*.17;
   }
  }
  for(const x of [-.66,.62])box(group,'stored-crate',x,.37,-.04,.45,.23,.34,lightWood);
 }else{
  for(let i=0;i<4;i++)for(let j=0;j<3;j++){
   const pm=new T.MeshStandardMaterial({color:palette[(i+j+index)%palette.length][0],roughness:1});const x=-.8+i*.52,sy=1.06+j*.039;
   box(group,'folded-textile',x+.015*Math.sin(j+i),sy,0,.44,.039,.44-j*.021,pm);
  }
  pot(group,.60,.255,-.05,.28,.15,potteryColors[1],true);
 }
 let canopyData=null;
 if(role==='awning')canopyData=canopy(group,mat,seam,top);
 const cloth=createFabricMesh(T,{nx:role==='awning'?16:12,ny:role==='awning'?6:11,width:role==='awning'?2.16:1.28,height:role==='awning'?.42:.85,top,wind:role==='awning'?5.8:4.5,seed:seed+index*73+7},mat);
 cloth.mesh.name='animated-'+role;cloth.mesh.position.z=seam;group.add(cloth.mesh);
 const width=role==='awning'?2.16:1.28,loops=[];
 for(let i=0;i<=cloth.sim.nx;i+=2){
  const x=-width/2+i*width/cloth.sim.nx,m=makeBlock(group,new T.TorusGeometry(.039,.005,6,14),brass,'cloth-loop',x,top+.035,seam);m.rotation.y=Math.PI/2;loops.push({mesh:m,index:i});
 }
 // Distances are checked against actual static rendered mesh bounding boxes in local stall coordinates.
 const obstacles=group.children.filter(m=>m.isMesh&&m!==cloth.mesh&&m!==canopyData?.mesh&&m.name!=='cloth-loop').map(m=>({name:m.name,box:localBounds(m)}));
 const staticBox=new T.Box3();for(const o of obstacles)staticBox.union(o.box);if(canopyData)staticBox.union(localBounds(canopyData.mesh));
 const actualWorld=staticBox.clone().applyMatrix4(group.matrixWorld);
 const staticGap=Math.min(...staticWorld.map(b=>gap(b,actualWorld)));
 if(staticGap<.035||feet.some(f=>f.error>.012)||Math.min(Math.abs(actualWorld.min.x),Math.abs(actualWorld.max.x))<1.35)throw Error('Static stall ground/house/lane collision '+JSON.stringify({index,staticGap,feet,box:snapBox(actualWorld)}));
 const beamBox=localBounds(beam),actualLoops=loops.map(l=>{const b=localBounds(l.mesh),x=cloth.sim.positions[l.index*3],p=new T.Vector3(x,top,seam);return {index:l.index,center:l.mesh.position.toArray(),tetherGap:b.distanceToPoint(p),beamGap:gap(b,beamBox)}});
 if(actualLoops.some(l=>l.tetherGap>.006||l.beamGap>.007))throw Error('Missing actual anchor attachment');
 return {role,index,group,cloth,top,seam,width,canopyData,obstacles,staticBox,actualWorld,staticGap,feet,actualLoops,kind:['pottery','produce','folded textiles'][type],colors:[c,c2],slot,metrics:{ticks:0,pinError:0,minLane:Infinity,minGround:Infinity,minStaticGap:Infinity,minOtherGap:Infinity,minCanopyFree:Infinity,maxStretch:0,maxZRange:0,triangleTests:0,collisionCount:0,geometryError:0}};
}
for(let i=0;i<selected.length;i++)stalls.push(buildStall(selected[i],i));
for(const a of stalls)for(const b of stalls)if(a.index<b.index&&gap(a.actualWorld,b.actualWorld)<.035)throw Error('Static stalls intersect');
let lastTick=-1,lastFrame=-1;
const dynBoxes=[];
function clothTick(tick){
 dynBoxes.length=0;
 for(const s of stalls){
  const p=s.cloth.sim.seek(tick),m=s.cloth.sim.metric(),count=s.cloth.sim.nx+1,triangles=s.cloth.sim.triangles;
  const b=new T.Box3();let pinError=0,freeTop=Infinity;
  for(let i=0;i<p.length;i+=3){
   temp.set(p[i],p[i+1],p[i+2]+s.seam);b.expandByPoint(temp);
   if(i/3<count){const ideal=-s.width/2+i/3*s.width/s.cloth.sim.nx;pinError=Math.max(pinError,Math.hypot(p[i]-ideal,p[i+1]-s.top,p[i+2]));}
   else freeTop=Math.min(freeTop,s.top-p[i+1]);
  }
  const dyn=b.clone().applyMatrix4(s.group.matrixWorld),mtr=s.metrics;
  const lane=s.slot.side>0?dyn.min.x:-dyn.max.x,ground=dyn.min.y-s.group.position.y;
  const away=Math.min(...staticWorld.map(o=>gap(o,dyn)));
  if(!m.finite||m.maxStretch>.055||pinError>1e-9||lane<1.13||ground<1.70||freeTop<.009||away<.034)throw Error('Fabric bounds/anchor failed '+JSON.stringify({seed,tick,index:s.index,role:s.role,lane,ground,pinError,stretch:m.maxStretch,freeTop,away}));
  // Conservative exact triangle-vs-actual-static-mesh AABB test if coarse bounds meet.
  for(const o of s.obstacles){
   const d=gap(o.box,b);mtr.minStaticGap=Math.min(mtr.minStaticGap,d);
   if(!o.box.intersectsBox(b))continue;
   for(let k=0;k<triangles.length;k+=3){
    for(const [v,j] of [[tri.a,triangles[k]],[tri.b,triangles[k+1]],[tri.c,triangles[k+2]]])v.set(p[j*3],p[j*3+1],p[j*3+2]+s.seam);
    mtr.triangleTests++;
    if(o.box.intersectsTriangle(tri)){mtr.collisionCount++;throw Error('Cloth triangle crosses actual obstacle bounds '+JSON.stringify({tick,index:s.index,obstacle:o.name}));}
   }
  }
  if(s.canopyData){
   const a=s.canopyData.mesh.geometry.attributes.position;const minCanopy=Math.min(...Array.from({length:a.count},(_,i)=>a.getY(i)));
   // canopy and free cloth are in disjoint y half-spaces except the intentional sewn attachment edge.
   if(minCanopy<s.top-.000002||freeTop<.009)throw Error('Free valance crosses canopy');
  }
  mtr.ticks++;mtr.pinError=Math.max(mtr.pinError,pinError);mtr.minLane=Math.min(mtr.minLane,lane);mtr.minGround=Math.min(mtr.minGround,ground);mtr.minOtherGap=Math.min(mtr.minOtherGap,away);mtr.minCanopyFree=Math.min(mtr.minCanopyFree,freeTop);mtr.maxStretch=Math.max(mtr.maxStretch,m.maxStretch);mtr.maxZRange=Math.max(mtr.maxZRange,m.zRange);
  dynBoxes.push({stall:s,b:dyn});
 }
 for(const {stall:s,b} of dynBoxes)for(const k of stalls)if(k.index!==s.index){const d=gap(b,k.actualWorld);if(d<.035)throw Error('Cloth meets neighboring stall');s.metrics.minOtherGap=Math.min(s.metrics.minOtherGap,d);}
 for(let i=0;i<dynBoxes.length;i++)for(let j=i+1;j<dynBoxes.length;j++)if(gap(dynBoxes[i].b,dynBoxes[j].b)<.035)throw Error('Cloth-to-cloth intersection');
}
function advance(n){
 if(!Number.isInteger(n)||n<0||n>=120||n<lastFrame)throw Error('Non-monotonic or invalid market source frame');
 for(let k=lastTick+1;k<=n*4;k++)clothTick(k);lastTick=n*4;lastFrame=n;
 for(const s of stalls){
  const m=s.cloth.seekFrame(n);s.metrics.geometryError=Math.max(s.metrics.geometryError,m.actualGeometryError);
  if(m.actualGeometryError>2e-6)throw Error('Render mesh differs from solved cloth');
 }
}
async function poseHash(){
 const values=[];for(const s of stalls){values.push(s.index,s.cloth.sim.nx,s.cloth.sim.ny);const a=s.cloth.mesh.geometry.attributes.position;for(let i=0;i<a.count;i++)values.push(...[a.getX(i),a.getY(i),a.getZ(i)].map(v=>Math.round(v*1e6)));}
 const buf=new Int32Array(values),raw=await crypto.subtle.digest('SHA-256',buf.buffer);return [...new Uint8Array(raw)].map(x=>x.toString(16).padStart(2,'0')).join('');
}
const routeMeta=()=>({world:JSON.stringify(['historical-market-cloth-v1',seed,wanted]),actor:null,townSeed:seed,townHouses:meta.houses.length,townProps:meta.goods.length,clothRoles:wanted,marketStalls:stalls.map(s=>({index:s.index,role:s.role,kind:s.kind,colors:s.colors,position:s.group.position.toArray(),staticBounds:snapBox(s.actualWorld),staticGap:s.staticGap,feet:s.feet,loops:s.actualLoops,clothVertices:s.cloth.mesh.geometry.attributes.position.count,clothTriangles:s.cloth.mesh.geometry.index.count/3,minLaneStatic:s.slot.side>0?s.actualWorld.min.x:-s.actualWorld.max.x,canopyFixed:!!s.canopyData})),checks:meta.checks});
window.marketMeta=routeMeta();
window.marketMetrics=()=>({tick:lastTick,stalls:stalls.map(s=>({index:s.index,role:s.role,...s.metrics}))});
window.marketPose=async n=>{advance(n);return {frame:n,pose:await poseHash(),metrics:window.marketMetrics()};};
window.setup=q=>{
 if(q.market_cloth_route!=='historical-market-cloth-v1'||q.scene!=='city'||q.location!=='city'||q.light!=='day'||q.wet||q.actor_profile||q.crowd_count!==0||q.layout!==seed||q.frames<1||q.frames>120||q.market_cloth_roles?.join(',')!==wanted.join(',')||q.camera&&!['push','arc','pull'].includes(q.camera))throw Error('Unsupported market cloth shot');
 return routeMeta();
};
window.frame=async(n,v=0,fixed=false)=>{
 advance(n);
 const z0=stalls[0].slot.z,t=n/30,travel=fixed?0:t*.16;
 const side=stalls[0].slot.side;
 const focal=v===1?(stalls.find(s=>s.role==='banner')||stalls[0]):stalls[0];const fs=focal.slot.side,fz=focal.slot.z;
 const views=[
  {eye:[-side*.98,2.9,z0+3.7-travel],look:[side*2.18,2.65,z0+.12],fov:53},
  {eye:[-fs*.88,2.85,fz+3.0-travel],look:[fs*2.14,2.94,fz],fov:48},
  {eye:[0,4.8,z0+7.3+travel],look:[0,2.65,z0-2.3],fov:62}
 ];
 const c=views[v];camera.fov=c.fov;camera.updateProjectionMatrix();camera.position.set(...c.eye);camera.lookAt(...c.look);
 world.update(camera,t);stuffs.update(t,0,10);const visibleForest=updateVisibleForest();renderer.render(scene,camera);
 return {frame:n,view:v,actor:null,townSeed:seed,townHouses:8,townProps:4,marketStalls:stalls.length,clothRoles:wanted,pose:await poseHash(),metrics:window.marketMetrics(),time:t,visibleForest,pos:camera.position.toArray(),position:{x:camera.position.x,y:camera.position.y,z:camera.position.z},triangles:renderer.info.render.triangles,draws:renderer.info.render.calls,jpeg:renderer.domElement.toDataURL('image/jpeg',.94).split(',')[1]};
};
window.drawFrame=(q,i,offset=0)=>{window.setup(q);return window.frame(i+offset,q.camera==='arc'?1:q.camera==='pull'?2:0,false);};
window.marketReady=true;window.ready=true;
