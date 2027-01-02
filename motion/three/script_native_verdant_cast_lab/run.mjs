import {registerHooks}from'node:module';import{resolve}from'node:path';import{pathToFileURL}from'node:url';import{writeFileSync,readFileSync}from'node:fs';import{createHash}from'node:crypto';
const base=resolve('../jungle_highland_environment/motion/three/vendor/node_modules/three'),mod=resolve(base,'build/three.module.js');
if(createHash('sha256').update(readFileSync(mod)).digest('hex')!=='104f56145899722094556490d787aae0617cc2fc3382f31df02d724ea1aee341')throw Error('Three r187 source mismatch');
registerHooks({resolve(s,c,n){const p=s==='three'?mod:s.startsWith('three/addons/')?resolve(base,'examples/jsm',s.slice(13)):null;return p?{url:pathToFileURL(p).href,shortCircuit:true}:n(s,c)}});
try{await import('./gate.mjs')}catch(e){writeFileSync('hold_receipt.json',JSON.stringify({status:'HOLD_geometry_or_compatibility_gate',message:String(e),rasterCount:0,renderAuthorized:false},null,2));throw e}
