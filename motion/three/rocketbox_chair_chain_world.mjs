/** One persistent, calibrated M01 chair in world space, independent of clip state. */
import * as T from 'three';
export const VERSION='persistent-m01-chair-v1';
export const ANCHOR=Object.freeze([.015938483795337115,0,-.39557389013443933]);
export const YAW=-Math.PI;
const CAL=Object.freeze({cx:2.36309062595641e-12,cz:-.4854492187534236,w:.50,d:.40,top:.4460785816993832,backZ:-.7754492187534235,hipZ:-.4604492187534236});
export function chairContext(scene,ground,{anchor=ANCHOR,yaw=YAW}={}){
 if(anchor.length!==3||anchor.some((x,i)=>!Number.isFinite(x)||Math.abs(x-ANCHOR[i])>2e-6)||!Number.isFinite(yaw)||Math.abs(yaw-YAW)>1e-8)throw Error('Unverified persistent chair anchor');
 const {cx,cz,w,d,top,backZ,hipZ}=CAL,chair=new T.Group();chair.name='chair-01';chair.position.set(...anchor);chair.rotation.y=yaw;scene.add(chair);
 const wood=new T.MeshStandardMaterial({color:0x6b4b32,roughness:.78}),upholstery=new T.MeshStandardMaterial({color:0x56695b,roughness:.91});
 function box(w,h,d,x,y,z,material,name){const o=new T.Mesh(new T.BoxGeometry(w,h,d),material);o.name=name;o.position.set(x,y,z);o.castShadow=o.receiveShadow=true;chair.add(o);return o;}
 const pad=box(w,.055,d,cx,top-.0275,cz,upholstery,'chair_pad'),legs=[];
 for(const sx of [-1,1])for(const sz of [-1,1])legs.push(box(.045,top-.055,.045,cx+sx*(w/2-.035),(top-.055)/2,cz+sz*(d/2-.035),wood,'chair_leg'));
 for(const sx of [-1,1])box(.042,.43,.045,cx+sx*(w/2-.035),top+.20,backZ,wood,'chair_back_post');
 box(w,.15,.045,cx,top+.31,backZ,wood,'chair_back_rail');scene.updateMatrixWorld(true);
 const ray=new T.Raycaster(new T.Vector3(),new T.Vector3(0,-1,0),0,5);let maxGroundError=0;const p=new T.Vector3();
 for(const o of legs){o.getWorldPosition(p);ray.ray.origin.set(p.x,3,p.z);const h=ray.intersectObject(ground,false)[0];if(!h)throw Error('Chair leg outside actual ground');const bb=new T.Box3().setFromObject(o,true);maxGroundError=Math.max(maxGroundError,Math.abs(h.point.y-bb.min.y));}
 if(maxGroundError>1e-6)throw Error('Chair legs not grounded');
 const bounds=chair.children.map(o=>{const b=new T.Box3().setFromObject(o,true);return{name:o.name,min:b.min.toArray(),max:b.max.toArray()}});
 const stats={...CAL,version:VERSION,objectId:'chair-01',anchor:[...anchor],yaw,center:pad.getWorldPosition(new T.Vector3()).toArray(),meshCount:8,legs:4,maxGroundError,bounds};
 return {chair,pad,stats,fit:{...CAL,pad}};
}
// Clip actual deformed triangles against the actual cushion's horizontal footprint.
// A triangle can cross the pad edge below its top even when no original vertex is inside.
function clipAxis(poly,axis,value,keepGreater){const out=[];for(let i=0;i<poly.length;i++){const a=poly[i],b=poly[(i+1)%poly.length],ina=keepGreater?a[axis]>=value:a[axis]<=value,inb=keepGreater?b[axis]>=value:b[axis]<=value;if(ina)out.push(a);if(ina!==inb){const t=(value-a[axis])/(b[axis]-a[axis]);out.push(a.clone().lerp(b,t));}}return out;}
function clippedSurfaceY(records,footprint,top,bottom){let minimum=Infinity,contacts=0;for(const {vertices,ix,count} of records)for(let j=0;j<count;j+=3){const a=vertices[ix?ix.getX(j):j],b=vertices[ix?ix.getX(j+1):j+1],c=vertices[ix?ix.getX(j+2):j+2];if(Math.max(a.x,b.x,c.x)<footprint.min.x||Math.min(a.x,b.x,c.x)>footprint.max.x||Math.max(a.z,b.z,c.z)<footprint.min.z||Math.min(a.z,b.z,c.z)>footprint.max.z||Math.max(a.y,b.y,c.y)<bottom||Math.min(a.y,b.y,c.y)>top)continue;let poly=[a,b,c];for(const [axis,value,g] of [['x',footprint.min.x,true],['x',footprint.max.x,false],['z',footprint.min.z,true],['z',footprint.max.z,false]]){poly=clipAxis(poly,axis,value,g);if(!poly.length)break;}if(!poly.length)continue;const lo=Math.min(...poly.map(v=>v.y)),hi=Math.max(...poly.map(v=>v.y));if(lo>top||hi<bottom)continue;if(lo<bottom-.001)throw Error('Actual actor triangle crosses fixed cushion bottom');minimum=Math.min(minimum,lo);contacts++;}return{minimum:Number.isFinite(minimum)?minimum:null,contacts};}
export function inspectChairPose(model,ctx,n){
 const seating=n>=305,chair=ctx.chair,pad=ctx.pad,{cx,cz,w,d,top}=ctx.fit,body=[],patch=[],p=new T.Vector3();model.updateMatrixWorld(true);chair.updateMatrixWorld(true);
 const worldInverse=chair.matrixWorld.clone().invert();const tri=new T.Triangle(),meshBounds=new T.Box3(),wa=new T.Vector3(),wb=new T.Vector3(),wc=new T.Vector3();let hardTriangleHits=0,padTriangleHits=0,deepPadTriangleHits=0,softPadContactTriangles=0,supportNearTriangles=0;const triangleRecords=[];const boxes=chair.children.filter(o=>o!==pad).map(o=>new T.Box3().setFromObject(o,true).expandByScalar(-.001));let hits=0,closest=Infinity;
 if(!seating){pad.scale.y=1;pad.position.y=top-.0275;pad.updateMatrixWorld(true);}
 
 model.traverse(m=>{if(!m.isSkinnedMesh)return;const vertices=[];for(let i=0;i<m.geometry.attributes.position.count;i++){m.getVertexPosition(i,p).applyMatrix4(m.matrixWorld);vertices.push(p.clone());for(const b of boxes){if(b.containsPoint(p))hits++;closest=Math.min(closest,b.distanceToPoint(p));}p.applyMatrix4(worldInverse);body.push(p.clone());const ix=m.geometry.attributes.skinIndex,wt=m.geometry.attributes.skinWeight;let seat=false;for(let j=0;j<4;j++)if(wt.getComponent(i,j)>.25&&/bip01 (pelvis|[lr] thigh)/i.test(m.skeleton.bones[ix.getComponent(i,j)].name.replace(/^.*[|:]/,'').trim().toLowerCase().replace(/[\s_-]+/g,' ')))seat=true;if(seat&&Math.abs(p.x-cx)<=w/2&&Math.abs(p.z-cz)<=d/2)patch.push(p.clone());}
 const ix=m.geometry.index, count=ix?.count||vertices.length;for(let j=0;j<count;j+=3){const a=vertices[ix?ix.getX(j):j],b=vertices[ix?ix.getX(j+1):j+1],c=vertices[ix?ix.getX(j+2):j+2];if(!a||!b||!c)throw Error('Incomplete actual actor triangles');tri.set(a,b,c);meshBounds.makeEmpty().expandByPoint(a).expandByPoint(b).expandByPoint(c);for(const box of boxes)if(box.intersectsBox(meshBounds)&&box.intersectsTriangle(tri))hardTriangleHits++;}
 triangleRecords.push({vertices,ix,count});
 });
 const lowest=patch.length?Math.min(...patch.map(p=>p.y)):null,padBottom=top-.055;
 const footprint=new T.Box3().setFromObject(pad,true).expandByScalar(-.001),surface=seating?clippedSurfaceY(triangleRecords,footprint,top+.006,padBottom+.001):{minimum:null,contacts:0};
 const physicalMin=lowest===null?surface.minimum:surface.minimum===null?lowest:Math.min(lowest,surface.minimum),required=seating&&physicalMin!==null?Math.max(0,top-physicalMin-.002):0;
 if(required>.020)throw Error('Actual clipped triangle requires compression beyond calibrated cushion limit '+JSON.stringify({n,required,physicalMin,lowest,surface}));
 const compression=required,padTop=top-compression;
 pad.scale.y=(padTop-padBottom)/.055;pad.position.y=(padTop+padBottom)/2;pad.updateMatrixWorld(true);
 const padBox=new T.Box3().setFromObject(pad,true).expandByScalar(-.001);if(seating)padBox.max.y=padTop-.0020001;const deepBox=padBox.clone();deepBox.max.y=padTop-.0060001;const surfaceBox=padBox.clone();surfaceBox.max.y=padTop+.001;const nearBox=padBox.clone();nearBox.max.y=padTop+.006;for(const {vertices,ix,count} of triangleRecords)for(let j=0;j<count;j+=3){tri.set(vertices[ix?ix.getX(j):j],vertices[ix?ix.getX(j+1):j+1],vertices[ix?ix.getX(j+2):j+2]);if(padBox.intersectsTriangle(tri))padTriangleHits++;if(seating&&deepBox.intersectsTriangle(tri))deepPadTriangleHits++;if(seating&&surfaceBox.intersectsTriangle(tri))softPadContactTriangles++;if(seating&&nearBox.intersectsTriangle(tri))supportNearTriangles++;}
 const slab=body.filter(p=>Math.abs(p.x-cx)<=w/2&&Math.abs(p.z-cz)<=d/2&&p.y>padBottom&&p.y<padTop-.0020001),penetration=slab.length?padTop-Math.min(...slab.map(p=>p.y)):0,seatContact=patch.filter(p=>Math.abs(p.y-padTop)<.015).length,vertexSeatGap=lowest===null?null:lowest-padTop,seatGap=physicalMin===null?null:physicalMin-padTop;
 if(body.length!==4803||hits||hardTriangleHits||padTriangleHits||deepPadTriangleHits||penetration>.006||(!seating&&slab.length)||n>=342&&(seatGap===null||Math.abs(seatGap)>.006||seatContact<3||surface.minimum===null||supportNearTriangles<1))throw Error('Actual persistent chair hard/soft support failed '+JSON.stringify({n,tested:body.length,hits,hardTriangleHits,padTriangleHits,deepPadTriangleHits,penetration,seatContact,seatGap,compression,lowest,surface}));
 return {tested:body.length,hits,hardTriangleHits,padTriangleHits,deepPadTriangleHits,softPadContactTriangles,supportNearTriangles,clippedSurfaceMinimum:surface.minimum,clippedSurfaceTriangles:surface.contacts,closest,padViolations:slab.length,penetration,seatContact,seatGap,vertexSeatGap,padCompression:compression};
}
