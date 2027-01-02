/** Deterministic, reusable NEXUS terrain locomotion adapter.
 * The caller supplies a legally sourced, clothed skinned model, its explicit
 * validated bone mapping, and actual terrain meshes. No baked scene or model.
 */
export function createGroundedActor({model,mapping,terrain,dependency,fps=30,config={},groundDetector=null}){
  if(!model||!mapping||!Array.isArray(terrain)||!terrain.length)throw new TypeError('model, exact bone mapping and terrain meshes required');
  if(!Number.isInteger(fps)||fps<24||fps>60)throw new RangeError('fps must be 24–60');
  const human=dependency.createProceduralHuman({model,mapping,ground:groundDetector||new dependency.StaticGroundDetector(terrain),config});
  if(human.warnings.length)throw new Error('unvalidated rig: '+JSON.stringify(human.warnings));
  let frame=0;const contacts=[];
  human.on('footstep',({side,position})=>contacts.push({frame,side,position:position.toArray()}));
  return {
    human,contacts,fps,
    moveTo(point,options){human.moveTo(point,options);},
    renderFrame(index){
      if(!Number.isInteger(index)||index<frame)throw new RangeError('frame must be monotonically increasing; rebuild actor to seek backwards');
      while(frame<index){frame++;human.update(1/fps);}
      return {frame,position:human.position.toArray(),speed:human.speed,contactCount:contacts.length};
    },
  };
}
