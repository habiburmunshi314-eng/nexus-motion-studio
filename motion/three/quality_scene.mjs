/** Explicit lab renderer. No per-story scene or identity constants. */
import * as T from 'three';
import {planLandscaping} from './vendor/rocks/src/landscaping-planner.js';
import {compileLandscapingV10} from './vendor/rocks/src/landscaping-compiler.js';
import {addTriplanarProjection} from './vendor/rocks/src/landscaping-materials.js';
import {createRockFeature} from './rocks.mjs';
import {createGrove,growLevels,createMatureGrove} from './vendor/WeedsJS/src/grove.js';
import {growTree,growConifer} from './vendor/WeedsJS/src/trees.js';
import {createPerson} from './vendor/roamwright/rendering/people/person.js';
import {todaysGarments} from './vendor/roamwright/geometry/people/wardrobe-today.js';
import {createActor} from './actors.mjs';
import {createLandscape} from './landscape.mjs';
import {makeDistantRelief} from './far_erosion.mjs';
import {applyDistantMaterial} from './far_material.mjs';
import {createMountainRail,verifyRailGround} from './mountain_rail.mjs';
import {createTevyForest} from './tevy_tree_kit.mjs';
import {createDistantStands,scatterStands} from './forest_stands.mjs';
import {terrainGridHeight} from './road_extension.mjs';
import {createNaturalFirStands} from './natural_fir_stands.mjs';
import {applyValleyFogToScene,fogParams} from './valley_fog.mjs';
import {loadWoodlandScans,placeWoodlandScans,woodlandFocusCamera,verifyWoodlandWorld} from './woodland_scan_dressing.mjs';
import {installBakedWoodlandDaylight} from './woodland_daylight.mjs';
import {eligibleShot,worldKey,actorPosition,cameraPosition} from './shot_contract.mjs';
let renderer,scene,camera,world,actor,speed,activeKey,activeRail,activeRailStats,activeMist;
function setRail(q){activeRail=q.landscape_camera?createMountainRail(world,{style:q.camera,seed:q.layout,frames:q.frames}):null;activeRailStats=activeRail?verifyRailGround(T,world,activeRail):null;}
function sceneMeta(q,key){return {world:key,...(q.woodland_daylight?{woodland_daylight:q.woodland_daylight}:{}),...(q.woodland_dressing?{woodland_dressing:q.woodland_dressing,woodland_focus:q.woodland_focus,dressing:Object.fromEntries(Object.entries(world.counts).filter(([k])=>k.startsWith('dressing')))}:{}),actor:actor?.id,trees:world.counts.trees,grass:world.counts.grass,rocks:world.counts.rocks,rockFailures:world.counts.rockFailures,...(q.distant_relief?{relief:Object.fromEntries(Object.entries(world.counts).filter(([k])=>k.startsWith('relief')))}:{}),...(q.distant_stands?{stands:Object.fromEntries(Object.entries(world.counts).filter(([k])=>k.startsWith('stand')))}:{}),...(q.scenic_forest?{scenic:Object.fromEntries(Object.entries(world.counts).filter(([k])=>k.startsWith('tevy'))),rail:activeRailStats}:{}),...(activeMist?{scenic_mist:q.scenic_mist,mist:{params:fogParams,materials:activeMist.materials}}:{}),...(q.far_fir?{far_fir:q.far_fir,fir:Object.fromEntries(Object.entries(world.counts).filter(([k])=>k.startsWith('fir')))}:{})};}
window.setup=async(q)=>{
 if(q.woodland_daylight!=null&&(q.woodland_daylight!=='woodland-daylight-sh-v1'||q.woodland_dressing!=='woodland-scans-v1'))throw Error('Unverified woodland daylight')
 if((q.woodland_dressing!=null||q.woodland_focus!=null)&&(q.woodland_dressing!=='woodland-scans-v1'||!['log','rock','stump'].includes(q.woodland_focus)||q.location!=='forest'||q.scene!=='forest'||q.light!=='day'||!['push','arc','pull'].includes(q.camera)||q.wet||q.parked||q.actor_profile||q.crowd_count!==0||q.tevy_forest||q.moss_forest||q.distant_relief||q.scenic_mist||q.far_fir||q.scenic_forest))throw Error('Unverified woodland scan route');
 if(q.far_fir!=null&&(q.far_fir!=='yomotsu-lod2-v1'||q.scenic_forest!=='tevy-stands-v1'||q.landscape_camera!=='arc-distance-v1'||q.location!=='mountain'||q.light!=='day'||q.wet||q.actor_profile||q.crowd_count!==0||!['mountain','forest','road'].includes(q.scene)))throw Error('Unverified distant fir route');
 if(q.scenic_mist!=null&&(q.scenic_mist!=='valley-density-v1'||q.scenic_forest!=='tevy-stands-v1'||q.landscape_camera!=='arc-distance-v1'||q.location!=='mountain'||q.light!=='day'||q.wet||q.actor_profile||q.crowd_count!==0||!['mountain','forest','road'].includes(q.scene)))throw Error('Unverified scenic mist route');
 if((q.landscape_camera||q.scenic_forest)&&(q.landscape_camera!=='arc-distance-v1'||q.scenic_forest!=='tevy-stands-v1'||q.distant_stands!=='temperate-stand-v1'||q.distant_relief!=='thermal-slope-v1'))throw Error('Unverified scenic camera route');
 if(q.distant_relief&&(q.distant_relief!=='thermal-slope-v1'||q.location!=='mountain'||q.actor_profile||q.light!=='day'||!['mountain','forest','road'].includes(q.scene)))throw new Error('Unverified distant relief shot');
 if(q.distant_stands&&(q.distant_stands!=='temperate-stand-v1'||q.distant_relief!=='thermal-slope-v1'))throw Error('Unverified distant stand shot');
 if(!eligibleShot(q))throw new Error('Unverified lab shot type');
 const key=worldKey(q);
 if(activeKey===key){setRail(q);return sceneMeta(q,key);}
 // Clean previous rendering resources between distinct worlds.
 if(scene){actor?.dispose();const disposed=new Set();scene.traverse(ob=>{for(const m of [ob.geometry,...(Array.isArray(ob.material)?ob.material:[ob.material])])if(m&&!disposed.has(m)){for(const val of Object.values(m))if(val?.isTexture&&!disposed.has(val)){val.dispose();disposed.add(val)}m.dispose?.();disposed.add(m)}});renderer?.dispose();renderer?.domElement.remove()}
 renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true,powerPreference:'high-performance'});renderer.setSize(innerWidth,innerHeight);renderer.setPixelRatio(1);renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.03;renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap;document.body.appendChild(renderer.domElement);
 scene=new T.Scene();camera=new T.PerspectiveCamera(47,innerWidth/innerHeight,.04,1400);
 const woodlandProtos=q.woodland_dressing?await loadWoodlandScans({THREE:T,base:'./assets/woodland_scans/',pins:await fetch('./woodland_scan_pins.json').then(r=>{if(!r.ok)throw Error('Missing pinned woodland scan manifest');return r.json()})}):null;
 world=await createLandscape({scene,THREE:T,...(woodlandProtos?{groundDressingFactory:o=>placeWoodlandScans({...o,protos:woodlandProtos,terrainGridHeight,sceneKind:'forest'})}:{}),dependency:{growLevels,createGrove,growTree,createMatureGrove,planLandscaping,compileLandscapingV10,addTriplanarProjection,createRockFeature},seed:q.layout,biome:q.location,light:q.light,assetRoot:'./assets/',quality:'preview',...(q.distant_relief?{distantReliefFactory:makeDistantRelief,distantMaterialFactory:applyDistantMaterial}:{}),...(q.scenic_forest?{forestKit:o=>createTevyForest({...o,renderer})}:{}),...(q.distant_stands?{distantStandFactory:o=>q.far_fir?createNaturalFirStands({...o,growConifer,growTree,scatterStands,terrainGridHeight,minDepth:-120}):createDistantStands({...o,growConifer,growTree,minDepth:q.scenic_forest?-120:-42})}:{})});
 if(woodlandProtos)Object.assign(world.counts,verifyWoodlandWorld(T,scene,world));
 if(q.woodland_daylight)world.counts.dressingDaylightConfig=installBakedWoodlandDaylight(T,scene,world);
 actor=q.actor_profile?createActor({scene,THREE:T,dependency:{createPerson,todaysGarments},profile:q.actor_profile}):null;
 activeMist=q.scenic_mist?applyValleyFogToScene(scene):null;
 if(activeMist&&activeMist.materials<1)throw Error('No scenic mist materials installed');
 speed=actor?.setAction(q.scene==='walk'&&!q.parked?'walk':'stand',.85)??0;
 activeKey=key;
 setRail(q);return sceneMeta(q,key);
};
window.drawFrame=(q,i,offset)=>{
 if(!Number.isInteger(i)||i<0||i>=q.frames||!Number.isInteger(offset)||offset<0||activeKey!==worldKey(q))throw new Error('Invalid deterministic shot frame');
 const t=(offset+i)/30,progress=i/Math.max(1,q.frames-1),pos=actorPosition(world,speed,t);
 if(actor)actor.frame(t,camera.position,{...pos,yaw:Math.PI,travel:false});
 const shot=q.woodland_dressing?woodlandFocusCamera(world,q.camera,progress,q.woodland_focus):activeRail?activeRail.rows[i]:cameraPosition(world,pos,q.camera,progress,!!actor);
 camera.position.set(...shot.eye);camera.lookAt(...shot.target);
 world.update(camera,t);renderer.render(scene,camera);
 return {...(q.woodland_daylight?{woodland_daylight:q.woodland_daylight}:{}),...(q.woodland_dressing?{woodland_dressing:q.woodland_dressing,woodland_focus:q.woodland_focus}:{}),jpeg:renderer.domElement.toDataURL('image/jpeg',.96).split(',')[1],actor:actor?.id??null,draws:renderer.info.render.calls,triangles:renderer.info.render.triangles,pos,view:shot.eye,...(activeRail?{railRow:shot,railPathHash:activeRailStats.railPathHash}:{}),...(activeMist?{scenic_mist:q.scenic_mist}:{}),...(q.far_fir?{far_fir:q.far_fir}:{})};
};
window.ready=true;
