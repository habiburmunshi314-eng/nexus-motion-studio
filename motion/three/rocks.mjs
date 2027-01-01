/** Generic, source-pinned terrain-aware rock features.
 * The caller supplies audited texture materials; no source-generated maps are bundled.
 */
export function createRockFeature({scene,THREE,dependency,heightAt,material,talusMaterial,seed,rockType='granite',kind='rockfield',center=[0,0],radius=3,height=1.7}) {
 if(!Number.isInteger(seed)||!Array.isArray(center)||center.length!==2||!center.every(Number.isFinite)||!Number.isFinite(radius)||radius<.5||radius>12||!Number.isFinite(height)||height<.4||height>12||typeof heightAt!=='function'||!material||!talusMaterial)throw new TypeError('Invalid rock feature');
 if(!['granite','sandstone','limestone'].includes(rockType)||!['rockfield','cliff'].includes(kind))throw new Error('Unverified geology');
 const [x,z]=center;let state=seed>>>0;const rand=()=>{state=(Math.imul(state,1664525)+1013904223)>>>0;return state/4294967296};
 const centerline=Array.from({length:12},(_,i)=>{const a=i*Math.PI/6,r=radius*(.74+.25*rand());return{x:x+Math.cos(a)*r,z:z+Math.sin(a)*r*.78}});
 const plan=dependency.planLandscaping({centerline,heightAt,closed:true,settings:{mode:'brush',preset:kind,widthM:radius*1.2,density:.66,scale:1,embedding:.42,cliffHeightM:height,cliffBody:'edge',side:'left',quality:'medium',seed}});
 const feature=dependency.compileLandscapingV10(THREE,plan,{heightAt,rockType,cellM:.19,targetTriangles:kind==='cliff'?9000:8500,stoneMaterial:material,rockMaterial:talusMaterial});
 const m=feature.metrics;
 if(!m||m.boundaryEdges!==0||m.degenerateTriangles!==0||m.windingConflicts!==0||!(m.signedVolume>0)){feature.dispose?.();throw new Error('Rock topology validation failed');}
 scene.add(feature.group);
 return {group:feature.group,metrics:m,dispose(){scene.remove(feature.group);feature.dispose();}};
}
