/** Calibrate the Ara game rig's too-short ankle-to-toe-pivot convention.
 * Source GLBs use a 0.07*leg ankle->ToeBase distance with a 0.22*leg Toe_End.
 * Keep the original mesh rest shape and hierarchy, shift the toe pivot along
 * its actual existing foot axis, preserve the toe end, then recalculate binds.
 * Fail closed on other rigs or any observable change of the rest mesh.
 */
export function calibrateAraToePivots(model,T){
 model.updateMatrixWorld(true);
 const copy=[];
 model.traverse(o=>{if(o.isSkinnedMesh){const p=o.geometry.attributes.position;const samples=[];const step=Math.max(1,Math.floor(p.count/1500));for(let i=0;i<p.count;i+=step)samples.push([i,o.getVertexPosition(i,new T.Vector3()).applyMatrix4(o.matrixWorld)]);copy.push({mesh:o,samples});}});
 if(!copy.length)throw Error('No skinned meshes');
 const record=[];
 for(const side of ['Left','Right']){
  const [thigh,shin,foot,toe,end]=['UpLeg','Leg','Foot','ToeBase','Toe_End'].map(k=>model.getObjectByName(side+k));
  if(![thigh,shin,foot,toe,end].every(x=>x?.isBone)||toe.parent!==foot||end.parent!==toe)throw Error('Unexpected source toe chain');
  const [a,b,c,d,e]=[thigh,shin,foot,toe,end].map(o=>o.getWorldPosition(new T.Vector3()));
  const leg=a.distanceTo(b)+b.distanceTo(c);
  const ratio=p=>Math.hypot(p.x-c.x,p.z-c.z)/leg;
  const before=ratio(d),tip=ratio(e);
  if(!(before>=.05&&before<=.095&&tip>=.16&&tip<=.28))throw Error('Unexpected source foot proportions');
  // The source tip is verified by its existing terminal bone. Choose a ball
  // pivot between the short imported joint and the physical tip (not a fake tip).
  const target=d.clone().lerp(e,.45);
  if(!(ratio(target)>.10&&ratio(target)<.22))throw Error('Calibrated pivot out of range');
  toe.position.copy(foot.worldToLocal(target.clone()));model.updateMatrixWorld(true);
  end.position.copy(toe.worldToLocal(e.clone()));model.updateMatrixWorld(true);
  record.push({side,before,after:ratio(toe.getWorldPosition(new T.Vector3())),tip,endError:end.getWorldPosition(new T.Vector3()).distanceTo(e)});
 }
 const skeletons=new Set(copy.map(x=>x.mesh.skeleton));for(const s of skeletons)s.calculateInverses();
 model.updateMatrixWorld(true);let maxRestError=0;
 for(const {mesh,samples} of copy)for(const [i,before] of samples){const after=mesh.getVertexPosition(i,new T.Vector3()).applyMatrix4(mesh.matrixWorld);maxRestError=Math.max(maxRestError,before.distanceTo(after));}
 if(maxRestError>1e-5||record.some(x=>x.endError>1e-7))throw Error('Toe calibration changed rest geometry or toe tip: '+maxRestError);
 return {feet:record,maxRestError};
}
