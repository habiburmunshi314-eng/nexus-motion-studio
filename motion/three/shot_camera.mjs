/** Absolute-time shot director. Adapted concepts: focus-relative spherical
 * poses and single shot-wide candidate offset (MIT jackywest/idea-to-3d
 * cine.js, exact source pinned in THIRD_PARTY_NOTICES). No source actors,
 * media or motion imported. All frame checks use the caller's world bounds. */
const finite=x=>typeof x==='number'&&Number.isFinite(x);
const vector=p=>Array.isArray(p)&&p.length===3&&p.every(finite);
const R=Math.PI/180;
const ease=u=>u*u*(3-2*u);
const mix=(a,b,u)=>a+(b-a)*u;
const candidates=Object.freeze([0,10,20,30].flatMap(el=>[0,12,-12,25,-25,40,-40,60,-60].map(az=>Object.freeze({az,el}))).sort((a,b)=>Math.abs(a.az)+a.el*1.2-Math.abs(b.az)-b.el*1.2));
export function compileShotCamera({focus,start,end,frames,clear}){
 if(!Number.isInteger(frames)||frames<2||frames>900||typeof clear!=='function'||!(vector(focus)||typeof focus==='function')||![start,end].every(x=>x&&['az','el','dist'].every(k=>finite(x[k]))&&x.dist>.5&&x.dist<100&&Math.abs(x.el)<70&&Math.abs(x.az)<=360))throw Error('Invalid shot camera contract');
 const pose=(i,o)=>{
  const u=ease(i/(frames-1)),target=typeof focus==='function'?focus(i):focus;
  if(!vector(target))throw Error('Invalid shot focus');
  const az=(mix(start.az,end.az,u)+o.az)*R,el=Math.min(75,mix(start.el,end.el,u)+o.el)*R,d=mix(start.dist,end.dist,u),h=d*Math.cos(el);
  return {position:[target[0]+h*Math.sin(az),target[1]+d*Math.sin(el),target[2]-h*Math.cos(az)],target:[...target],az:az/R,el:el/R,distance:d};
 };
 const sample=[...new Set(Array.from({length:13},(_,i)=>Math.round(i*(frames-1)/12)))];
 let offset;
 for(const o of candidates){
  if(sample.every(i=>clear(pose(i,o),i))&&Array.from({length:frames},(_,i)=>i).every(i=>clear(pose(i,o),i))){offset=o;break;}
 }
 if(!offset)throw Error('No clear camera over entire shot');
 return Object.freeze({offset,samples:sample.length,checkedFrames:frames,at(i){if(!Number.isInteger(i)||i<0||i>=frames)throw Error('Invalid shot frame');return pose(i,offset)}});
}
