import * as T from 'three';
import {loadLibraryAssets,buildLibrary,libraryCamera} from './historic_library.mjs';
const version='fictional-historic-library-v1',seed=Number(new URLSearchParams(location.search).get('seed'));
if(!Number.isInteger(seed)||seed<0||seed>0xffffffff)throw Error('Invalid library seed');
const scene=new T.Scene(),camera=new T.PerspectiveCamera(48,innerWidth/innerHeight,.04,60);
scene.background=new T.Color(0x4b4031);
const renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});
renderer.setPixelRatio(1);renderer.setSize(innerWidth,innerHeight);renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.05;renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFShadowMap;document.body.appendChild(renderer.domElement);
const world=buildLibrary(scene,await loadLibraryAssets(),seed);
function check(q){
 if(q.library_version!==version||q.library_fictional!==true||q.layout!==seed||q.scene!=='card'||q.location!=='card'||q.light!=='day'||q.actor_profile!=null||q.crowd_count!==0||q.wet!==false||q.parked!==false||q.action!=='default'||!['push','arc','pull'].includes(q.camera)||!Number.isInteger(q.frames)||q.frames<1||q.frames>151)throw Error('Unsupported fictional library context');
}
window.setup=q=>{check(q);return{world:JSON.stringify(['historical_library',seed,version]),actor:null,meta:world.stats};};
window.drawFrame=(q,i,offset)=>{
 check(q);if(!Number.isInteger(i)||i<0||i>=q.frames)throw Error('Invalid library frame');
 const v={push:0,arc:1,pull:2}[q.camera];let u=i/Math.max(1,q.frames-1);if(v===2)u=1-u;
 const c=libraryCamera(camera,v,u);renderer.render(scene,camera);
 return {jpeg:renderer.domElement.toDataURL('image/jpeg',.96).split(',')[1],actor:null,pos:c.eye,view:c.eye,target:c.target,triangles:renderer.info.render.triangles,draws:renderer.info.render.calls,library_version:version,library_seed:seed,library_frame:i};
};window.ready=true;
