/** World-only seaside house lab. Source MIT geometry/baked light; original
 * seeded ceramic/book/fruit props. No source game, audio or character.
 */
import {G} from './vendor/glass-house/src/core/gl.js';
import {View} from './vendor/glass-house/src/core/view.js';
import {Rooms} from './vendor/glass-house/src/world/rooms.js';
import {MAT as M} from './vendor/glass-house/src/world/build.js';
import {rev,tube,ball} from './vendor/glass-house/src/world/kit.js';
import {random} from './landscape.mjs';
const seed=Number(new URLSearchParams(location.search).get('seed')??'0');
if(!Number.isInteger(seed)||seed<0||seed>0xffffffff)throw Error('Bad interior seed');
const r=random(seed),palette=[[.23,.49,.55],[.79,.47,.30],[.55,.66,.37],[.83,.79,.64]];
const tint=()=>palette[Math.floor(r()*palette.length)];
const view=new View(document.getElementById('view'));view.makeSun([-.40,.60,-.69],{center:[0,1,0],half:7,range:30});view.size(innerWidth,innerHeight,0);
const rooms=new Rooms(view);
// Cohesive decor schemes selected by story seed, not per camera. The source
// house geometry is still fixed; this changes material/light and prop layout.
const schemes=[
 {wall:[1.0,.98,.93],wood:[1.04,.92,.75],accent:[.95,1.04,1.16]},
 {wall:[.72,.85,.92],wood:[.65,.70,.76],accent:[.65,.91,1.22]},
 {wall:[1.08,.91,.74],wood:[.84,.70,.58],accent:[1.12,.72,.62]},
 {wall:[.79,.94,.77],wood:[.76,.86,.66],accent:[.73,1.05,.72]}
];
const scheme=schemes[seed%schemes.length],mul=(a,b)=>a.map((v,i)=>v*b[i]);
for(const room of rooms.list)for(const b of room.world.boxes){
 if(b.mat===M.planks||b.mat===M.oak||b.mat===M.walnut)b.tint=mul(b.tint,scheme.wood);
 else if(b.mat===M.lime)b.tint=mul(b.tint,scheme.accent);
 else if(b.mat===M.board||b.mat===M.plaster)b.tint=mul(b.tint,scheme.wall);
}
// Props anchored to actual source surfaces. Objects remain in identical
// positions throughout a story seed, independent of shot/time.
const kitchen=rooms.list[0].kit;
kitchen.group([seed%2?.34:-.34,.74,-.48],r()*.6,()=>kitchen.books(3,[0,0,0],.23));
kitchen.group([seed%2?-.34:.34,.74,-.48],0,()=>{
 const col=tint();kitchen.add(rev([[.001,.004],[.065,0],[.09,.016],[.10,.05],[.093,.067],[.082,.067],[.068,.026],[.001,.023]],36),M.glaze,{tint:col});
 for(let i=0;i<3;i++)kitchen.add(ball(.036,18,14),M.fruit,{at:[Math.cos(i*2.09)*.041,.052,Math.sin(i*2.09)*.041],tint:[[.8,.16,.055],[.96,.65,.09],[.65,.75,.25]][i]});
});
kitchen.group([.07,.74,-.27],0,()=>{
 const col=tint();kitchen.add(rev([[.001,0],[.039,0],[.045,.006],[.049,.095],[.047,.10],[.041,.10],[.040,.014],[.001,.014]],36),M.glaze,{tint:col});
 kitchen.add(tube([[.043,.079,0],[.077,.073,0],[.084,.044,0],[.061,.022,0],[.044,.026,0]],.009,10),M.glaze,{tint:col});
});
const gallery=rooms.list[1];for(let i=0;i<gallery.plinths.length;i++){
 const [x,z,w,y]=gallery.plinths[i],h=.37+r()*.25,rad=w*.28,cl=tint();
 gallery.kit.add(rev([[.001,0],[rad*.60,0],[rad,.06],[rad*.93,h*.49],[rad*.35,h*.83],[rad*.44,h],[rad*.29,h],[rad*.24,h*.85],[rad*.55,h*.45],[.001,.017]],40),M.glaze,{at:[x,y,z],tint:cl});
}
const hall=rooms.list[2].kit;hall.group([13.35,.77,1.25],r()*6.28,()=>{hall.pot(.22,.37,M.glaze,tint());hall.group([0,.32,0],0,()=>hall.broad(.53,7,.28,.22));});
const shotList=[
 {room:0,eye:[1.38,1.46,1.34],look:[-.22,.92,-.54],fov:65},
 {room:0,eye:[.85,1.14,.48],look:[-.24,.84,-.49],fov:52},
 {room:1,eye:[5.8,1.58,2.65],look:[7.25,1.15,-.1],fov:58},
 {room:1,eye:[8.6,1.70,2.85],look:[6.75,1.17,.28],fov:61},
 {room:2,eye:[15.6,1.8,6.4],look:[19.4,1.15,5.2],fov:57},
 {room:2,eye:[12.5,1.7,2.65],look:[13.55,1.1,1.3],fov:61},
];
await rooms.build(f=>{window.progress=f;console.info('BAKE',f.toFixed(3));});
function clearance(room,eye){let min=Infinity;for(const b of room.world.boxes){if(!b.draw)continue;let d=0;for(let j=0;j<3;j++)d+=Math.max(0,b.min[j]-eye[j],eye[j]-b.max[j])**2;min=Math.min(min,Math.sqrt(d))}return min;}
window.frame=(n,i,progress=0)=>{
 if(!Number.isInteger(i)||i<0||!shotList[n])throw Error('Invalid fixed room view');
 const q=shotList[n],room=rooms.list[q.room],u=Math.max(0,Math.min(1,progress)),eye=[q.eye[0]-.17*u,q.eye[1]-.06*u,q.eye[2]-.28*u],gap=clearance(room,eye);if(gap<.15)throw Error('Camera obstructed by room solid');
 rooms.enter(room);view.camera.position.set(...eye);view.camera.lookAt(...q.look);view.camera.fov=q.fov;view.camera.updateProjectionMatrix();
 G.uTime.value=i/30;view.glassDirty=3;view.post.cut=true;view.render();view.r.getContext().finish();
 return {frame:i,seed,room:room.name,camera:eye,target:q.look,curtains:room.cloth.length,clearance:gap,stats:view.r.info.render,shaderError:window.__shaderError??null};
};
function valid(q){return q?.scene==='room'&&q.location==='room'&&q.coastal_interior===true&&['kitchen','gallery','hall'].includes(q.interior_kind)&&q.light==='day'&&!q.wet&&!q.actor_profile&&q.crowd_count===0&&q.layout===seed&&Number.isInteger(q.frames)&&q.frames>0;}
window.setup=q=>{if(!valid(q))throw Error('Unsupported verified coastal room');return {world:'coastal-room:'+seed,actor:null,room:q.interior_kind};};
window.drawFrame=(q,i,offset)=>{
 if(!valid(q)||!Number.isInteger(i)||i<0||i>=q.frames||!Number.isInteger(offset)||offset<0)throw Error('Invalid room frame/plan');
 const idx={kitchen:0,gallery:2,hall:4}[q.interior_kind]+(q.camera==='arc'?1:0);
 const progress=i/Math.max(1,q.frames-1),r=window.frame(idx,offset+i,q.camera==='pull'?1-progress:progress);
 if(r.shaderError)throw Error(String(r.shaderError));
 return {actor:null,pos:{x:r.camera[0],y:r.camera[1],z:r.camera[2]},room:r.room,clearance:r.clearance,draws:r.stats.calls,triangles:r.stats.triangles,jpeg:view.r.domElement.toDataURL('image/jpeg',.96).split(',')[1]};
};
window.frame(0,0);window.ready=true;
