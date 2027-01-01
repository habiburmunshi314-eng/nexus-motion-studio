/** Fixed-timestep civilian road vehicle dynamics using audited cannon-es.
 * Scene axes: front +X, up +Y, right +Z. Rendering sync is asset-independent.
 */
export function createVehicleSimulation({CANNON:C,heightAt,config={},seed=1}){
 if(!C?.RaycastVehicle||typeof heightAt!=='function')throw new TypeError('Physics and terrain height callback required');
 const cfg={mass:1250,radius:.54,front:1.37,rear:-1.48,track:1.015,chassisHeight:.90,restLength:.30,anchorY:-.13,half:[2.05,.24,.87],...config};
 if(![cfg.mass,cfg.radius,cfg.track,cfg.restLength].every(x=>Number.isFinite(x)&&x>0))throw new TypeError('Invalid physical dimensions');
 const world=new C.World({gravity:new C.Vec3(0,-9.81,0)});world.broadphase=new C.SAPBroadphase(world);world.solver.iterations=12;world.defaultContactMaterial.friction=.65;
 const cell=.75,x0=-15,z0=25,nx=121,nz=67,data=Array.from({length:nx},(_,i)=>Array.from({length:nz},(_,j)=>heightAt(x0+i*cell,z0-j*cell)));
 const ground=new C.Body({mass:0});ground.addShape(new C.Heightfield(data,{elementSize:cell}));ground.position.set(x0,0,z0);ground.quaternion.setFromEuler(-Math.PI/2,0,0);world.addBody(ground);
 const body=new C.Body({mass:cfg.mass,linearDamping:.08,angularDamping:.35});body.addShape(new C.Box(new C.Vec3(...cfg.half)));body.position.set(0,heightAt(0,0)+cfg.chassisHeight,0);
 const vehicle=new C.RaycastVehicle({chassisBody:body,indexForwardAxis:0,indexUpAxis:1,indexRightAxis:2});
 const axles=[[cfg.front,cfg.track],[cfg.front,-cfg.track],[cfg.rear,cfg.track],[cfg.rear,-cfg.track]];
 for(const [x,z] of axles)vehicle.addWheel({radius:cfg.radius,directionLocal:new C.Vec3(0,-1,0),axleLocal:new C.Vec3(0,0,1),chassisConnectionPointLocal:new C.Vec3(x,cfg.anchorY,z),suspensionStiffness:42,suspensionRestLength:cfg.restLength,frictionSlip:4.5,dampingRelaxation:2.5,dampingCompression:4.3,maxSuspensionForce:90000,rollInfluence:.12,maxSuspensionTravel:.22,useCustomSlidingRotationalSpeed:false});
 vehicle.addToWorld(world);
 let frame=0;const dt=1/120;let last={};
 function controls(throttle,steer,brake){throttle=Math.max(-1,Math.min(1,throttle));steer=Math.max(-.38,Math.min(.38,steer));brake=Math.max(0,Math.min(1,brake));for(let i=0;i<4;i++){vehicle.applyEngineForce(i>=2?throttle*1700:0,i);vehicle.setSteeringValue(i<2?steer:0,i);vehicle.setBrake(brake*85,i)}}
 function substep(n,throttle,steer,brake){controls(throttle,steer,brake);for(let i=0;i<n;i++)world.step(dt);}
 // Settle suspension, then freeze the simulation at frame zero before any drive.
 substep(120,0,0,1);
 function state(){let contacts=0;const wheels=vehicle.wheelInfos.map((w,i)=>{const contact=!!w.isInContact;if(contact)contacts++;vehicle.updateWheelTransform(i);const tr=w.worldTransform;return{position:[tr.position.x,tr.position.y,tr.position.z],quaternion:[tr.quaternion.x,tr.quaternion.y,tr.quaternion.z,tr.quaternion.w],rotation:w.rotation,steering:w.steering,contact,suspension:w.suspensionLength,terrainGap:tr.position.y-cfg.radius-heightAt(tr.position.x,tr.position.z)}});
 const b=body;return {frame,position:[b.position.x,b.position.y,b.position.z],quaternion:[b.quaternion.x,b.quaternion.y,b.quaternion.z,b.quaternion.w],speed:Math.hypot(b.velocity.x,b.velocity.z),contacts,wheels};}
 return {config:cfg,renderFrame(i,{throttle=.55,steer=0,brake=0}={}){if(!Number.isInteger(i)||i<frame)throw new RangeError('Vehicle clock is monotonic');if(i===frame&&last.frame===frame)return last;while(frame<i){substep(4,throttle,steer,brake);frame++;}last=state();return last;},body,vehicle,world,dispose(){vehicle.removeFromWorld(world);world.removeBody(ground)}};
}
