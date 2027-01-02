import test from 'node:test';
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import * as T from './vendor/node_modules/three/build/three.module.js';
import {firPrototype} from './natural_fir_stands.mjs';
const hash=a=>createHash('sha256').update(Buffer.from(a.buffer,a.byteOffset,a.byteLength)).digest('hex');
test('deterministic real LOD2 geometry and planted-root bounds',()=>{
 const a=firPrototype(T,675333),b=firPrototype(T,675333);
 assert.equal(hash(a.geometry.attributes.position.array),hash(b.geometry.attributes.position.array));assert.equal(hash(a.geometry.index.array),hash(b.geometry.index.array));assert.equal(a.stats.tris,168);assert.ok(a.stats.rootMin<-.1&&a.stats.top>14&&a.stats.scaledRadius<5);
 assert.equal(a.geometry.groups.length,2);assert.equal(a.stats.lod,2);assert.ok(a.stats.tris<446);
});
test('seed variations distinct, no billboard impostor, alpha mipmaps present',()=>{
 const a=firPrototype(T,675333,0),b=firPrototype(T,676351,1);
 assert.notEqual(hash(a.geometry.attributes.position.array),hash(b.geometry.attributes.position.array));
 assert.ok(a.materials[1].alphaTest>.4&&a.materials[1].map.mipmaps.length>=9);
 const mp=a.materials[1].map.mipmaps,coverage=x=>{let n=0;for(let i=3;i<x.data.length;i+=4)if(x.data[i]>=128)n++;return n/(x.data.length/4)};
 for(const m of mp.filter(x=>x.width>=16&&x.height>=16))assert.ok(Math.abs(coverage(m)-coverage(mp[0]))<.025);
 assert.throws(()=>firPrototype(T,675333,0,3));
});
