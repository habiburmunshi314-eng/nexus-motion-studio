import * as T from 'three';
import {buildTerrainWorld} from '../../nexus_motion_quality/motion/three/procedural_world_terrain_lab/terrain.mjs';
import {proposeMountainSceneCamera} from './scenic_camera.mjs';
const req=(ok,m)=>{if(!ok)throw Error(m)};
const rawReceipts={proposal:await(await fetch('proposal.json')).text(),pose:await(await fetch('actual_mountain_pose_receipt.json.txt')).text(),boxes:await(await fetch('actual_mountain_boxes.json.txt')).text()},p=JSON.parse(rawReceipts.proposal),receipt=JSON.parse(rawReceipts.pose),curve=receipt.curveProposal,boxes=JSON.parse(rawReceipts.boxes),world=p.proposed_compiled.worlds.alpine;
const sourceTerrain=buildTerrainWorld(T,world,{labOnly:true});
window.prepareMountainCamera=async adapted=>{
 const terrain=adapted?.terrain||adapted;
 req(terrain?.binding?.worldId==='alpine'&&terrain.binding.seed===world.seed&&terrain.meshes.length===9&&terrain.renderAuthorized===false,'Actual mountain terrain adapter required');
 const center=terrain.meshes.find(o=>o.userData.region[0]===1&&o.userData.region[1]===1),gp=center.geometry.attributes.position,gi=center.geometry.index,half=world.extent_m/2;req(gp.count===73*73&&gi.count===72*72*6,'Actual terrain local topology changed');
 const ray=new T.Raycaster(new T.Vector3(),new T.Vector3(0,-1,0));let probes=0,rays=0,maxErr=0;const memo=new Map();
 function ground(x,z){req(Math.abs(x)<half&&Math.abs(z)<half,'Actual camera left verified local terrain');const key=x+':'+z;if(memo.has(key))return memo.get(key);const i=Math.min(71,Math.max(0,Math.floor((x+half)/(2*half)*72))),j=Math.min(71,Math.max(0,Math.floor((z+half)/(2*half)*72))),offset=6*(j*72+i);let y=null;for(let k=offset;k<offset+6;k+=3){const a=gi.getX(k),b=gi.getX(k+1),c=gi.getX(k+2),ax=gp.getX(a),az=gp.getZ(a),bx=gp.getX(b),bz=gp.getZ(b),cx=gp.getX(c),cz=gp.getZ(c),d=(bz-cz)*(ax-cx)+(cx-bx)*(az-cz),u=((bz-cz)*(x-cx)+(cx-bx)*(z-cz))/d,v=((cz-az)*(x-cx)+(ax-cx)*(z-cz))/d,h=1-u-v;if(u>=-1e-6&&v>=-1e-6&&h>=-1e-6){y=u*gp.getY(a)+v*gp.getY(b)+h*gp.getY(c);break;}}req(Number.isFinite(y),'Actual terrain triangle missing');if(probes++%997===0){ray.ray.origin.set(x,terrain.stats.actualBounds.maxY+2,z);const h=ray.intersectObject(center,false)[0];req(h,'Independent camera ground ray missing');maxErr=Math.max(maxErr,Math.abs(y-h.point.y));rays++;req(maxErr<1e-7,'Camera exact terrain ray mismatch');}memo.set(key,y);return y;}
 const result=await proposeMountainSceneCamera({T,p,curve,boxes,terrain,ground,rawReceipts,optIn:true});
 window.scenicReceipt={...result,actualGroundSampling:{probes,rays,maxErr}};return window.scenicReceipt;
};
// Explicit source adapter must be provided once independently verified; no original-terrain fallback.
window.sourceTerrainReady={worldId:world.id,seed:world.seed,renderAuthorized:false};
window.sourceTerrain=sourceTerrain;window.ready=true;
