import * as T from 'three';import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {exactBytes,boneKey} from './rocketbox_cast.mjs';import {createRocketboxClearing} from './rocketbox_environment.mjs';
const pins=await fetch('./rocketbox_pins.json').then(r=>r.json());
const donorPin={file:'Action_pick_up_from_a_table.glb',sha256:'5fdd3c2a8476c74119b4a5f1e56c74f5b3410338d8103144052a0fa7de41e2c4',bytes:86132},restPin={file:'KinemIQ_Mannequin.glb',sha256:'3d1306e089f6374dc48fa6eb1354e94bd2ef4a8b1a90886ae23821cbfda93d3d',bytes:804836};
let scene,renderer,camera,world,actor,donor,mapRows,sourceTracks,boneMap,orig,boneRest,poses,groups,heldPose,box,table,gripConfig,handRel,approachCorrection;
const v=new T.Vector3(),k=x=>boneKey(x.name);
const map={'pelvis':'bip01 pelvis','spine_01':'bip01 spine','spine_02':'bip01 spine1','spine_03':'bip01 spine2','neck_01':'bip01 neck','Head':'bip01 head'};
for(const lr of ['l','r']){
 for(const [s,t] of Object.entries({clavicle:'clavicle',upperarm:'upperarm',lowerarm:'forearm',hand:'hand',thigh:'thigh',calf:'calf',foot:'foot',ball:'toe0'}))map[s+'_'+lr]='bip01 '+lr+' '+t;
 for(const [i,f] of ['thumb','index','middle','ring','pinky'].entries())for(let n=1;n<=3;n++)map[f+'_0'+n+'_'+lr]='bip01 '+lr+' finger'+i+(n===1?'':String(n-1));
}
function bindWorld(model){const out=new Map();model.traverse(o=>{if(o.isSkinnedMesh)for(let j=0;j<o.skeleton.bones.length;j++){const b=o.skeleton.bones[j],m=o.skeleton.boneInverses[j].clone().invert(),p=new T.Vector3(),q=new T.Quaternion(),s=new T.Vector3();m.decompose(p,q,s);out.set(b.name,{p,q});}});return out;}
async function loadActor(seed,root='./assets/rocketbox/'){
 renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});renderer.setSize(innerWidth,innerHeight);renderer.toneMapping=T.ACESFilmicToneMapping;renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFShadowMap;document.body.appendChild(renderer.domElement);scene=new T.Scene();camera=new T.PerspectiveCamera(43,innerWidth/innerHeight,.04,260);world=await createRocketboxClearing({scene,renderer,seed,basisRoot:window.__rocketboxBasisRoot||'./vendor/node_modules/three/examples/jsm/libs/basis/'});
 const loader=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);await MeshoptDecoder.ready;const p=pins.models.Male_Adult_01;
 const [g,d,ref]=await Promise.all([exactBytes('./assets/rocketbox/',p).then(x=>loader.parseAsync(x,'')),exactBytes(window.__pickupDonorRoot||root,donorPin).then(x=>loader.parseAsync(x,'')),exactBytes(window.__pickupDonorRoot||root,restPin).then(x=>loader.parseAsync(x,''))]);actor=g.scene;donor=d.scene;scene.add(actor);actor.updateMatrixWorld(true);
 const rb=bindWorld(actor),db=bindWorld(ref.scene),src=new Map();donor.traverse(o=>src.set(o.name,o));boneMap=new Map();orig=[];actor.traverse(o=>{if(o.isBone){boneMap.set(k(o),o);orig.push([o,o.position.clone(),o.quaternion.clone()])}if(o.isMesh){o.castShadow=true;o.receiveShadow=true;o.frustumCulled=false;}});
 mapRows=[];for(const [s,t] of Object.entries(map)){let sb=db.get(s),tb=boneMap.get(t),tr=tb?{p:tb.getWorldPosition(new T.Vector3()),q:tb.getWorldQuaternion(new T.Quaternion())}:null,node=src.get(s);if(!sb||!tb||!tr||!node)throw Error('Missing mapped bind: '+s+' '+t);mapRows.push({s,t,node,tb,sb,tr});}
 const m=new Map(mapRows.map(r=>[r.tb,r]));mapRows=[];actor.traverse(o=>{if(m.has(o))mapRows.push(m.get(o))});
 handRel={};for(const lr of ['l','r']){const h=boneMap.get('bip01 '+lr+' hand'),i=boneMap.get('bip01 '+lr+' finger1'),mid=boneMap.get('bip01 '+lr+' finger2'),p=boneMap.get('bip01 '+lr+' finger4');handRel[lr]=h.getWorldQuaternion(new T.Quaternion()).invert().multiply(anatomy(h,i,mid,p));}
 sourceTracks=d.animations[0].tracks.map(t=>{const i=t.name.lastIndexOf('.'),node=src.get(t.name.slice(0,i)),prop=t.name.slice(i+1);if(!node)throw Error(t.name);return{node,prop,interp:t.createInterpolant()}});
 groups={};for(const [key,names] of Object.entries({leftsole:['foot','calf','toe0'].map(x=>'bip01 l '+x),rightsole:['foot','calf','toe0'].map(x=>'bip01 r '+x),lthumb:['bip01 l finger02','bip01 l finger01'],lindex:['bip01 l finger12','bip01 l finger11'],lmiddle:['bip01 l finger22','bip01 l finger21'],lhand:['bip01 l hand','bip01 l finger1','bip01 l finger0']})){groups[key]=[];actor.traverse(m=>{if(!m.isSkinnedMesh)return;const {position:p,skinIndex:ix,skinWeight:w}=m.geometry.attributes;let ids=[];for(let i=0;i<p.count;i++){let j=0;for(let p=1;p<4;p++)if(w.getComponent(i,p)>w.getComponent(i,j))j=p;const n=k(m.skeleton.bones[ix.getComponent(i,j)]);if(names.includes(n))ids.push(i)}if(ids.length)groups[key].push([m,ids])});}
 return {donorDuration:d.animations[0].duration,tracks:sourceTracks.length,mapped:mapRows.length,boneNames:mapRows.map(r=>[r.s,r.t]),samples:Object.fromEntries(Object.entries(groups).map(([k,g])=>[k,g.reduce((n,v)=>n+v[1].length,0)])),sourceRestPelvis:db.get('pelvis').p.toArray(),targetRestPelvis:mapRows.find(r=>r.s==='pelvis').tr.p.toArray()};
};
function points(g){const r=[];for(const [m,ids] of g)for(const i of ids){m.getVertexPosition(i,v).applyMatrix4(m.matrixWorld);r.push(v.toArray())}return r;}
function gap(a,b){let dist=1,pair=null;for(const x of a)for(const y of b){const d=Math.hypot(...x.map((n,i)=>n-y[i]));if(d<dist){dist=d;pair=[x,y]}}return{dist,pair};}
function anatomy(h,i,m,p){const wp=o=>o.getWorldPosition(new T.Vector3()),y=wp(m).sub(wp(h)).normalize(),x=wp(i).sub(wp(p));x.addScaledVector(y,-x.dot(y)).normalize();const z=x.clone().cross(y).normalize();return new T.Quaternion().setFromRotationMatrix(new T.Matrix4().makeBasis(x,y,z));}
function setWorldQ(o,q){o.quaternion.copy(o.parent.getWorldQuaternion(new T.Quaternion()).invert().multiply(q).normalize());o.updateMatrixWorld(true)}
function alignBone(b,c,sourceB,sourceC){const a=c.getWorldPosition(new T.Vector3()).sub(b.getWorldPosition(new T.Vector3())).normalize(),d=sourceC.getWorldPosition(new T.Vector3()).sub(sourceB.getWorldPosition(new T.Vector3())).normalize();setWorldQ(b,new T.Quaternion().setFromUnitVectors(a,d).multiply(b.getWorldQuaternion(new T.Quaternion())))}
function sourceJoint(name){return mapRows.find(r=>r.s===name).node;}
function correctArm(lr){
 const t=n=>boneMap.get('bip01 '+lr+' '+n),s=n=>sourceJoint(n+'_'+lr),up=t('upperarm'),lo=t('forearm'),h=t('hand');
 // Preserve exact target segment lengths while correcting direction to actual authored donor joint chains.
 alignBone(up,lo,s('upperarm'),s('lowerarm'));alignBone(lo,h,s('lowerarm'),s('hand'));
 const desired=anatomy(s('hand'),s('index_01'),s('middle_01'),s('pinky_01')).multiply(handRel[lr].clone().invert());setWorldQ(h,desired);
}
function aimBone(b,c,point){const a=c.getWorldPosition(new T.Vector3()).sub(b.getWorldPosition(new T.Vector3())).normalize(),d=point.clone().sub(b.getWorldPosition(new T.Vector3())).normalize();setWorldQ(b,new T.Quaternion().setFromUnitVectors(a,d).multiply(b.getWorldQuaternion(new T.Quaternion())))}
function solveArm(lr,wrist,desiredQ){const t=n=>boneMap.get('bip01 '+lr+' '+n),up=t('upperarm'),lo=t('forearm'),h=t('hand'),a=up.getWorldPosition(new T.Vector3()),b=lo.getWorldPosition(new T.Vector3()),c=h.getWorldPosition(new T.Vector3()),l1=a.distanceTo(b),l2=b.distanceTo(c),delta=wrist.clone().sub(a),d=delta.length(),dir=delta.normalize();if(d>=l1+l2-.001||d<=Math.abs(l1-l2)+.001)throw Error('Pickup corrected wrist unreachable');
 const along=(l1*l1-l2*l2+d*d)/(2*d),perp=Math.sqrt(Math.max(0,l1*l1-along*along));let bend=b.clone().sub(a).addScaledVector(dir,-b.clone().sub(a).dot(dir)).normalize();const elbow=a.clone().addScaledVector(dir,along).addScaledVector(bend,perp);aimBone(up,lo,elbow);aimBone(lo,h,wrist);setWorldQ(h,desiredQ);const error=h.getWorldPosition(new T.Vector3()).distanceTo(wrist);if(error>.001)throw Error('Actual wrist IK mismatch '+error);return error;}
