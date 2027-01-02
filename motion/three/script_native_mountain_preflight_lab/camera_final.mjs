import * as T from 'three';
import './camera_driver.mjs';
import {buildAlpinePanorama} from '../mountain_panorama_environment/motion/three/alpine_panorama_terrain.mjs';
const p=await(await fetch('proposal.json')).json(),w=p.proposed_compiled.worlds.alpine;
const pan=buildAlpinePanorama(T,w,window.sourceTerrain,{mode:'script-world-alpine-panorama-geometry-lab'});
if(!pan.stats.geometryPass||!pan.stats.rootSourceUnchanged)throw Error('Actual adapted mountain geometry HOLD');
await window.prepareMountainCamera(pan);
window.scenicReceipt={...window.scenicReceipt,actualPanoramaStats:pan.stats};
