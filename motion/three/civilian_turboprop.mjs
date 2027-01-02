/** Generic civilian Regional Turboprop, exact CC0 Tevy v1 GLB.
 * Illustrative cinematic flight pose (not an aerodynamic simulator or flight instruction).
 * Authored pivots preserved; no source audio, brand or accident recreation.
 */
export const AIRCRAFT_VERSION='tevy-regional-turboprop-v1';
export const AIRCRAFT_PIN='d834371b2c9a0da897fa9bf0ced0e5b0f3590953dff60d1aa07bb33ce9fd887e';
export const AIRCRAFT_BYTES=1325728;
const DT=1/60,TAU=Math.PI*2;
const PIVOTS=['propeller_L','propeller_R','aileron_L','aileron_R','elevator_L','elevator_R','rudder','flap_inner_L','flap_inner_R','flap_outer_L','flap_outer_R','gear_main_L','gear_main_R','gear_nose','gear_door_main_L','gear_door_main_R','gear_door_nose_L','gear_door_nose_R'];
export function flightSamples(seed,frames=151) {
 if(!Number.isInteger(seed)||seed<0||seed>0xffffffff||!Number.isInteger(frames)||frames<1||frames>151)throw Error('Invalid bounded turn preview');
 // A small cinematic bank with a smooth heading change, not simulated aerodynamics.
 const ph=seed%360*Math.PI/180,speed=92+seed%9;
 let x=0,z=-340,yaw=.11*Math.sin(ph),rotor=.4+ph;
 const rows=[];
 for(let tick=0;tick<=2*(frames-1);tick++){
  const t=tick*DT,bank=.065*Math.sin(.68*t+ph),pitch=.016*Math.sin(.7*t+ph*.4);
  // Fixed world translation follows the horizontal direction; pose independent of render view.
  if(tick){
   yaw+=.009*Math.sin(.68*(t-DT/2)+ph)*DT;
   x+=speed*Math.sin(yaw)*DT;z+=speed*Math.cos(yaw)*DT;
   rotor+=TAU*((1075+22*Math.sin(.35*t+ph))/60)*DT;
  }
  const y=1450+1.5*Math.sin(.38*t+ph);
  rows.push({tick,t,x,y,z,yaw,bank,pitch,speed,rotor:rotor%TAU,controls:{
   propeller_L:rotor%TAU,propeller_R:-rotor%TAU,
   aileron_L:.038*Math.cos(.68*t+ph),aileron_R:.038*Math.cos(.68*t+ph),
   elevator_L:.018*Math.sin(.7*t+ph*.4),elevator_R:-.018*Math.sin(.7*t+ph*.4),
   rudder:.012*Math.cos(.68*t+ph)
  }});
 }
 return rows;
}
export async function createCivilianTurboprop({T,loader,seed=1,url='./assets/regional-turboprop.glb'}){
 const data=await fetch(url).then(r=>{if(!r.ok)throw Error('Missing pinned civilian GLB');return r.arrayBuffer();});
 const sha=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',data)),b=>b.toString(16).padStart(2,'0')).join('');
 if(data.byteLength!==AIRCRAFT_BYTES||sha!==AIRCRAFT_PIN)throw Error('Civilian aircraft pin mismatch');
 const source=(await loader.parseAsync(data,'')).scene;
 const root=new T.Group();root.name='civilian-turboprop-film';root.add(source);
 const pivots={};for(const name of PIVOTS){
  const o=source.getObjectByName(name);let meshes=0;if(o)o.traverse(c=>{if(c.isMesh)meshes++;});if(!o||!meshes)throw Error('Missing authored aircraft pivot '+name);
  pivots[name]={node:o,rest:o.quaternion.clone(),position:o.position.clone()};
 }
 source.updateMatrixWorld(true);const bounds=new T.Box3().setFromObject(source,true),size=bounds.getSize(new T.Vector3());
 if(Math.abs(size.x-27.25)>.3||Math.abs(size.z-27.25)>.3||Math.abs(size.y-8.06)>.3)throw Error('Wrong source aircraft scale');
 const triangleCount=(()=>{let n=0;source.traverse(o=>{if(o.isMesh)n+=(o.geometry.index?.count??o.geometry.attributes.position.count)/3;});return n;})();
 if(triangleCount!==64325)throw Error('Incorrect exact model geometry '+triangleCount);
 // Cruise representation: use source closed gear doors and omit only 3 articulated
 // gear assemblies from rendering; no claim of mechanical gear retraction.
 for(const name of ['gear_main_L','gear_main_R','gear_nose'])pivots[name].node.visible=false;
 // Small artist-generated blur disc follows each propeller's actual hub. Blades remain visible.
 const blurGeometry=new T.RingGeometry(.42,1.9,64);
 const blurMaterial=new T.MeshBasicMaterial({color:0x3b4246,transparent:true,opacity:.105,depthWrite:false,side:T.DoubleSide});
 for(const name of ['propeller_L','propeller_R']){
  const blur=new T.Mesh(blurGeometry,blurMaterial);blur.name='original-prop-motion-blur';blur.position.z=.08;pivots[name].node.add(blur);
 }
 const rows=flightSamples(seed),axes={};const axisX=new T.Vector3(1,0,0),axisZ=new T.Vector3(0,0,1);
 for(const name of Object.keys(rows[0].controls))axes[name]=name.startsWith('propeller_')?axisZ:axisX;
 const q=new T.Quaternion(),yawQ=new T.Quaternion(),pitchQ=new T.Quaternion(),bankQ=new T.Quaternion(),axisY=new T.Vector3(0,1,0);
 let previous=-1,lastTick=-1;const actualRows=[];
 function applyTick(st){for(const [name,angle] of Object.entries(st.controls)){
   const p=pivots[name];p.node.quaternion.copy(p.rest).multiply(q.setFromAxisAngle(axes[name],angle));
  }
  root.position.set(st.x,st.y,st.z);
  root.quaternion.copy(yawQ.setFromAxisAngle(axisY,st.yaw)).multiply(pitchQ.setFromAxisAngle(axisX,st.pitch)).multiply(bankQ.setFromAxisAngle(axisZ,st.bank));
  root.updateMatrixWorld(true);
  let maxPivotDelta=0;const actual={},axisErrors={};
  for(const [name,angle] of Object.entries(st.controls)){
   const p=pivots[name],dq=p.rest.clone().invert().multiply(p.node.quaternion);actual[name]=p.node.quaternion.toArray();axisErrors[name]=dq.angleTo(new T.Quaternion().setFromAxisAngle(axes[name],angle));
   maxPivotDelta=Math.max(maxPivotDelta,p.node.position.distanceTo(p.position));
  }
  return {...st,seed,version:AIRCRAFT_VERSION,sha,actual,axisErrors,maxPivotDelta,position:root.position.toArray(),quaternion:root.quaternion.toArray(),triangles:triangleCount,sourceSize:size.toArray(),visibleCruiseGear:['gear_main_L','gear_main_R','gear_nose'].some(name=>pivots[name].node.visible),sourceDoorQuaternions:Object.fromEntries(PIVOTS.filter(n=>n.startsWith('gear_door')).map(n=>[n,pivots[n].node.quaternion.toArray()]))};
 }
 function frame(i){
  if(!Number.isInteger(i)||i<previous||i>=151)throw Error('Flight frame must be monotonic and bounded');
  for(let tick=lastTick+1;tick<=i*2;tick++)actualRows.push(applyTick(rows[tick]));
  lastTick=i*2;previous=i;return {...actualRows.at(-1),frame:i};
 }
 return {root,frame,rows,actualRows,bounds,sha,pivots,triangleCount};
}
