/** Adapter for render-only, seed/profile-patched MIT Jungle Trail.
 * A real walker and its IK body keep contacts, rather than dollying a static
 * character. Supported composition is medium/wide rear/three-quarter forest
 * walking only; no close-up/human resemblance or general biome claim.
 */
export function createJungleFilm({game:g,THREE:T,profile,seed,start=.12,fps=30}){
 if(g?.profile?.id!==profile?.id||g?.seed!==seed||!Number.isInteger(fps)||fps<24||fps>60||!Number.isFinite(start)||start<.03||start>.5)throw new Error('Seed/profile or forest route mismatch');
 g.setPaused(true);
 g.body.showWorldBodyTo(g.camera,true);g.body.root.visible=true;
 g.atmos.grade.want.motion=false;g.atmos.grade.want.dof=false;
 g.goTo(start);g.walker.setAuto(start,'walk');g.warp(.35);
 let frame=0;
 return {frame(index,{lateral=.18,distance=3.6,render=true}={}){
  if(!Number.isInteger(index)||index<frame||!Number.isFinite(lateral)||Math.abs(lateral)>.8||!Number.isFinite(distance)||distance<3||distance>5)throw new RangeError('Invalid sequential jungle frame or camera');
  while(frame<index){g.step(1/fps);frame++;}
  const p=g.walker.pos,y=g.walker.yaw,f=new T.Vector3(-Math.sin(y),0,-Math.cos(y)),side=new T.Vector3(Math.cos(y),0,-Math.sin(y));
  g.camera.position.copy(p).addScaledVector(f,-distance).addScaledVector(side,lateral);
  g.camera.position.y=g.terrain.height(g.camera.position.x,g.camera.position.z)+1.7;
  g.camera.lookAt(p.x,p.y-.48,p.z);g.camera.updateMatrixWorld(true);
  g.veg.update(0,g.camera,g.sky.sunDir,g.sun.color,g.hemi.color);
  if(render)g.render();
  const contacts=['L','R'].map(k=>{const a=g.body._feet[k],foot=g.body.bone['foot'+k].getWorldPosition(new T.Vector3());return {planted:a.planted,error:a.planted?foot.distanceTo(a.anchor):null}});
  return {frame,id:g.profile.id,seed:g.seed,position:p.toArray(),scale:g.body.root.scale.toArray(),contacts};
 }};
}
