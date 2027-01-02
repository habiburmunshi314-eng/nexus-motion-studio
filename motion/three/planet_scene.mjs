/** Source-pinned procedural celestial illustrations, never real astronomical footage. */
import * as T from 'three';
import {Planet} from './vendor/procedural-planets/src/engine/Planet.js';
import {PlanetRenderer} from './vendor/procedural-planets/src/engine/PlanetRenderer.js';
const query=new URLSearchParams(location.search);
const preset=query.get('preset')??'terran',seed=Number(query.get('seed')??42);
const supported=new Set(['terran','ringed','sun','orbit']);
if(!supported.has(preset)||!Number.isInteger(seed)||seed<0||seed>0xffffffff)throw Error('Unsupported celestial illustration');
const renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});renderer.setSize(innerWidth,innerHeight);renderer.setPixelRatio(1);document.body.appendChild(renderer.domElement);
const scene=new T.Scene(),camera=new T.PerspectiveCamera(48,innerWidth/innerHeight,1,1e7);scene.background=new T.Color(0x000005);
const orbit=preset==='orbit',sunDir=new T.Vector3(-.72,.32,.75).normalize();
const planet=new Planet({preset:orbit?'terran':preset,seed,radius:1000,cloudQuality:64,renderResolution:1,...(orbit?{lightSource:sunDir}:{})});
scene.add(planet);
const bodies=[planet];let moon=null;
if(orbit){moon=new Planet({preset:'moon',seed:(seed^0x7feb352d)>>>0,radius:260,lightSource:sunDir,renderResolution:1});scene.add(moon);bodies.push(moon);}
const pass=new PlanetRenderer(renderer,{background:'stars',autoUpdate:false,impostors:false});
const distance=preset==='ringed'?10500:orbit?7200:4800;
const look=new T.Vector3(orbit?470:0,0,0);
camera.position.set(look.x,300,distance);camera.lookAt(look);
function pose(i){
 const t=i/30;planet.time=t;planet.rotation.y=t*.16;
 if(moon){
  const a=.25+t*.19;moon.position.set(1850*Math.cos(a),290*Math.sin(a),1850*Math.sin(a));moon.rotation.y=a;moon.time=t;
  if(moon.position.length()<planet.params.radius+moon.params.radius+50)throw Error('Body intersection');
 }
 camera.position.set(look.x+160*Math.sin(t*.3),380+35*Math.sin(t*.6),distance);camera.lookAt(look);camera.updateMatrixWorld();
}
pose(0);
await pass.prepare(bodies,camera,{onProgress:r=>console.info('PREPARE',r.stage,r.progress)});
function frame(i){
 if(!Number.isInteger(i)||i<0||i>9000)throw Error('Invalid celestial frame');
 pose(i);renderer.render(scene,camera);pass.render(bodies,camera,{delta:0});renderer.getContext().finish();
 if(pass.info.pending!==0||pass.info.planets!==bodies.length)throw Error('Celestial shader or body not visible');
 return {frame:i,seed,preset,time:planet.time,rotation:planet.rotation.y,stats:{...pass.info},pos:{x:camera.position.x,y:camera.position.y,z:camera.position.z},moon:moon?moon.position.toArray():null,moonDistance:moon?moon.position.length():null,jpeg:renderer.domElement.toDataURL('image/jpeg',.95).split(',')[1]};
}
function valid(q){return q?.scene==='space'&&q.location==='space'&&q.fictional_space===true&&q.space_preset===preset&&q.layout===seed&&!q.actor_profile&&q.crowd_count===0&&!q.wet&&Number.isInteger(q.frames)&&q.frames>0;}
window.setup=q=>{if(!valid(q))throw Error('Unsupported fictional space plan');return {world:'fictional-space:'+seed+':'+preset,actor:null,preset,bodies:bodies.length};};
window.drawFrame=(q,i,offset)=>{if(!valid(q)||!Number.isInteger(i)||i<0||i>=q.frames||!Number.isInteger(offset)||offset<0)throw Error('Invalid celestial plan frame');return {actor:null,...frame(offset+i)};};
window.frame=frame;
frame(0);window.ready=true;