function approach(frame){if(!approachCorrection)return;const h=boneMap.get('bip01 l hand'),p=h.getWorldPosition(new T.Vector3()),q=h.getWorldQuaternion(new T.Quaternion()),rawCenter=h.localToWorld(approachCorrection.local.clone()),rawAxis=approachCorrection.axis.clone().applyQuaternion(q);
 // Bounded authored pickup correction: roll/pitch wrist about contact axis to approach box from above.
 const t=Math.max(0,Math.min(1,(frame-1)/7)),w=t*t*(3-2*t),rot=new T.Quaternion().setFromAxisAngle(rawAxis,approachCorrection.angle*w),targetQ=rot.multiply(q),target=rawCenter.sub(approachCorrection.local.clone().applyQuaternion(targetQ));
 // pre-contact rise keeps wrist and forearm above the tabletop; zero correction at grip latch.
 if(frame<8)target.y+=.060*Math.sin(Math.PI*t);
 if(target.distanceTo(p)>.19)throw Error('Pickup correction outside bounded reach');solveArm('l',target,targetQ);}
function poseFrame(frame){
 for(const t of sourceTracks){const x=t.interp.evaluate(frame/30);if(t.prop==='position')t.node.position.fromArray(x);else if(t.prop==='quaternion')t.node.quaternion.fromArray(x).normalize();}
 donor.updateMatrixWorld(true);for(const [o,p,q] of orig){o.position.copy(p);o.quaternion.copy(q);}actor.position.set(0,0,0);actor.updateMatrixWorld(true);
 const pelvis=mapRows[0]; // actual map traversal pelvis first
 for(const r of mapRows){const delta=r.node.getWorldQuaternion(new T.Quaternion()).multiply(r.sb.q.clone().invert()),desired=delta.multiply(r.tr.q),parent=r.tb.parent.getWorldQuaternion(new T.Quaternion());r.tb.quaternion.copy(parent.invert().multiply(desired).normalize());r.tb.updateMatrixWorld(true);}
 const pRow=mapRows.find(r=>r.s==='pelvis'),sourcePos=pRow.node.getWorldPosition(new T.Vector3()),ratio=pRow.tr.p.y/pRow.sb.p.y,desired=pRow.tr.p.clone().add(sourcePos.clone().sub(pRow.sb.p).multiplyScalar(ratio));pRow.tb.position.copy(pRow.tb.parent.worldToLocal(desired));actor.updateMatrixWorld(true);
 correctArm('l');correctArm('r');if(heldPose&&frame>=8){for(const [bone,q] of heldPose)bone.quaternion.copy(q);actor.updateMatrixWorld(true);}
 const pLeft=points(groups.leftsole),pRight=points(groups.rightsole),low=Math.min(...pLeft.map(x=>x[1]),...pRight.map(x=>x[1]));actor.position.y=-low;actor.updateMatrixWorld(true);approach(frame);actor.updateMatrixWorld(true);
 const pos=n=>boneMap.get(n).getWorldPosition(new T.Vector3()).toArray(),th=points(groups.lthumb),ix=points(groups.lindex),mi=points(groups.lmiddle),grip=gap(th,ix);
 const r={frame,hip:pos('bip01 pelvis'),leftWrist:pos('bip01 l hand'),rightWrist:pos('bip01 r hand'),fingerGap:grip,thumbMiddleGap:gap(th,mi),correction:-low,feet:[Math.min(...points(groups.leftsole).map(p=>p[1])),Math.min(...points(groups.rightsole).map(p=>p[1]))]};
 return r;
}
function boxWorldPose(n){if(n<=8)return;const wrist=boneMap.get('bip01 l hand');box.position.copy(wrist.localToWorld(gripConfig.local.clone()));box.quaternion.copy(wrist.getWorldQuaternion(new T.Quaternion()).multiply(gripConfig.localQuat));box.updateMatrixWorld(true);}
function inside(m,p,margin=0){const q=m.worldToLocal(new T.Vector3(...p)),s=m.geometry.parameters;return Math.abs(q.x)<s.width/2-margin&&Math.abs(q.y)<s.height/2-margin&&Math.abs(q.z)<s.depth/2-margin;}
function surfaceDistance(m,p){const q=m.worldToLocal(new T.Vector3(...p)),s=m.geometry.parameters;const v=[Math.abs(q.x)-s.width/2,Math.abs(q.y)-s.height/2,Math.abs(q.z)-s.depth/2];return Math.max(...v);}
function allVertices(){const r=[];actor.traverse(m=>{if(!m.isSkinnedMesh)return;for(let i=0;i<m.geometry.attributes.position.count;i++){m.getVertexPosition(i,v).applyMatrix4(m.matrixWorld);r.push(v.toArray())}});return r;}
window.configureGrip=()=>{
 let r=poseFrame(8);const wh=boneMap.get('bip01 l hand'),[ra,rb]=r.fingerGap.pair.map(p=>new T.Vector3(...p)),midRaw=ra.clone().add(rb).multiplyScalar(.5),rawQ=wh.getWorldQuaternion(new T.Quaternion()),axisRaw=rb.clone().sub(ra).normalize(),localRaw=wh.worldToLocal(midRaw.clone()),axisLocal=axisRaw.clone().applyQuaternion(rawQ.clone().invert());let best={y:Infinity,a:0};for(let a=-1.1;a<=1.11;a+=.10){const q=new T.Quaternion().setFromAxisAngle(axisRaw,a).multiply(rawQ),y=localRaw.clone().applyQuaternion(q).y;if(y<best.y)best={y,a};}approachCorrection={local:localRaw,axis:axisLocal,angle:best.a};r=poseFrame(8);heldPose=orig.filter(([b])=>k(b).startsWith('bip01 l finger')).map(([b])=>[b,b.quaternion.clone()]);
 const [a,b]=r.fingerGap.pair.map(p=>new T.Vector3(...p)),axis=b.clone().sub(a);axis.y=0;axis.normalize();const mid=a.clone().add(b).multiplyScalar(.5),thickness=Math.abs(b.clone().sub(a).dot(axis))-.0015;
 box=new T.Mesh(new T.BoxGeometry(thickness,.028,.022),new T.MeshStandardMaterial({color:0xb5935f,roughness:.82}));box.position.copy(mid);box.quaternion.setFromUnitVectors(new T.Vector3(1,0,0),axis);box.castShadow=true;box.receiveShadow=true;scene.add(box);box.updateMatrixWorld(true);
 const wrist=boneMap.get('bip01 l hand'),local=wrist.worldToLocal(mid.clone()),localQuat=wrist.getWorldQuaternion(new T.Quaternion()).invert().multiply(box.quaternion.clone());const restPos=box.position.clone(),restQuat=box.quaternion.clone();
 const top=box.position.y-.014;table=new T.Group();scene.add(table);
 const mat=new T.MeshStandardMaterial({color:0x6c4931,roughness:.84});const post=new T.Mesh(new T.BoxGeometry(.009,top-.014,.009),mat);post.position.set(mid.x,(top-.014)/2,mid.z+.009);table.add(post);const board=new T.Mesh(new T.BoxGeometry(.019,.014,.025),mat);board.position.set(mid.x,top-.007,mid.z);table.add(board);const base=new T.Mesh(new T.BoxGeometry(.20,.025,.20),mat);base.position.set(mid.x,.0125,mid.z);table.add(base);table.children.forEach(o=>{o.castShadow=true;o.receiveShadow=true});scene.updateMatrixWorld(true);
 gripConfig={local,localQuat,restPos,restQuat,top,board};return {pos:restPos.toArray(),quat:restQuat.toArray(),dimensions:[thickness,.028,.022],tableTop:top};
};
window.sample=(n,render=false)=>{
 const r=poseFrame(n);if(!gripConfig)return r;
 if(n<=8){box.position.copy(gripConfig.restPos);box.quaternion.copy(gripConfig.restQuat);box.updateMatrixWorld(true);}else boxWorldPose(n);
 const body=allVertices(),th=points(groups.lthumb),ix=points(groups.lindex);
 const distances=g=>g.map(p=>surfaceDistance(box,p)),td=distances(th),id=distances(ix),overlap=body.filter(p=>inside(box,p,.002)).length;
 let floor=Infinity;const dims=box.geometry.parameters;for(const x of[-1,1])for(const y of[-1,1])for(const z of[-1,1])floor=Math.min(floor,box.localToWorld(new T.Vector3(x*dims.width/2,y*dims.height/2,z*dims.depth/2)).y);
 r.object={pos:box.position.toArray(),quat:box.quaternion.toArray(),bottom:floor,tableTop:gripConfig.top,thumbNear:Math.min(...td.map(Math.abs)),indexNear:Math.min(...id.map(Math.abs)),overlap,tableHits:table.children.map(o=>body.filter(p=>inside(o,p,.002)).length),thumbContacts:td.filter(x=>Math.abs(x)<.003).length,indexContacts:id.filter(x=>Math.abs(x)<.003).length};
 if(render){camera.position.set(1.65,1.48,3.2);camera.lookAt(0,.95,.13);renderer.render(scene,camera);r.jpeg=renderer.domElement.toDataURL('image/jpeg',.95).split(',')[1];}
 return r;
};
function woodGrain(){const c=document.createElement('canvas');c.width=c.height=512;const ctx=c.getContext('2d'),im=ctx.createImageData(512,512);for(let y=0;y<512;y++)for(let x=0;x<512;x++){let v=Math.sin(y*.12+Math.sin(x*.015)*2.4)+.46*Math.sin(y*.37+Math.sin(x*.037)*1.7)+.24*Math.sin(y*1.11+x*.031),seam=Math.min(y%128,128-y%128)<1.0?-24:0;let n=(Math.sin(x*19.31+y*73.13)*43758.5453)%1;const z=4*(n-.5)+v*8+seam,ii=4*(y*512+x);im.data[ii]=Math.round(145+z);im.data[ii+1]=Math.round(111+z*.84);im.data[ii+2]=Math.round(73+z*.64);im.data[ii+3]=255;}ctx.putImageData(im,0,0);const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=4;return t;}
window.configureRealTable=cfg=>{
 poseFrame(8);scene.remove(box,table);
 const oldPos=gripConfig.restPos.clone(),oldQ=gripConfig.restQuat.clone(),center=oldPos.add(new T.Vector3(...cfg.boxLocalOffset).applyQuaternion(oldQ));
 const mat=new T.MeshStandardMaterial({color:0x651e24,roughness:.84});box=new T.Mesh(new T.BoxGeometry(...cfg.boxDimensions),mat);box.position.copy(center);box.quaternion.copy(oldQ);box.castShadow=true;box.receiveShadow=true;scene.add(box);box.updateMatrixWorld(true);
 // Unbranded paper carton, original procedural print details (no change to simple collision geometry).
 const seam=new T.Mesh(new T.PlaneGeometry(cfg.boxDimensions[2]*.72,.004),new T.MeshStandardMaterial({color:0xd9c8ac,roughness:.92}));seam.rotation.y=Math.PI/2;seam.position.set(cfg.boxDimensions[0]/2+.0002,cfg.boxDimensions[1]*.40,0);box.add(seam);
 const w=boneMap.get('bip01 l hand'),t=cfg.table,local=w.worldToLocal(center.clone()),localQuat=w.getWorldQuaternion(new T.Quaternion()).invert().multiply(oldQ.clone());table=new T.Group();table.position.set(t.center[0],0,t.center[1]);table.rotation.y=t.yaw;scene.add(table);const wood=new T.MeshStandardMaterial({color:0xc3a784,map:woodGrain(),roughness:.8}),topMat=new T.MeshStandardMaterial({color:0xe7d7bd,map:woodGrain(),roughness:.78});
 const part=(width,height,depth,x,y,z,mat)=>{const o=new T.Mesh(new T.BoxGeometry(width,height,depth),mat);o.position.set(x,y,z);o.castShadow=true;o.receiveShadow=true;table.add(o);return o};
 const board=part(t.width,t.slabThickness,t.depth,0,t.top-t.slabThickness/2,0,topMat);
 for(const sx of [-1,1])for(const sz of [-1,1])part(t.legWidth,t.top-t.slabThickness,t.legWidth,sx*(t.width/2-t.legInset),(t.top-t.slabThickness)/2,sz*(t.depth/2-t.legInset),wood);
 scene.updateMatrixWorld(true);gripConfig={local,localQuat,restPos:center.clone(),restQuat:oldQ,top:t.top,board};return {pos:center.toArray(),q:oldQ.toArray(),dimensions:cfg.boxDimensions,table:t};
};
function actualCollisionTriangles(){const colliders=[box,...table.children].map(m=>{const p=m.geometry.parameters;return {m,inv:m.matrixWorld.clone().invert(),bound:new T.Box3(new T.Vector3(-p.width/2+.001,-p.height/2+.001,-p.depth/2+.001),new T.Vector3(p.width/2-.001,p.height/2-.001,p.depth/2-.001)),count:0}});const tri=new T.Triangle();actor.traverse(m=>{if(!m.isSkinnedMesh)return;const p=m.geometry.attributes.position,ix=m.geometry.index,verts=[];for(let i=0;i<p.count;i++)verts.push(m.getVertexPosition(i,new T.Vector3()).applyMatrix4(m.matrixWorld));for(const c of colliders){const loc=verts.map(v=>v.clone().applyMatrix4(c.inv));const n=ix?ix.count:p.count;for(let i=0;i<n;i+=3){tri.set(loc[ix?ix.getX(i):i],loc[ix?ix.getX(i+1):i+1],loc[ix?ix.getX(i+2):i+2]);if(c.bound.intersectsTriangle(tri))c.count++;}}});return colliders.map(c=>c.count)}
window.resizePickupBox=(w,h,d)=>{box.geometry.dispose();box.geometry=new T.BoxGeometry(w,h,d);for(const ch of box.children){ch.position.x=w/2+.0001;}return box.geometry.parameters;};
window.finalSample=(n,render=false)=>{
 const r=window.sample(n,false);const object=r.object;object.triangleHits=actualCollisionTriangles();object.contactSides={};for(const [name,g] of [['thumb',groups.lthumb],['index',groups.lindex]]){const dims=box.geometry.parameters,pointsLocal=points(g).map(p=>box.worldToLocal(new T.Vector3(...p)));object.contactSides[name]=[-1,1].map(s=>pointsLocal.filter(p=>Math.abs(p.x-s*dims.width/2)<.003&&Math.abs(p.y)<=dims.height/2&&Math.abs(p.z)<=dims.depth/2).length)}
 const ray=new T.Raycaster(new T.Vector3(),new T.Vector3(0,-1,0));r.soleRays={};for(const side of ['left','right']){const ps=points(groups[side+'sole']),p=ps.reduce((a,b)=>a[1]<b[1]?a:b);ray.ray.origin.set(p[0],p[1]+2,p[2]);const hit=ray.intersectObject(world.ground,false)[0];if(!hit)throw Error('Actual pickup sole lacks ray');r.soleRays[side]={point:p,ground:hit.point.toArray(),gap:p[1]-hit.point.y}}
 if(render){const u=n/18;camera.position.set(1.10-.18*u,1.40,3.0-.22*u);camera.lookAt(.03,.94,.35);renderer.render(scene,camera);r.jpeg=renderer.domElement.toDataURL('image/jpeg',.95).split(',')[1];}return r;
};
window.debugArm=n=>{poseFrame(n);const t=nm=>boneMap.get('bip01 l '+nm).getWorldPosition(new T.Vector3()).toArray(),s=nm=>mapRows.find(r=>r.s===nm).node.getWorldPosition(new T.Vector3()).toArray();return {target:['upperarm','forearm','hand'].map(t),source:['upperarm_l','lowerarm_l','hand_l'].map(s),targetGrip:gap(points(groups.lthumb),points(groups.lindex))}};
window.geometry=n=>{const row=window.sample(n);return {row,vertices:allVertices(),thumb:points(groups.lthumb),index:points(groups.lindex)}};
const cfg={
  "boxDimensions": [
    0.013170335052158139,
    0.1,
    0.041999999999999996
  ],
  "boxLocalOffset": [
    0,
    -0.04100000000000001,
    0.012
  ],
  "oppositeFingerContacts": [
    [
      4,
      0
    ],
    [
      0,
      7
    ]
  ],
  "table": {
    "center": [
      0.2650198128914565,
      0.7644494228787088
    ],
    "yaw": -0.0,
    "width": 0.44,
    "depth": 0.42,
    "top": 0.7267106722781135,
    "slabThickness": 0.025,
    "legWidth": 0.032,
    "legInset": 0.033
  },
  "allBodyVerticesNoInteriorHits": true
};

