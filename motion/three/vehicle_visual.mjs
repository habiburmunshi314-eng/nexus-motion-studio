/** Bind audited GLB wheel parts by explicit names. Input front +X, axle +Z.
 * Physics transforms drive wheel hubs, spin and steering; brake calipers
 * follow suspension and steering but do not spin with the tire.
 */
export function bindVehicleVisual({scene,THREE:T,model,simulation,map}){
 if(!simulation||!model||!Array.isArray(map)||map.length!==4)throw new TypeError('Four exact wheel mappings required');
 const chassis=new T.Group();chassis.name='nexus-car-chassis';scene.add(chassis);chassis.add(model);model.updateMatrixWorld(true);
 const groups=map.map(def=>{
  const tire=model.getObjectByName(def.centerNode);if(!tire)throw new Error('Missing wheel center '+def.centerNode);
  const center=tire.getWorldPosition(new T.Vector3()),spin=new T.Group(),staticHub=new T.Group();spin.name=def.centerNode+'-spin';staticHub.name=def.centerNode+'-caliper';scene.add(spin,staticHub);
  const members=[];model.traverse(o=>{if(o.name.startsWith(def.prefix+'_')&&o.isMesh&&/_(Tire|Sidewall_Bead|Brake_Disc|Brake_Hat|Brake_Caliper|Rim_Base|Spoke_\d+|Hub|Hub_Cap|Tire_Block_\d+)$/.test(o.name))members.push(o)});
  if(members.length<3)throw new Error('Missing wheel geometry '+def.prefix);
  // Preserve original GLB transforms while moving geometry to wheel-centered groups.
  spin.position.copy(center);staticHub.position.copy(center);spin.updateMatrixWorld(true);staticHub.updateMatrixWorld(true);
  for(const o of members)(o.name.endsWith('_Brake_Caliper')?staticHub:spin).attach(o);
  return{spin,staticHub,parts:members.length,center:center.toArray()};
 });
 model.position.y=-simulation.config.chassisHeight;
 const axis=new T.Vector3(0,1,0),steerQ=new T.Quaternion();
 const set=(object,p,q)=>{object.position.fromArray(p);object.quaternion.fromArray(q);};
 scene.traverse(o=>{if(o.isMesh){o.castShadow=true;o.receiveShadow=true;}});
 return {groups,model,chassis,update(state){if(!state||state.wheels?.length!==4)throw new Error('Invalid physics output');set(chassis,state.position,state.quaternion);state.wheels.forEach((w,i)=>{const g=groups[i];set(g.spin,w.position,w.quaternion);set(g.staticHub,w.position,state.quaternion);steerQ.setFromAxisAngle(axis,w.steering);g.staticHub.quaternion.multiply(steerQ)});}};
}
