/** Only render combinations seen in actual lab proofs. Other input must be
 * routed to a different backend explicitly, never to a fake woodland clip. */
export function eligibleShot(q){
 return !!q&&['walk','forest','mountain','road'].includes(q.scene)&&['forest','mountain'].includes(q.location)&&['day','twilight'].includes(q.light)&&!q.wet&&q.crowd_count===0&&Number.isInteger(q.layout)&&Number.isInteger(q.frames)&&q.frames>0&&(q.scene!=='walk'||q.actor_profile?.id);
}
export function worldKey(q){return JSON.stringify([q.layout,q.location,q.light,q.actor_profile?.id??null,q.scene==='walk'&&!q.parked,...(q.gait_track?[q.gait_track]:[]),...(q.tevy_forest?['tevy-cc0-v1']:[]),...(q.moss_forest?['moss-cc0-v1']:[]),...(q.distant_relief?[q.distant_relief]:[]),...(q.distant_stands?[q.distant_stands]:[]),...(q.scenic_forest?[q.scenic_forest]:[]),...(q.scenic_mist?[q.scenic_mist]:[]),...(q.far_fir?[q.far_fir]:[]),...(q.woodland_dressing?[q.woodland_dressing]:[]),...(q.woodland_daylight?[q.woodland_daylight]:[])]);}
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

/** Continuous camera route stays inside the cleared foot-trail corridor.
 * Rear, front-quarter and front approaches remain distinct; no sideways path
 * through the close canopy. This is not a general collision solver. */
export function gaitCameraPosition(world,p,style,progress){
 const f=Math.max(0,Math.min(1,progress));
 const d=style==='push'?5.3-.4*f:style==='run'?-4.1-.3*f:style==='arc'?-4.6+.35*f:-4.5-.5*f;
 const z=p.z+d,side=style==='push'?.9:style==='run'?2.15:style==='arc'?1.85:-1.55;
 const x=world.trail(z)+side,h=style==='run'?1.85:style==='push'?1.8:1.75;
 return {eye:[x,Math.max(world.heightAt(x,z)+h,p.y+h),z],target:[p.x,p.y+1.05,p.z+(style==='push'?-1.15:0)]};
}
