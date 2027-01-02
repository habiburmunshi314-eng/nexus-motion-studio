import {busSamples,roadConfig,roadHeight,roadLateral,BUS_RADIUS,BUS_REAR_SOURCE_Z} from './bus_motion.mjs';
export const CITY_BUS_VERSION='tevy-non-step-city-bus-v1';
export const BUS_PINS={
 'non-step-city-bus':{version:1,lod:0,bytes:646224,sha:'7d18b7f8a87c3e451456ba117fd8bd84ad2d702fc5f76c4ef9def7b898978fad',triangles:36395},
 'apartment-block':{version:2,lod:1,bytes:462080,sha:'39f989204a049eb42f8bb4b4e7dae26cea49068d97d0a961028276a57a0478ac',triangles:20050},
 'corner-shop-block':{version:2,lod:0,bytes:588512,sha:'75fa8c125d40ef7d6a0bbe29ae76683025f02213518af9a006486c34e52bae7f',triangles:13121},
 'city-street-lamp':{version:1,lod:1,bytes:284788,sha:'d4777d7cca6ca6e3c58434fa45d4fc7dc6b5cae035513ab15cb5a3178d0548f2',triangles:1858},
 'glass-bus-shelter':{version:1,lod:1,bytes:1089776,sha:'bbfcabc02df73ca5ed528fde1e3da22fc472c1a23dc8e52219e6c6de85c1f67b',triangles:12688},
 'european-beech':{version:1,lod:2,bytes:450368,sha:'f52e44fc1de7bcd31c1eb6a2cdcd509e5fae18d7ab2162f89d1bdbe17eac5f00',triangles:5708}
};
function countTriangles(source){let n=0;source.traverse(o=>{if(o.isMesh)n+=(o.geometry.index?.count??o.geometry.attributes.position.count)/3;});return n;}
export async function loadPinnedModel({T,loader,name,url}){
 const pin=BUS_PINS[name];if(!pin)throw Error('Unexpected source model');
 const data=await fetch(url).then(r=>{if(!r.ok)throw Error('Missing exact model '+name);return r.arrayBuffer();});
 const sha=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',data)),b=>b.toString(16).padStart(2,'0')).join('');
 if(sha!==pin.sha||data.byteLength!==pin.bytes)throw Error('Changed exact city bus set asset '+name);
 const source=(await loader.parseAsync(data,'')).scene,triangles=countTriangles(source);
 if(triangles!==pin.triangles)throw Error('Pinned model triangle mismatch '+name+' '+triangles);
 const glass=new Set();source.traverse(o=>{if(!o.isMesh)return;for(const m of Array.isArray(o.material)?o.material:[o.material])if(m?.transmission>0)glass.add(m);});
 for(const m of glass){if(name==='non-step-city-bus'&&m.name!=='glass')throw Error('Unexpected bus glass material '+m.name);m.transmission=0;m.transparent=true;m.opacity=name==='non-step-city-bus'?.60:.39;m.depthWrite=false;m.roughness=.17;if(name==='non-step-city-bus')m.color.setHex(0x617d8a);m.envMapIntensity=name==='non-step-city-bus'?.95:.65;m.needsUpdate=true;}
 return {source,sha,triangles};
}
export async function createCivilianCityBus({T,loader,url,scene,road,seed}){
 const {source,sha,triangles}=await loadPinnedModel({T,loader,name:'non-step-city-bus',url});
 source.updateMatrixWorld(true);const dimensions=new T.Box3().setFromObject(source,true).getSize(new T.Vector3()).toArray();
 if(Math.abs(dimensions[0]-3.05)>.1||Math.abs(dimensions[1]-3.05)>.1||Math.abs(dimensions[2]-11.39)>.15)throw Error('Unexpected exact bus dimensions');
 const root=new T.Group();root.name='city-bus-film-root';source.position.z=-BUS_REAR_SOURCE_Z;root.add(source);scene.add(root);root.updateMatrixWorld(true);
 function get(name){const o=source.getObjectByName(name);if(!o)throw Error('Missing authored bus pivot '+name);return o;}
 const wheelNodes={};const temp=new T.Vector3(),loc=new T.Vector3();
 for(const id of ['FL','FR','RL','RR']){
  const front=id.startsWith('F'),wheel=get('wheel_'+id),steer=front?get('steer_'+id):null,mount=steer??wheel,verts=[],box=new T.Box3(),inv=wheel.matrixWorld.clone().invert();
  wheel.traverse(o=>{if(!o.isMesh)return;const a=o.geometry.attributes.position;for(let i=0;i<a.count;i++){loc.fromBufferAttribute(a,i).applyMatrix4(o.matrixWorld).applyMatrix4(inv);const radius=Math.hypot(loc.y,loc.z);if(radius>.399){verts.push(loc.clone());box.expandByPoint(loc);}}});
  const maxR=Math.max(...verts.map(v=>Math.hypot(v.y,v.z)));
  if(verts.length<25||Math.abs(maxR-BUS_RADIUS)>.004||mount.position.y<.41||mount.position.y>.43)throw Error('Unverified actual tyre radius/pivot '+id+' '+maxR+' '+verts.length);
  const sourceHub=wheel.getWorldPosition(new T.Vector3()).toArray();
  wheelNodes[id]={wheel,steer,mount,restWheel:wheel.quaternion.clone(),restSteer:steer?.quaternion.clone(),restMount:mount.position.clone(),verts,maxR,sourceHub};
 }
 const steeringWheel=get('steering_wheel'),steeringRest=steeringWheel.quaternion.clone();
 const fixedDoors=['door_front_a','door_front_b','door_mid','door_rear'].map(get);
 const sideQ=new T.Quaternion(),yawQ=new T.Quaternion(),pitchQ=new T.Quaternion(),rollQ=new T.Quaternion(),axisX=new T.Vector3(1,0,0),axisY=new T.Vector3(0,1,0),axisZ=new T.Vector3(0,0,1);
 const ray=new T.Raycaster(new T.Vector3(),new T.Vector3(0,-1,0)),rows=busSamples(seed),actualRows=[],cfg=roadConfig(seed);
 const scratch=new T.Vector3(),lowest=new T.Vector3(),hub=new T.Vector3(),parentYAxis=new T.Vector3();
 function roadRay(x,z,y){ray.ray.origin.set(x,y+2,z);const hit=ray.intersectObject(road,false)[0];if(!hit)throw Error('Wheel tread missed actual road surface');return hit.point.y;}
 function minTread(w){let gap=Infinity,best=new T.Vector3();for(const p of w.verts){scratch.copy(p).applyMatrix4(w.wheel.matrixWorld);const g=scratch.y-roadHeight(scratch.x,scratch.z,cfg);if(g<gap){gap=g;best.copy(scratch);}}return {gap,best};}
 function applyTick(st){
  root.position.fromArray(st.position);root.quaternion.copy(yawQ.setFromAxisAngle(axisY,st.theta)).multiply(pitchQ.setFromAxisAngle(axisX,st.pitch)).multiply(rollQ.setFromAxisAngle(axisZ,st.roll));
  for(const target of st.targets){const w=wheelNodes[target.id];w.mount.position.copy(w.restMount);if(w.steer)w.steer.quaternion.copy(w.restSteer).multiply(sideQ.setFromAxisAngle(axisY,target.steer));w.wheel.quaternion.copy(w.restWheel).multiply(sideQ.setFromAxisAngle(axisX,target.spin));}
  steeringWheel.quaternion.copy(steeringRest).multiply(sideQ.setFromAxisAngle(axisY,st.steeringWheel));
  root.updateMatrixWorld(true);const wheels=[];
  for(const target of st.targets){
   const w=wheelNodes[target.id];let m=minTread(w);
   parentYAxis.set(0,1,0).transformDirection(w.mount.parent.matrixWorld);
   if(parentYAxis.y<.99)throw Error('Unreasonable road body tilt');
   w.mount.position.y-=m.gap/parentYAxis.y;
   w.mount.updateMatrixWorld(true);m=minTread(w);
   let actualRoad=roadRay(m.best.x,m.best.z,m.best.y),gap=m.best.y-actualRoad;
   // Tiny correction reconciles analytical profile with the exact triangulated asphalt.
   w.mount.position.y-=gap/parentYAxis.y;w.mount.updateMatrixWorld(true);m=minTread(w);
   actualRoad=roadRay(m.best.x,m.best.z,m.best.y);gap=m.best.y-actualRoad;
   hub.copy(w.wheel.getWorldPosition(temp));const travel=w.mount.position.y-w.restMount.y,lat=roadLateral(hub.x,hub.z,cfg);
   if(Math.abs(gap)>.0015||Math.abs(travel)>.075||Math.abs(lat)>cfg.width/2-.2||Math.hypot(hub.x-target.x,hub.z-target.z)>.025)throw Error('Invalid actual articulated bus tyre pose '+JSON.stringify({id:target.id,gap,travel,lat,hub:hub.toArray()}));
   wheels.push({id:target.id,hub:hub.toArray(),contact:m.best.toArray(),roadY:actualRoad,treadGap:gap,travel,actualWheel:w.wheel.quaternion.toArray(),actualSteer:w.steer?.quaternion.toArray()??null,sourceTreadRadius:w.maxR,treadVertices:w.verts.length,sourceHub:w.sourceHub,steer:target.steer,angle:target.spin,arc:target.travel,lateral:lat});
  }
  return {...st,version:CITY_BUS_VERSION,sha,sourceDimensions:dimensions,sourceTriangles:triangles,actualRoot:root.position.toArray(),actualQuaternion:root.quaternion.toArray(),wheels,actualSteeringWheel:steeringWheel.quaternion.toArray(),doorPoses:fixedDoors.map(o=>({name:o.name,q:o.quaternion.toArray()}))};
 }
 let previous=-1,lastTick=-1;function frame(n){if(!Number.isInteger(n)||n<previous||n<0||n>150)throw Error('Invalid monotonic bus clock');for(let tick=lastTick+1;tick<=n*2;tick++)actualRows.push(applyTick(rows[tick]));previous=n;lastTick=n*2;return {...actualRows.at(-1),frame:n};}
 return {root,source,frame,rows,actualRows,sha,triangles,dimensions,cfg,wheelNodes};
}
