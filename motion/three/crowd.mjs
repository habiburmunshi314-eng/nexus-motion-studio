/** NEXUS deterministic background population. No crowds in explicit isolated
 * scenes; caller supplies a safe pedestrian area and ground-height function.
 * Lanes give independent actors non-intersecting paths and stable identities.
 * Lane ends must stay beyond the shot framing to hide loop transitions.
 */
function rng(seed){let n=seed>>>0;return ()=>{n=(Math.imul(n,1664525)+1013904223)>>>0;return n/4294967296;}}
export function crowdProfiles(lead,count){
 if(!lead || !Number.isInteger(lead.seed))throw new TypeError('lead seed required');
 if(!Number.isInteger(count)||count<0||count>48)throw new RangeError('crowd count must be 0..48');
 const random=rng(lead.seed^0x79c82dc4), skin=[0x915b40,0xb88061,0x71472f,0xd1a27f,0x9a6d51,0xd9b18d],shirts=[0x455b51,0x5d533b,0x685044,0x334c60,0x655e53,0x3c3b3c,0x9d7962,0x67748a];
 const pick=a=>a[Math.floor(random()*a.length)];
 return Array.from({length:count},(_,i)=>({...lead,id:lead.id+'-crowd-'+i,seed:(Math.floor(random()*4294967296)^i)>>>0,role:'background',female:random()<.5,age:Math.round(19+random()*42),height_m:1.54+random()*.35,build:.82+random()*.36,skin:pick(skin),shirt:pick(shirts),hair_style:pick(['short','cropped','long'])}));
}
export function createCrowd({scene,THREE,dependency,createActor,lead,count,ground,layout}){
 if(count===0)return {actors:[],frame(){},dispose(){}};
 if(typeof ground?.heightAt!=='function')throw new TypeError('ground heightAt required');
 const {lanes=4,length=24,spacing=1.3,origin=[0,0]}=layout??{};
 const rows=Math.ceil(count/lanes);
 if(!Number.isInteger(lanes)||lanes<1||length<rows*2||spacing<.9)throw new RangeError('pedestrian area too small');
 const actors=crowdProfiles(lead,count).map((profile,i)=>{
  const actor=createActor({scene,THREE,dependency,profile,detail:2});
  const lane=i%lanes, row=Math.floor(i/lanes), yaw=lane%2?Math.PI:0;
  const x=origin[0]+(lane-(lanes-1)/2)*spacing;
  const offset=(row+.3)*length/rows;
  const nominal=actor.setAction('walk',.78);
  if(!Number.isFinite(nominal)||nominal<=0)throw new Error('invalid actor walk speed');
  const speed=actor.setAction('walk',.78*.90/nominal);
  if(!Number.isFinite(speed)||Math.abs(speed-.90)>.025)throw new Error('could not synchronize pedestrian lane');
  return {actor,profile,x,offset,speed,yaw};
 });
 return {actors,frame(t,eye){
  for(const one of actors){
   const dir=one.yaw? -1:1, path=((one.offset+.90*t)%length+length)%length;
   const z=origin[1]+dir*(path-length/2);
   one.actor.frame(t,eye,{x:one.x,y:ground.heightAt(one.x,z),z,yaw:one.yaw,travel:false});
  }
 },dispose(){for(const a of actors)a.actor.dispose();}};
}
