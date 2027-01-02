/** Fixed-output-clock adapter for the pinned Night Street source.
 * Only modern quiet city POV at golden hour, never historical/crowded/action shots.
 * No audio, no imported media. Requires the same location seed for one scene.
 */
export function createCityFilm({scene,seed,start=.4,fps=30,yaw=0,pitch=-.02}){
 if(!scene?.walker||typeof scene.step!=='function'||typeof scene.setDriven!=='function')throw new TypeError('Night Street film scene required');
 if(!Number.isInteger(seed)||seed<0||seed>0xffffffff||!(start>=.05&&start<=.85)||fps!==30||!Number.isFinite(yaw)||!Number.isFinite(pitch))throw new RangeError('Unverified city camera parameters');
 const actualSeed=scene.nexusSeed;
 if(actualSeed!==seed)throw new Error('City world seed mismatch');
 scene.setPaused(true);scene.setDriven(true);scene.goTo(start);scene.setYaw(yaw);scene.setPitch(pitch);
 let last=-1;
 return{seed,frame(i,{forward=1,strafe=0}={}){
  if(!Number.isInteger(i)||i<last||![forward,strafe].every(x=>Number.isFinite(x)&&Math.abs(x)<=1))throw new RangeError('Invalid monotonic frame or motion control');
  // Exactly one walker and scene update per output frame. No wall-clock movement.
  while(last<i){last++;if(last>0)scene.walker.update(1/fps,{forward,strafe,sprint:false});scene.step(1/fps);if(scene.walker.contact!==null)throw Error('City path contacted scene geometry at frame '+last);}
  return {frame:i,seed,clock:scene.clock,position:scene.camera.position.toArray(),speed:scene.walker.speed,contact:scene.walker.contact};
 }};
}
