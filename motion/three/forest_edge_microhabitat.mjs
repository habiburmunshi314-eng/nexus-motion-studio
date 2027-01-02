/** Original NEXUS source-only path-edge habitat generator.
 * Inspired by separately audited edge bias/scale-aware scatter concepts, no upstream code copied.
 * Camera-independent, root-seated via existing native physical callback.
 */
import {hash} from './view_forest_sources/random.mjs';
const unit=(i,j,k)=>hash(i,j,k)/4294967296, species=['Kapok','Wild Fig','Açaí Palm'];
export function generateEdgeHabitat({seed,bounds,trail,surface,safe,seat,footRatios,mode}){
 if(mode!=='edge-habitat-lab-preview')throw Error('Dormant edge habitat only');
 if(!Number.isInteger(seed)||seed<0||seed>0xffffffff||!bounds||!['xmin','xmax','zmin','zmax'].every(k=>Number.isFinite(bounds[k]))||bounds.zmax-bounds.zmin>600||bounds.xmax-bounds.xmin>600||bounds.xmax<=bounds.xmin||bounds.zmax<=bounds.zmin||![trail,surface,safe,seat].every(f=>typeof f==='function')||!Array.isArray(footRatios)||footRatios.length!==3||footRatios.some(x=>!Number.isFinite(x)||x<0||x>.5))throw Error('Invalid edge habitat');
 const rows=[],rejected={surface:0,route:0,spacing:0,root:0}; const sample=(x,z)=>{try{return surface(x,z)}catch{return NaN}};
 for(let cell=Math.floor(bounds.zmin/9.8);cell<=Math.ceil(bounds.zmax/9.8);cell++)for(const side of [-1,1]){
  const u=unit(cell,side,seed^0x85df),z=(cell+(side===1?.45:0)+.27*(u-.5))*9.8;
  if(z<bounds.zmin||z>bounds.zmax)continue;
  const type=unit(cell,side,seed^0x9e17)<.40?2:unit(cell,side,seed^0x96e4)<.54?0:1,
   height=(type===2?8.7:14.6)*(.84+.32*unit(cell,side,seed^0xafd7)),foot=Math.max(.55,footRatios[type]*height*1.06),
   x=trail(z)+side*(foot+2.8+1.4*unit(cell,side,seed^0xc0b9)),y=sample(x,z),slope=Math.hypot(sample(x+1,z)-sample(x-1,z),sample(x,z+1)-sample(x,z-1))/2;
  if(x<bounds.xmin||x>bounds.xmax||!Number.isFinite(y)||!Number.isFinite(slope)||slope>1.05||y>166){rejected.surface++;continue}
  if(!safe(x,z,foot)){rejected.route++;continue}
  if(rows.some(q=>Math.hypot(x-q.x,z-q.z)<Math.max(7.4,foot+q.foot+.65))){rejected.spacing++;continue}
  const i=Math.round(x*100),k=Math.round(z*100),tile=Math.floor(x/64)+':'+Math.floor(z/64),p={id:'edge:'+i+':'+k,x,y,z,height,foot,species:species[type],model:type,tile,yaw:unit(i,k,seed+81)*Math.PI*2,tone:.8+.18*unit(i,k,seed+107),rank:unit(i,k,seed+133),slope,microhabitat:'young-path-edge'};
  const contact=seat(p);if(!contact||!Number.isFinite(contact.sink)||contact.sink<0){rejected.root++;continue;}rows.push({...p,sink:contact.sink});
 }
 return {rows,rejected,productionEligible:false,qualityHold:true};
}
export function overlapsEdgeHabitat(x,z,foot,spacing,edgeRows){return edgeRows.some(q=>Math.hypot(x-q.x,z-q.z)<Math.max(spacing,foot+q.foot+.65))}
