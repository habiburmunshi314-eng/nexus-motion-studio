/** Original fixed-door geometry and measured skinned-mesh contact. Only two
 * exact female Rocketbox actors and one authored knock clip. No door opening. */
import * as T from 'three';
export const doorCalibration={
 Female_Adult_01:{sha256:'7babb8654de360c819570a4e0ebf81484e23e81b00811f5ecd22917986fa83e7',x:-.27616584414481327,z:.5362844553451781},
 Female_Adult_08:{sha256:'aa224d151f61740dacb5b49c7c47b0eb7934ddb277a79c32b8030cdd99108d0f',x:-.2761443600546033,z:.5363136169130401},
};
export function validDoorPlan(q){
 return q?.rocketbox_clip==='knock_door'?!!doorCalibration[q.rocketbox_asset]&&q.rocketbox_prop==='fixed-door-v1'&&q.rocketbox_frames===95&&q.rocketbox_source_start===undefined:true;
}
const key=n=>n.replace(/^.*[|:]/,'').trim().toLowerCase().replace(/[\s_-]+/g,' ');
export function collectDoorSamples(model){
 const list=[];const counts={rightHand:0,leftHand:0,body:0};
 model.traverse(mesh=>{if(!mesh.isSkinnedMesh)return;const {position,skinIndex:ix,skinWeight:w}=mesh.geometry.attributes,names=mesh.skeleton.bones.map(b=>key(b.name)),groups=[];
  for(let i=0;i<position.count;i++){let best=0;for(let j=1;j<4;j++)if(w.getComponent(i,j)>w.getComponent(i,best))best=j;const k=names[ix.getComponent(i,best)],g=k==='bip01 r hand'||k.startsWith('bip01 r finger')?'rightHand':k==='bip01 l hand'||k.startsWith('bip01 l finger')?'leftHand':'body';groups.push(g);counts[g]++;}
  list.push({mesh,groups});
 });
 if(Object.values(counts).some(v=>v<10))throw Error('Missing actual door mesh sample groups');
 return {list,counts};
}
export function doorGeometry(front,cal){
 if(!front?.isMesh||front.parent?.name!=='Fixed cabin door')throw Error('Missing actual rendered closed door mesh');
 front.updateMatrixWorld(true);const b=new T.Box3().setFromObject(front,true),size=b.getSize(new T.Vector3());
 if(Math.abs(b.min.z-cal.z)>1e-7||Math.abs(size.x-.88)>1e-7||Math.abs(size.y-2.06)>1e-7||Math.abs(size.z-.065)>1e-7)throw Error('Actual door plane changed');
 return {frontZ:b.min.z,centerX:(b.min.x+b.max.x)/2,width:size.x,height:size.y,depth:size.z};
}
export function doorEvidence(contact,cal,front){
 const v=new T.Vector3(),knobCenter=new T.Vector3(cal.x-.32,1.02,cal.z-.018),bounds={rightHand:{proj:-Infinity,p:null},leftHand:{proj:-Infinity,p:null},body:{proj:-Infinity,p:null}};
 let knobClearance=Infinity;
 for(const {mesh,groups} of contact.list)for(let i=0;i<groups.length;i++){mesh.getVertexPosition(i,v).applyMatrix4(mesh.matrixWorld);const g=bounds[groups[i]];if(groups[i]==='rightHand')knobClearance=Math.min(knobClearance,v.distanceTo(knobCenter)-.028);if(v.z>g.proj){g.proj=v.z;g.p=v.toArray();}}
 const face=doorGeometry(front,cal),hand=bounds.rightHand.p,gap=face.frontZ-bounds.rightHand.proj,bodyGap=face.frontZ-bounds.body.proj,leftGap=face.frontZ-bounds.leftHand.proj;
 // Entire front facade lies on or behind plane except the knob. Protrusion
 // at most .046m; observed body clearance must exceed it. Near-contact
 // hand must remain away from knob, trim and any raised panel geometry.
 if(![gap,bodyGap,leftGap].every(Number.isFinite)||gap<-.002||bodyGap<.049||leftGap<.46||!hand||!Number.isFinite(knobClearance)||knobClearance<.002||
 (gap<=.015&&(Math.abs(hand[0]-cal.x)>.30||hand[1]<1.30||hand[1]>1.80)))throw Error('Door contact/clearance failed '+JSON.stringify({gap,bodyGap,leftGap,hand}));
 let rayGap=null;
 if(gap<=.015){const ray=new T.Raycaster(new T.Vector3(...hand),new T.Vector3(0,0,1),0,.025),hit=ray.intersectObject(front,false)[0];
 if(!hit||Math.abs(hit.distance-gap)>1e-7)throw Error('Actual door surface ray misses knock contact');rayGap=hit.distance;}
 return{rightGap:gap,bodyGap,leftGap,rightPoint:hand,bodyPoint:bounds.body.p,leftPoint:bounds.leftHand.p,rayGap,knobClearance};
}
function woodMap(){
 const canvas=document.createElement('canvas');canvas.width=512;canvas.height=1024;const c=canvas.getContext('2d');
 const g=c.createLinearGradient(0,0,512,0);g.addColorStop(0,'#6c4729');g.addColorStop(.3,'#997049');g.addColorStop(.65,'#805737');g.addColorStop(1,'#634226');c.fillStyle=g;c.fillRect(0,0,512,1024);
 for(let i=0;i<420;i++){const x=(i*137.5)%512;c.strokeStyle=i%3?'rgba(40,23,16,.09)':'rgba(245,205,139,.09)';c.lineWidth=.7+(i%5)*.55;c.beginPath();c.moveTo(x,0);c.bezierCurveTo(x+3*Math.sin(i),320,x+7*Math.cos(i),720,x-2,1024);c.stroke();}
 for(const y of [56,548]){c.strokeStyle='rgba(40,22,10,.45)';c.lineWidth=6;c.strokeRect(46,y,420,408);c.strokeStyle='rgba(230,188,118,.34)';c.lineWidth=3;c.strokeRect(52,y+6,408,396);}
 const map=new T.CanvasTexture(canvas);map.colorSpace=T.SRGBColorSpace;map.anisotropy=2;return map;
}
function plasterMap(){
 const canvas=document.createElement('canvas');canvas.width=canvas.height=256;const ctx=canvas.getContext('2d'),im=ctx.createImageData(256,256);
 let state=11231;for(let i=0;i<256*256;i++){state=(Math.imul(state,1664525)+1013904223)>>>0;const x=i%256,y=i>>8,noise=((state>>>24)-128)*.09,mottled=8*Math.sin(x*.047+4*Math.sin(y*.031))+5*Math.cos(y*.057+x*.027);for(let j=0;j<3;j++)im.data[i*4+j]=[198,182,155][j]+noise+mottled;im.data[i*4+3]=255;}
 ctx.putImageData(im,0,0);const map=new T.CanvasTexture(canvas);map.colorSpace=T.SRGBColorSpace;map.wrapS=map.wrapT=T.RepeatWrapping;map.anisotropy=4;return map;
}
export function createDoorContext(scene,cal){
 const door=new T.Group();door.name='Fixed cabin door';door.position.set(cal.x,0,cal.z);
 const wood=new T.MeshStandardMaterial({map:woodMap(),color:0xffffff,roughness:.65}),panel=new T.MeshStandardMaterial({color:0x61422d,roughness:.70}),trim=new T.MeshStandardMaterial({color:0xa68c6a,roughness:.72}),brass=new T.MeshStandardMaterial({color:0xb39a55,metalness:.79,roughness:.31});
 const plaster=new T.MeshStandardMaterial({map:plasterMap(),color:0xffffff,roughness:.95}),stone=new T.MeshStandardMaterial({color:0x726d61,roughness:.96}),roofMat=new T.MeshStandardMaterial({color:0x55402d,roughness:.84}),glass=new T.MeshStandardMaterial({color:0x71838a,roughness:.28,metalness:.12});
 function box(w,h,d,x,y,z,mat){const o=new T.Mesh(new T.BoxGeometry(w,h,d),mat);o.position.set(x,y,z);o.castShadow=o.receiveShadow=true;door.add(o);return o;}
 const front=box(.88,2.06,.065,0,1.03,.0325,wood);
 for(const y of [.44,1.62])box(.65,.5,.010,0,y,.008,panel);
 box(.065,2.13,.10,-.475,1.065,.05,trim);box(.065,2.13,.10,.475,1.065,.05,trim);box(1.02,.075,.10,0,2.17,.05,trim);
 const knob=new T.Mesh(new T.SphereGeometry(.028,16,12),brass);knob.position.set(-.32,1.02,-.018);knob.castShadow=true;door.add(knob);
 // Compact woodland cottage, never a floating disconnected door. Front
 // walls have genuine aperture and a separate window recess.
 box(.54,2.60,.16,-.82,1.3,.11,plaster);
 box(.54,2.60,.16,1.99,1.3,.11,plaster);
 box(1.17,.91,.16,1.135,.455,.11,plaster);box(1.17,.79,.16,1.135,2.205,.11,plaster);
 box(1.02,.39,.16,0,2.405,.11,plaster);
 box(1.17,.90,.045,1.135,1.36,.17,glass);
 box(.08,1.06,.11,.55,1.37,.07,trim);box(.08,1.06,.11,1.72,1.37,.07,trim);
 for(const yy of [.87,1.37,1.87])box(1.25,.055,.11,1.135,yy,.07,trim);box(.05,1.05,.11,1.135,1.37,.07,trim);
 for(const x of [-1.09,2.26]){box(.18,2.60,2.45,x,1.30,1.35,wood);for(let k=0;k<13;k++)box(.18,.025,2.45,x,.15+k*.19,1.35,trim);}
 box(3.35,.20,2.45,.585,.10,1.35,stone);
 box(3.35,2.6,.14,.585,1.30,2.52,plaster);
 // Gable roof slopes across the front, tile-line details on a real shell.
 for(const sign of [-1,1]){const slab=box(2.00,.10,2.83,.585+sign*.93,2.97,1.30,roofMat);slab.rotation.z=-sign*.39;
  for(let i=0;i<9;i++){const d=(i+.5)/9*1.88;box(.019,.027,2.85,.585+sign*(d+.02),3.38-d*.411,1.30,wood).rotation.z=-sign*.39;}
 }
 const gableShape=new T.Shape();gableShape.moveTo(-1.09,2.61);gableShape.lineTo(.585,3.36);gableShape.lineTo(2.26,2.61);gableShape.closePath();
 const gable=new T.Mesh(new T.ShapeGeometry(gableShape),plaster.clone());gable.material.side=T.DoubleSide;gable.position.z=.13;door.add(gable);
 for(const x of [-.95,2.11])box(.09,2.60,.035,x,1.30,.018,wood);
 // Timber crossbars and stone plinth outside the aperture/contact region.
 for(const x of [-.82,1.99])for(let j=0;j<4;j++)box(.52,.035,.025,x,.16+j*.08,.013,stone);
 box(1.35,.09,.035,1.135,.35,.018,wood);box(1.35,.08,.035,1.135,2.20,.018,wood);
 box(3.35,.08,.035,.585,2.56,.018,wood);box(.04,.38,.035,0,2.405,.018,wood);
 const fascia=box(3.43,.075,.08,.585,2.62,.012,roofMat);fascia.rotation.z=0;
 scene.add(door);door.updateMatrixWorld(true);return{door,front};
}
