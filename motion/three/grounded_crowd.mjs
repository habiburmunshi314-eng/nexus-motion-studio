/** Audited grounded adult crowd, for a broad pedestrian path only.
 * No wrapping/teleports, no route crossing and no substituted actors.
 */
export function crowdRoutes(count,{lanes=4,spacing=1.85,rowGap=4.0,startZ=19,travel=8,seed=823,lead=false}={}){
 if(!Number.isInteger(count)||count<1||count>(lead?33:32)||!Number.isInteger(lanes)||lanes<2||lanes>6||spacing<1.4||rowGap<3.5||travel<6||travel>12)throw new RangeError('Crowd route geometry out of range');
 let state=seed>>>0;const rnd=()=>{state=(Math.imul(state,1664525)+1013904223)>>>0;return state/4294967296};
 const out=Array.from({length:count},(_,i)=>{
  if(lead&&i===0)return {lane:-1,row:0,laneOffset:0,startZ:9,endZ:1,walkSpeed:.93,stepLength:.50,stepFrequency:1.85,startDelay:0};
  const ix=i-(lead?1:0),lane=ix%lanes,row=Math.floor(ix/lanes),dir=lane%2?1:-1;
  const z=startZ-row*rowGap+(rnd()-.5)*.85+(lane%2?.22:-.22);
  return {lane,row,laneOffset:(lead?[-3.3,-1.65,1.65,3.3][lane]:(lane-(lanes-1)/2)*spacing)+(rnd()-.5)*.32,startZ:z,endZ:z+dir*travel,walkSpeed:.83+rnd()*.14,stepLength:.50,stepFrequency:1.85,startDelay:(ix*7+(seed%13))%11};
 });
 if(out.some(r=>Math.max(r.startZ,r.endZ)>29||Math.min(r.startZ,r.endZ)<-68))throw new RangeError('Crowd leaves near ground');
 return out;
}
export function minimumSpacing(positions){
 let min=Infinity;
 for(let i=0;i<positions.length;i++)for(let j=0;j<i;j++)
  min=Math.min(min,Math.hypot(positions[i].x-positions[j].x,positions[i].z-positions[j].z));
 return min;
}
export async function createGroundedCrowd({scene,world,records,T,dependency,GLTFLoader,createCast,layout={} }){
 if(!world?.walkMeshes?.length||!Array.isArray(records)||records.length<1||records.length>(layout.lead?33:32)||new Set(records.map(r=>r.id)).size!==records.length||new Set(records.map(r=>r.sha256)).size!==records.length)throw TypeError('Unique immutable crowd profiles required');
 const routes=crowdRoutes(records.length,layout);
 if(layout.lead&&layout.lanes!==undefined&&layout.lanes!==4)throw RangeError('Lead crowd route requires four background lanes');
 if(!Number.isFinite(world.trailHalfWidth)||routes.some(r=>Math.abs(r.laneOffset)+.55>world.trailHalfWidth))throw RangeError('Crowd path too narrow');
 const actors=[];
 for(let i=0;i<records.length;i++)actors.push(await createCast({scene,world,profile:records[i].profile,modelRecord:records[i],T,dependency,GLTFLoader,route:routes[i]}));
 let last=-1,minSeen=Infinity;
 return {actors,routes,
  frame(n){
   if(!Number.isInteger(n)||n<last||n>150)throw RangeError('Crowd proof supports monotonically increasing 5 second windows');
   let states;
   // Check every simulated tick. Each cast runs its planted-foot mesh
   // correction even while seeking; only returned detail is sampled.
   while(last<n){last++;states=actors.map(a=>a.frame(last,{measure:last===n}));minSeen=Math.min(minSeen,minimumSpacing(states.map(s=>s.position)));if(minSeen<.75)throw Error('Crowd clearance violated');}
   if(!states)states=actors.map(a=>a.frame(n));
   return {frame:n,minSpacing:minSeen,actors:states};
  },dispose(){actors.forEach(a=>a.dispose());}
 };
}
