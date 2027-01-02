/** Original runtime adapter for civilian wheeled GLBs exposing OMI wheel
 * metadata. Source tooling remains a separate Blender process. */
export function parseGLBMetadata(buffer){
 const bytes=new DataView(buffer);
 if(bytes.getUint32(0,true)!==0x46546c67||bytes.getUint32(4,true)!==2||bytes.getUint32(8,true)!==buffer.byteLength||bytes.getUint32(16,true)!==0x4e4f534a)throw TypeError('Invalid GLB header');
 const doc=JSON.parse(new TextDecoder().decode(new Uint8Array(buffer,20,bytes.getUint32(12,true))));
 if(doc.asset?.copyright!=='CC0-1.0')throw Error('No explicit CC0 asset dedication');
 const root=doc.nodes.find(n=>n.extensions?.OGLC_vehicle),type=doc.extensions?.OMI_vehicle_wheel?.wheels;
 if(!root||!Array.isArray(type))throw Error('Missing vehicle metadata');
 const wheels=doc.nodes.filter(n=>n.extensions?.OMI_vehicle_wheel).map(n=>{
  const kind=type[n.extensions.OMI_vehicle_wheel.wheel];
  if(!kind||!(kind.radius>.20&&kind.radius<.70)||!n.name.endsWith('.mount')||!Array.isArray(n.children)||n.children.length!==1)throw Error('Invalid wheel mount');
  const child=doc.nodes[n.children[0]];if(!child||typeof child.name!=='string')throw Error('Invalid wheel child');
  return {name:n.name,child:child.name,radius:kind.radius,steer:kind.maxSteeringAngle,source:kind};
 });
 if(wheels.length!==4||new Set(wheels.map(w=>w.name)).size!==4||new Set(wheels.map(w=>w.radius)).size!==1)throw Error('Expected four equal-radius wheels');
 const facts=root.extensions.OGLC_vehicle;
 if(facts.size?.length!==3||!facts.size.every(x=>Number.isFinite(x)&&x>.8&&x<7)||facts.performance?.drive!=='rear')throw Error('Unsupported civilian vehicle class');
 return {root:root.name,wheels,size:facts.size,mass:root.extensions.OMI_physics_body?.motion?.mass,track:facts.track,wheelbase:facts.wheelbase};
}
export function metadataWheelBinding({T,scene,model,metadata}){
 const chassis=new T.Group();scene.add(chassis);chassis.add(model);model.rotation.y=Math.PI/2;scene.updateMatrixWorld(true);
 const groups=metadata.wheels.map(w=>{
  // GLTFLoader may sanitize punctuation. Match exact expected sanitized names.
  const find=n=>model.getObjectByName(n)||model.getObjectByName(T.PropertyBinding.sanitizeNodeName(n));
  const mount=find(w.name);
  if(!mount||mount.children.length!==1)throw Error('Wheel mount not found '+w.name);
  const center=mount.getWorldPosition(new T.Vector3()), original=mount.children[0], spin=new T.Group();
  spin.position.copy(center);scene.add(spin);spin.updateMatrixWorld(true);spin.attach(original);
  return {spin,center:center.toArray(),name:w.name,radius:w.radius};
 });
 groups.sort((a,b)=>Number(b.name.includes('.front.'))-Number(a.name.includes('.front.'))||b.center[2]-a.center[2]);
 // Rear/front ordering with tiny float tolerances; source body orientation +X.
 const f=(groups[0].center[0]+groups[1].center[0])/2,r=(groups[2].center[0]+groups[3].center[0])/2;
 const track=groups.reduce((s,g)=>s+Math.abs(g.center[2]),0)/4,rad=groups[0].radius;
 if(Math.abs(f-r-metadata.wheelbase)>.03||Math.abs(track*2-metadata.track)>.03||groups.some(g=>Math.abs(g.center[1]-rad)>.07))throw Error('Actual hub and metadata dimensions differ');
 // The GLB model and wheel center originally stand on authored ground, at y=0.
 const height=.68,rest=.24,anchor=rad+rest-height;
 model.position.y=-height;
 scene.traverse(o=>{if(o.isMesh){o.castShadow=true;o.receiveShadow=true;}});
 return {chassis,groups,config:{mass:metadata.mass??1550,radius:rad,front:f,rear:r,track,chassisHeight:height,restLength:rest,anchorY:anchor,half:[metadata.size[2]*.44,.19,metadata.size[0]*.40]},update(state){
  chassis.position.fromArray(state.position);chassis.quaternion.fromArray(state.quaternion);
  for(let i=0;i<groups.length;i++){groups[i].spin.position.fromArray(state.wheels[i].position);groups[i].spin.quaternion.fromArray(state.wheels[i].quaternion);}
 }};
}
