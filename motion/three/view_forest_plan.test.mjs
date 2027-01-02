import test from 'node:test';import assert from 'node:assert/strict';
import * as T from './vendor/node_modules/three/build/three.module.js';
import {poissonDisk} from './view_forest_sources/poisson.mjs';
import {landscapeField} from './landscape.mjs';
import {buildCanopyPlan} from './view_forest_plan.mjs';
import {preflightViewCanopy,assertGroundPreviewViews,GROUND_PREVIEW_LABEL,createViewCanopy} from './view_forest_native.mjs';
const seed=891027,field=landscapeField(seed,'forest'),{trail,heightAt:h}=field;
function v(x,z,a,b,tx,tz){return {eye:[x,h(x,z)+a,z],target:[tx,h(tx,tz)+b,tz],fov:52,aspect:9/16}}
const views=[v(trail(11)+.24,11,1.75,3.4,trail(-43),-43),v(trail(-3)+1.7,-3,2.1,3.5,trail(-38)-2,-38),v(8,15,13,12,trail(-115),-115)];
const protectedRoutes=[{points:Array.from({length:12},(_,i)=>{let z=17-i*3.4;return [trail(z),z]}),clearance:1.8}];
const protectedAreas=views.map(v=>({center:[v.eye[0],v.eye[2]],radius:1.6}));const opts={THREE:T,seed,surface:h,trail,views,protectedRoutes,protectedAreas};
test('poisson source tile boundaries stitch, independent tile order',()=>{
 const a=poissonDisk(-64,0,64,10.6,seed),b=poissonDisk(0,0,64,10.6,seed),a2=poissonDisk(-64,0,64,10.6,seed);assert.deepEqual(a,a2);
 for(let i=0;i<a.length;i+=3)for(let j=0;j<b.length;j+=3)assert.ok(Math.hypot(a[i]-b[j],a[i+1]-b[j+1])>=10.5999);
});
test('canonical world stable for different viewing orders while visible tier selection bounded',()=>{
 const a=buildCanopyPlan(opts),b=buildCanopyPlan({...opts,views:[...views].reverse()}),c=buildCanopyPlan({...opts,seed:seed+1});
 assert.deepEqual(a.all,b.all);assert.deepEqual(a.rows,b.rows);assert.notDeepEqual(a.all,c.all);assert.ok(a.rows.length<a.all.length);assert.ok(a.counts.hero<=18);assert.ok(a.rows.every(r=>Math.abs(r.x-trail(r.z))>r.foot+1.15));assert.ok(a.counts.tiers.every(n=>n>10));
 const changed=buildCanopyPlan({...opts,views:[views[0]]});assert.deepEqual(a.all,changed.all); // canonical excludes camera safety separately? see below
});
function makeTerrain(ground=h){
 const n=229,m=282,verts=[],ids=[];
 for(let j=0;j<m;j++)for(let i=0;i<n;i++){let x=-228+i*2,z=34-j*2;verts.push(x,ground(x,z),z);if(i<n-1&&j<m-1){let k=j*n+i;ids.push(k,k+1,k+n,k+1,k+n+1,k+n)}}
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(verts,3));g.setIndex(ids);g.computeVertexNormals();
 const mesh=new T.Mesh(g,new T.MeshStandardMaterial());mesh.userData.nexusGrid={rows:m,cols:n};mesh.updateMatrixWorld(true);return mesh;
}
test('actual procedural models and root geometry preflight on real indexed terrain, bounded before atlas raster',()=>{
 const terrain=makeTerrain(),pf=preflightViewCanopy({THREE:T,seed,terrainMeshes:[terrain],trail,views,options:{protectedRoutes,protectedAreas}});
 assert.ok(pf.plan.counts.hero>=4);assert.ok(pf.upperTriangles<=650000&&pf.upperShadowTriangles<=330000);assert.ok(pf.maxRootError<.002);assert.ok(pf.validation.rootRatio<1);assert.ok(pf.maxRootBurial<=1.35);
 console.log(JSON.stringify({...pf.plan.counts,triangles:pf.upperTriangles,shadowTriangles:pf.upperShadowTriangles,probes:pf.probes,maxRootError:pf.maxRootError,rootSurfaceProbes:pf.rootSurfaceProbes,maxRootBurial:pf.maxRootBurial,pruned:pf.pruned,preflightMs:pf.preflightMs,rootRatio:pf.validation.rootRatio}));
 [...pf.models,...pf.midModels].forEach(x=>x.dispose());
});

test('second procedural seed preflight with independent terrain and protected logical-world corridor',()=>{
 const seed2=517992,f=landscapeField(seed2,'forest'),trail2=f.trail,g=f.heightAt,terrain=makeTerrain(g),make=(x,z,a,b,tx,tz)=>({eye:[x,g(x,z)+a,z],target:[tx,g(tx,tz)+b,tz],fov:52,aspect:9/16}),v2=[make(trail2(11)+.24,11,1.75,3.4,trail2(-43),-43),make(trail2(-3)+1.7,-3,2.1,3.5,trail2(-38)-2,-38),make(8,15,13,12,trail2(-115),-115)],areas=v2.map(v=>({center:[v.eye[0],v.eye[2]],radius:1.6})),routes=[{points:Array.from({length:12},(_,i)=>{let z=17-i*3.4;return [trail2(z),z]}),clearance:1.8}];
 const pf=preflightViewCanopy({THREE:T,seed:seed2,terrainMeshes:[terrain],trail:trail2,views:v2,options:{protectedRoutes:routes,protectedAreas:areas}});assert.ok(pf.plan.rows.length>=100);assert.ok(pf.maxRootError<.002);assert.ok(pf.upperTriangles<=650000);assert.ok(pf.maxRootBurial<=1.35);console.log(JSON.stringify({seed2,counts:pf.plan.counts,actualTrees:pf.plan.rows.length,pruned:pf.pruned,triangles:pf.upperTriangles,shadowTriangles:pf.upperShadowTriangles,probes:pf.probes,maxRootError:pf.maxRootError,maxRootBurial:pf.maxRootBurial}));[...pf.models,...pf.midModels].forEach(x=>x.dispose());
});

test('dormant renderer guard refuses elevated or scenic intents before renderer/model work, only explicitly marked ground previews',async()=>{
 const v={...views[0],intent:'ground-preview'},elevated={...views[2],intent:'ground-preview'},scenic={...views[0],intent:'scenic'};
 assert.equal(assertGroundPreviewViews({mode:'ground-level-lab-preview',views:[v],surface:h}),GROUND_PREVIEW_LABEL);
 assert.throws(()=>assertGroundPreviewViews({mode:'ground-level-lab-preview',views:[elevated],surface:h}),/HOLD elevated/);
 assert.throws(()=>assertGroundPreviewViews({mode:'ground-level-lab-preview',views:[scenic],surface:h}),/HOLD scenic/);
 assert.throws(()=>assertGroundPreviewViews({mode:'production',views:[v],surface:h}),/Dormant forest/);
 await assert.rejects(createViewCanopy({mode:'production',views:[v]}),/Dormant forest/);
});