const version='rocketbox-pickup-v1';let key=null,meta=null;
function valid(q){const a=q?.actor_profile;return q?.rocketbox_version===version&&q.rocketbox_clip==='pickup_carton'&&q.rocketbox_asset==='Male_Adult_01'&&q.scene==='forest'&&q.location==='forest'&&q.light==='day'&&q.wet===false&&q.parked===true&&q.action==='default'&&q.crowd_count===0&&!q.rocketbox_prop&&!q.rocketbox_source_start&&!q.stationary_version&&!q.stationary_track&&!q.gait&&!q.gait_track&&!q.textured_lead&&!q.tevy_forest&&a&&/^[a-f0-9]{16}$/.test(a.id)&&Number.isInteger(a.age)&&a.age>=18&&a.age<=65&&a.female===false&&a.wardrobe==='modern_neutral'&&Number.isInteger(q.layout)&&q.layout>=0&&q.layout<=0xffffffff&&q.rocketbox_frames===37&&Number.isInteger(q.rocketbox_group)&&q.rocketbox_group>=0&&Number.isInteger(q.start)&&q.start>=q.rocketbox_group&&Number.isInteger(q.frames)&&q.frames>0&&q.start+q.frames<=q.rocketbox_group+37&&['push','arc','pull'].includes(q.camera);}
const keyFor=q=>JSON.stringify([q.rocketbox_version,q.layout,q.rocketbox_group,q.rocketbox_frames,q.rocketbox_asset,q.rocketbox_clip,q.actor_profile]);
window.setup=async q=>{if(!valid(q))throw Error('Unsupported exact carton pickup route');const next=keyFor(q);if(next!==key){const s=await loadActor(q.layout),g=window.configureGrip(),real=window.configureRealTable(cfg),dims=window.resizePickupBox(.011170335052158139,.1,.042);key=next;let tris=0,skins=0;actor.traverse(o=>{if(o.isMesh)tris+=(o.geometry.index?.count||o.geometry.attributes.position.count)/3;if(o.isSkinnedMesh)skins++});if(orig.length!==80||tris!==7440||s.mapped!==52||s.tracks!==67||Math.abs(s.donorDuration-.8)>1e-6)throw Error('Changed verified actor or pickup donor');meta={...s,...world.counts,world:key,actor:q.actor_profile.id,asset:q.rocketbox_asset,modelSha256:pins.models.Male_Adult_01.sha256,donorSha256:donorPin.sha256,mannequinSha256:restPin.sha256,bones:orig.length,triangles:tris,skinned:skins,clip:'Action_pick_up_from_a_table',material:'burgundy-carton/procedural-oak-v1',table:real.table,boxDimensions:[dims.width,dims.height,dims.depth],restPos:gripConfig.restPos.toArray(),restQuat:gripConfig.restQuat.toArray(),localGrip:gripConfig.local.toArray(),localGripQuat:gripConfig.localQuat.toArray(),sourceGraspFrame:8,outputGraspFrame:16,outputFrames:37};}return meta;};
function stamp(row){const wrist=boneMap.get('bip01 l hand');row.wristQuaternion=wrist.getWorldQuaternion(new T.Quaternion()).toArray();row.gripLocal=wrist.worldToLocal(box.position.clone()).toArray();row.gripLocalQuat=wrist.getWorldQuaternion(new T.Quaternion()).invert().multiply(box.quaternion.clone()).toArray();row.pose=orig.flatMap(([b])=>[...b.position.toArray(),...b.quaternion.toArray()].map(x=>Math.round(x*10000)||0));row.pose.push(...[...actor.position.toArray(),...actor.quaternion.toArray()].map(x=>Math.round(x*10000)||0));return row;}
function rowAt(n){if(!Number.isInteger(n)||n<0||n>=37)throw Error('Outside certified carton pickup');const r=stamp(window.finalSample(n/2,false)),o=r.object; r.outputFrame=n;if(o.triangleHits.length!==6||o.triangleHits.some(v=>v!==0)||o.overlap||o.tableHits.some(v=>v!==0)||o.bottom<meta.table.top-.001||n>=16&&(o.contactSides.thumb[0]<1||o.contactSides.index[1]<1)||Math.abs(Math.min(...Object.values(r.soleRays).map(v=>v.gap)))>.003)throw Error('Actual pickup geometry/contact failure');return r;}
function cameraProof(q,n,row){const f=n/36,az=T.MathUtils.degToRad(22-8*f),dist=2.2-.06*f;camera.position.set(.12+Math.sin(az)*dist,1.43,.28+Math.cos(az)*dist);camera.lookAt(.10,1.13,.34);camera.updateMatrixWorld(true);const project=p=>p.clone().project(camera).toArray();const pts={head:project(boneMap.get('bip01 head').getWorldPosition(new T.Vector3())),hand:project(boneMap.get('bip01 l hand').getWorldPosition(new T.Vector3())),carton:project(box.position),tableCorners:[]};const b=gripConfig.board,dim=b.geometry.parameters;for(const x of [-1,1])for(const z of [-1,1])pts.tableCorners.push(project(b.localToWorld(new T.Vector3(x*dim.width/2,dim.height/2,z*dim.depth/2))));for(const p of [pts.head,pts.hand,pts.carton,...pts.tableCorners])if(Math.abs(p[0])>.92||Math.abs(p[1])>.96||p[2]<-1||p[2]>1)throw Error('Pickup head/hand/carton/table crop failed');return{...pts,position:camera.position.toArray(),target:[.10,1.13,.34],framing:'medium-actor-grip-v1'};}
window.drawFrame=(q,i,offset)=>{if(keyFor(q)!==key||!Number.isInteger(i)||i<0||i>=q.frames||offset!==q.start-q.rocketbox_group)throw Error('Pickup world/clock mismatch');const n=offset+i,row=rowAt(n),cam=cameraProof(q,n,row);renderer.render(scene,camera);return{actor:meta.actor,modelSha256:meta.modelSha256,donorSha256:meta.donorSha256,pos:{x:row.hip[0],y:row.hip[1],z:row.hip[2]},pickup:row,pose:row.pose,cameraProof:cam,triangles:renderer.info.render.triangles,jpeg:renderer.domElement.toDataURL('image/jpeg',.95).split(',')[1]};};
window.advanceRocketboxPickup=n=>rowAt(n);
window.ready=true;
