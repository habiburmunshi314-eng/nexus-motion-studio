import {createChairChainActor} from './rocketbox_chair_chain_actor.mjs';
import {createRocketboxClearing} from './rocketbox_environment.mjs';
import {createCameraVisibility} from './camera_visibility.mjs';
import {exactBytes} from './rocketbox_cast.mjs';
import {addChairChainGrove} from './rocketbox_chair_chain_grove.mjs';
import {installChairChainPage} from './rocketbox_chair_chain_page.mjs';
const pins=await fetch('./rocketbox_pins.json').then(r=>{if(!r.ok)throw Error('Missing exact actor pins');return r.json()});
const environmentPins=await fetch('./rocketbox_environment_pins.json').then(r=>{if(!r.ok)throw Error('Missing exact environment pins');return r.json()});
installChairChainPage({createActor:createChairChainActor,createWorld:createRocketboxClearing,createVisibility:createCameraVisibility,addGrove:addChairChainGrove,exactBytes,environmentPins,pins,assetRoot:'./assets/rocketbox/',worldAssetRoot:'./assets/',basisRoot:window.__rocketboxBasisRoot||'./vendor/node_modules/three/examples/jsm/libs/basis/'});
