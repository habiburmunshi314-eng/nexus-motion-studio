import * as THREE from 'three';
import {makeWaves} from './src/waves.js';
import {makeSky,makeClouds,makeEnvironment} from './src/sky.js';
import {makeSea} from './src/sea.js';
import {LAYOUT,makeDepthMap,makeBarGeometry,seaDepth} from './src/world.js';
import {loadWorld} from './src/stone.js';
import {makeLife} from './src/life.js';
import {makePost} from './src/post.js';
const renderer=new THREE.WebGLRenderer({antialias:false,preserveDrawingBuffer:true,powerPreference:'high-performance'});
renderer.outputColorSpace=THREE.SRGBColorSpace;renderer.toneMapping=THREE.NoToneMapping;renderer.setPixelRatio(1);renderer.setSize(innerWidth,innerHeight);document.body.append(renderer.domElement);
const sunDir=new THREE.Vector3(...LAYOUT.sun).normalize(),sunColor=new THREE.Color(1,.965,.9),scene=new THREE.Scene(),camera=new THREE.PerspectiveCamera(55,innerWidth/innerHeight,.5,30000);
const waves=makeWaves(renderer,sunDir),sky=makeSky(sunDir);sky.dome.scale.setScalar(9000);scene.add(sky.dome);
const cloudRing=await makeClouds(renderer,sunDir),clouds=cloudRing.group;scene.add(clouds);
scene.environment=makeEnvironment(renderer,sunDir,clouds);scene.environmentIntensity=.6;
const sun=new THREE.DirectionalLight(sunColor,5.6);sun.position.copy(sunDir).multiplyScalar(40);scene.add(sun,sun.target);
const sea=makeSea(renderer,{sunDir,sunColor,waves,depthMap:makeDepthMap()});sea.shared.uPano.value=cloudRing.state.pano;scene.add(sea.floor,sea.surface);
const barSand=new THREE.Mesh(makeBarGeometry(),sea.sandMat);barSand.frustumCulled=false;barSand.renderOrder=-1;scene.add(barSand);
const world=await loadWorld({scene,sea}),life=makeLife({scene,sea,waves,world});if(!world.meta||life.boats.boats.length!==2)throw Error('Missing original licensed models');
const post=makePost(renderer);post.grade.uniforms.uExposure.value=1;post.grade.uniforms.uSat.value=.88;post.setSize(innerWidth,innerHeight);sea.setSize(innerWidth*.8,innerHeight*.8);
const hide=[sea.floor,sea.surface,sky.dome,clouds,barSand,...world.hideInMirror];
let i=-1;window.frame=(n,view)=>{
 if(!Number.isInteger(n)||n<=i||n>180)throw Error('Invalid frame clock');
 for(;i<n;){i++;const t=i/30;life.update(t,i===0?0:1/30);world.update(t);}
 const t=n/30;
 if(view===0){camera.position.set(3,12,-40);camera.lookAt(30,13,-85);}
 else{camera.position.set(4,15,58);camera.lookAt(18,5,-20);}
 waves.update(t);clouds.userData.update(t);sea.shared.uPanoRot.value=cloudRing.state.drift;sea.update(scene,camera,t,hide);post.render(scene,camera);
 const sample={h:0,sx:0,sz:0};waves.sample(38,5,t,sample);
 return {frame:n,time:t,position:camera.position.toArray(),parts:Object.keys(world.parts).length,boats:life.boats.boats.map(b=>({p:b.g.position.toArray(),r:b.g.rotation.toArray().slice(0,3),depth:seaDepth(b.g.position.x,b.g.position.z)})),wave:sample,triangles:renderer.info.render.triangles,jpeg:renderer.domElement.toDataURL('image/jpeg',.94).split(',')[1]};
};window.ready=true;
