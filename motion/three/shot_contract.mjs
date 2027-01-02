/** Only render combinations seen in actual lab proofs. Other input must be
 * routed to a different backend explicitly, never to a fake woodland clip. */
export function eligibleShot(q){
 return !!q&&['walk','forest','mountain','road'].includes(q.scene)&&['forest','mountain'].includes(q.location)&&['day','twilight'].includes(q.light)&&!q.wet&&q.crowd_count===0&&Number.isInteger(q.layout)&&Number.isInteger(q.frames)&&q.frames>0&&(q.scene!=='walk'||q.actor_profile?.id);
}
export function worldKey(q){return JSON.stringify([q.layout,q.location,q.light,q.actor_profile?.id??null,q.scene==='walk'&&!q.parked,...(q.gait_track?[q.gait_track]:[]),...(q.tevy_forest?['tevy-cc0-v1']:[])]);}
export function actorPosition(world,speed,t){const z=7-speed*t,x=world.trail(z);return{x,y:world.heightAt(x,z),z};}
export function cameraPosition(world,p,style,progress,hasActor){
 const f=Math.max(0,Math.min(1,progress)),x=p.x,z=p.z;
 let cx,cz,h,lookZ;
 if(style==='arc'){cx=x+3.05+f*.38;cz=z+3.9-f*.5;h=1.8;lookZ=z-.1;}
 else if(style==='pull'){cx=x-2.8;cz=z-4.2-f*.7;h=1.72;lookZ=z;}
 else{cx=x+1.15;cz=z+5.4-f*.35;h=1.64;lookZ=z-2.45;}
 if(!hasActor){cx=x+1.05;cz=z+3.3-f*1.1;h=1.65;lookZ=z-13;}
 return{eye:[cx,world.heightAt(cx,cz)+h,cz],target:[x,p.y+(hasActor?1.12:1.35),lookZ]};
}
