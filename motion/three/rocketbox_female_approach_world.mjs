import * as T from 'three';
import {createRocketboxClearing} from './rocketbox_environment.mjs';
import {createFemaleChainActor} from './rocketbox_female_approach_actor.mjs';
const pins=await fetch('./rocketbox_pins.json').then(r=>r.json());
const scene=new T.Scene(),renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});
renderer.setPixelRatio(1);renderer.setSize(432,768);renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.06;renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFShadowMap;document.body.appendChild(renderer.domElement);
const camera=new T.PerspectiveCamera(43,432/768,.04,260);
const q={actor_profile:{id:'94bb65d84a06e1c3',age:27,female:true,wardrobe:'modern_neutral'},rocketbox_version:'rocketbox-female-approach-turn-v1',rocketbox_asset:'Female_Adult_01',rocketbox_clip:'approach_stop_turn_left',rocketbox_frames:152,rocketbox_group:0,scene:'forest',location:'forest',light:'day',wet:false,parked:false,crowd_count:0,action:'default',layout:671492,start:0,frames:152,camera:'push'};
let actor,world;const vec=()=>new T.Vector3(),states=[],obstacles=[];
function cameraAt(n,row){const u=n/151,v=u*u*(3-2*u),az=T.MathUtils.degToRad(-18+62*v),d=3.75-.25*v,h=row.hip;camera.position.set(h[0]+Math.sin(az)*d,1.47,h[2]+Math.cos(az)*d);camera.lookAt(h[0],.97,h[2]);camera.updateMatrixWorld(true);}
function measure(row){const bounds=new T.Box3(),p=vec(),screen={minX:Infinity,maxX:-Infinity,minY:Infinity,maxY:-Infinity,count:0};let minY=Infinity,maxX=0,hard=0;
actor.model.traverse(o=>{if(!o.isSkinnedMesh)return;for(let i=0;i<o.geometry.attributes.position.count;i++){o.getVertexPosition(i,p).applyMatrix4(o.matrixWorld);bounds.expandByPoint(p);minY=Math.min(minY,p.y);maxX=Math.max(maxX,Math.abs(p.x));p.project(camera);if(!Number.isFinite(p.x)||p.z<-1||p.z>1)throw Error('Actual mesh outside camera depth');screen.minX=Math.min(screen.minX,p.x);screen.maxX=Math.max(screen.maxX,p.x);screen.minY=Math.min(screen.minY,p.y);screen.maxY=Math.max(screen.maxY,p.y);screen.count++;}});
for(const b of obstacles)if(b.intersectsBox(bounds))hard++;
if(hard||minY<-.002||maxX>1.50||screen.minX<-.94||screen.maxX>.94||screen.minY<-.94||screen.maxY>.94)throw Error('Actor world/camera bounds failed '+JSON.stringify({n:row.frame,hard,minY,maxX,screen,bounds}));
return{name:q.rocketbox_asset,minY,maxX,hard,screen,bounds:{min:bounds.min.toArray(),max:bounds.max.toArray()},camera:camera.position.toArray(),...row};
}
window.setup=async()=>{
 world=await createRocketboxClearing({scene,renderer,seed:q.layout,basisRoot:window.__rocketboxBasisRoot,backgroundDepth:true});
 scene.updateMatrixWorld(true);const region=new T.Box3(new T.Vector3(-2,-.1,-4),new T.Vector3(2,2.5,1));
 let considered=0;scene.traverse(o=>{if(!o.isInstancedMesh)return;o.geometry.computeBoundingBox();const m=new T.Matrix4(),x=new T.Matrix4();for(let i=0;i<o.count;i++){o.getMatrixAt(i,m);x.multiplyMatrices(o.matrixWorld,m);const b=o.geometry.boundingBox.clone().applyMatrix4(x);considered++;if(b.intersectsBox(region))obstacles.push(b);}});
 actor=await createFemaleChainActor({scene,ground:world.ground,pins,q});window.actor=actor;for(let n=0;n<152;n++){const r=actor.at(n);cameraAt(n,r);states.push(measure(r));}
 return {q,meta:actor.stats,world:world.counts,obstacleBoxesTotal:considered,nearObstacleBoxes:obstacles.length,actualMeshTicks:states.length};};
window.sample=n=>{const r=actor.at(n);cameraAt(n,r);return measure(r)};
window.draw=n=>{const r=window.sample(n);renderer.render(scene,camera);return {row:r,jpeg:renderer.domElement.toDataURL('image/jpeg',.93).split(',')[1],triangles:renderer.info.render.triangles};};
window.ready=true;
