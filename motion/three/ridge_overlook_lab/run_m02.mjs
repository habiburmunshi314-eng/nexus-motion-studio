import {registerHooks} from 'node:module';import {fileURLToPath,pathToFileURL} from 'node:url';import {resolve} from 'node:path';import {readFileSync} from 'node:fs';import {createHash} from 'node:crypto';
const base=fileURLToPath(new URL('../vendor/node_modules/three/',import.meta.url)),mod=resolve(base,'build/three.module.js');
if(createHash('sha256').update(readFileSync(mod)).digest('hex')!=='104f56145899722094556490d787aae0617cc2fc3382f31df02d724ea1aee341')throw Error('Three r187 source mismatch');
registerHooks({resolve(s,c,n){const p=s==='three'?mod:s.startsWith('three/addons/')?resolve(base,'examples/jsm',s.slice(13)):null;return p?{url:pathToFileURL(p).href,shortCircuit:true}:n(s,c)}});
await import('./m02_pose_gate.mjs');
