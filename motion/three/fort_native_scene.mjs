import * as T from 'three';import {loadFort,buildFort,fortCamera} from './fort_courtyard.mjs';
const u=new URLSearchParams(location.search),seed=Number(u.get('seed')),mode='detailed';
const scene=new T.Scene(),camera=new T.PerspectiveCamera(56,innerWidth/innerHeight,.1,480);
scene.background=new T.Color(0xb2c7d7);scene.fog=new T.FogExp2(0xb2c7d7,.0045);
const renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});renderer.setSize(innerWidth,innerHeight);renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap;renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.10;document.body.append(renderer.domElement);
scene.add(new T.HemisphereLight(0xc4ddf4,0x72654e,2.25));
const sun=new T.DirectionalLight(0xffe1b7,3.5);sun.position.set(-30,41,32);sun.target.position.set(0,0,-6);sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);Object.assign(sun.shadow.camera,{left:-40,right:40,top:40,bottom:-40,near:1,far:130});sun.shadow.normalBias=.035;scene.add(sun,sun.target);
const asset='./assets/';
const tl=new T.TextureLoader(),[diff,normal,rough]=await Promise.all(['rocky_trail_Diffuse.jpg','rocky_trail_nor_gl.jpg','rocky_trail_Rough.jpg'].map(f=>tl.loadAsync(asset+f)));
diff.colorSpace=T.SRGBColorSpace;for(const m of [diff,normal,rough]){m.wrapS=m.wrapT=T.RepeatWrapping;m.repeat.set(24,24);m.anisotropy=4;}
const ground=new T.Mesh(new T.PlaneGeometry(96,96,4,4),new T.MeshStandardMaterial({map:diff,normalMap:normal,roughnessMap:rough,roughness:.88}));ground.rotation.x=-Math.PI/2;ground.receiveShadow=true;scene.add(ground);
// One consistent bounded heightfield outside the 96m courtyard foundation;
// no shifted terrain overlapping the playable area.
const g=new T.PlaneGeometry(500,500,120,120);g.rotateX(-Math.PI/2);const a=g.attributes.position,col=[];
for(let j=0;j<a.count;j++){const x=a.getX(j),z=a.getZ(j),r=Math.max(Math.abs(x),Math.abs(z)),fade=Math.max(0,Math.min(1,(r-49)/55));
 const h=fade*(15+8*Math.sin(x*.025+seed*.0001)+8*Math.cos(z*.032)+6*Math.sin((x+z)*.047));a.setY(j,-1.2+Math.max(0,h));
 const t=Math.min(1,Math.max(0,(r-72)/165)),c=new T.Color(0x688453).lerp(new T.Color(0x79938f),t);col.push(c.r,c.g,c.b);}
g.setAttribute('color',new T.Float32BufferAttribute(col,3));g.computeVertexNormals();scene.add(new T.Mesh(g,new T.MeshStandardMaterial({vertexColors:true,roughness:1})));
const root='./assets/fort_courtyard/',pins=await fetch('./fort_pins.json').then(r=>r.json()),source=await loadFort(T,root+'modular_fort_01/',pins),world=buildFort(T,scene,source,{seed,mode});
scene.updateMatrixWorld(true);const ray=new T.Raycaster(new T.Vector3(),new T.Vector3(0,-1,0));let probes=0,error=0;for(const r of world.rows)for(const x of [r.min[0],r.x,r.max[0]])for(const z of [r.min[2],r.z,r.max[2]]){ray.ray.origin.set(x,90,z);const hit=ray.intersectObject(ground,false)[0];if(!hit)throw Error('Fort outside ground plane');probes++;error=Math.max(error,Math.abs(hit.point.y-r.min[1]-.012));}
if(error>.001)throw Error('Fort ground error '+error);

window.setup=q=>{
 if(q.fort_version!=='modular-fort-courtyard-v1'||q.fort_fictional!==true||q.layout!==seed||q.scene!=='card'||q.location!=='card'||q.light!=='day'||q.actor_profile||q.crowd_count!==0||q.wet||q.parked||!['push','arc','pull'].includes(q.camera))throw Error('Unsupported fictional fort context');
 return {world:JSON.stringify(['historical_fort',seed,q.fort_version]),actor:null,fort_seed:seed,meta:world.stats,rows:world.rows,probes,error};
};
window.drawFrame=(q,i,offset)=>{
 if(!Number.isInteger(i)||i<0||i>=q.frames||q.layout!==seed)throw Error('Invalid fort frame');
 let p=i/Math.max(1,q.frames-1);if(q.camera==='pull')p=1-p;
 const v={push:0,arc:1,pull:2}[q.camera],c=fortCamera(seed,v,p);camera.position.set(...c.eye);camera.lookAt(...c.target);renderer.render(scene,camera);
 return {jpeg:renderer.domElement.toDataURL('image/jpeg',.96).split(',')[1],actor:null,pos:c.eye,view:c.eye,triangles:renderer.info.render.triangles,draws:renderer.info.render.calls,fort_version:q.fort_version,fort_seed:seed,fort_frame:i};
};window.ready=true;
