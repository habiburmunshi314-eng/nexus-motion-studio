import {test} from 'node:test';import {fileURLToPath} from 'node:url';import assert from 'node:assert/strict';import {execFileSync} from 'node:child_process';
import {verifyProposedWalkGeometry} from './script_walk_speed_path.mjs';import {evaluateTypedLocomotionPath} from './script_locomotion_path.mjs';
import {buildTerrainWorld} from '../procedural_world_terrain_lab/terrain.mjs';
const T=await import(process.env.NEXUS_THREE_MODULE||'../vendor/node_modules/three/build/three.module.js');const root=process.env.NEXUS_MOTION_ROOT||fileURLToPath(new URL('../',import.meta.url));
const script='In a wide modern woodland called cedar, Arin walks forward for 2 seconds. Arin walks forward for 2 seconds.';
const idle='In a wide modern woodland called cedar, Arin walks forward for 2 seconds. Arin waits for 2 seconds. Arin walks forward for 2 seconds.';
const py="from pathlib import Path;import json,sys;from script_walk_speed_proposal import propose_source_speed;from script_locomotion_binding import build_locomotion_binding;r={'appearance_policy':'source_native_identity_only','sex':'any','wardrobe':'modern_neutral','source_asset':'Male_Adult_01'};print(json.dumps(propose_source_speed(sys.argv[1],r,root=Path(sys.argv[2]),opt_in=True) if sys.argv[3]=='proposal' else build_locomotion_binding(sys.argv[1],r,root=Path(sys.argv[2]))))";
function get(s,mode){return JSON.parse(execFileSync('python',['-c',py,s,root,mode],{encoding:'utf8'}));}
function mesh(seed){const g=new T.PlaneGeometry(20,20,32,32);g.rotateX(-Math.PI/2);const p=g.attributes.position;for(let i=0;i<p.count;i++)p.setY(i,.05*Math.sin(p.getX(i)*.3+seed%17)+.04*Math.sin(p.getZ(i)*.25+seed%13));g.computeVertexNormals();const m=new T.Mesh(g,new T.MeshBasicMaterial({side:T.DoubleSide}));m.updateMatrixWorld(true);return m;}
const world=(b)=>({[b.world_id]:{worldId:b.world_id,seed:b.compiled.worlds[b.world_id].seed,terrain:[mesh(b.compiled.worlds[b.world_id].seed)],props:{},obstacles:[],water:[]}});
test('new source-speed proposal actual triangulated root path, no native authority',()=>{
 const p=get(script,'proposal'),b=p.source_binding,r=verifyProposedWalkGeometry(T,p,world(b),{labOnly:true});
 assert.equal(r.geometry.samples,122);assert.equal(r.renderAuthorized,false);assert.equal(r.actualSoleOrRigVerified,false);assert.equal(r.cameraVerified,false);
 const a=r.geometry.shots[0].tracks[0].samples,z=r.geometry.shots[1].tracks[0].samples;
 assert.deepEqual(a.at(-1),z[0]);assert.equal(z.at(-1).root[2],4.048);
});
test('proposed root and caption tamper, missing world and lab opt-in held',()=>{
 const p=get(script,'proposal'),b=p.source_binding,w=world(b);assert.throws(()=>verifyProposedWalkGeometry(T,p,w),/dormant/i);
 for(const mutate of [q=>q.proposed_compiled.shots[0].caption='changed',q=>q.proposed_compiled.shots[0].cast[0].actions[0].end.xz_m[1]=9,q=>q.proposed_compiled.actors={}]){const q=structuredClone(p);mutate(q);assert.throws(()=>verifyProposedWalkGeometry(T,q,w,{labOnly:true}),/changed|modified/i);}
 assert.throws(()=>verifyProposedWalkGeometry(T,p,{}, {labOnly:true}),/binding/i);
});
test('original walk/idle/walk typed path remains held and continuity verified',()=>{
 const b=get(idle,'original'),r=evaluateTypedLocomotionPath(T,b,world(b),{labOnly:true});
 assert.equal(r.geometry.samples,183);assert.equal(r.renderAuthorized,false);assert.equal(r.actualSoleOrRigVerified,false);
 const rows=r.geometry.shots.map(s=>s.tracks[0].samples);assert.deepEqual(rows[0].at(-1),rows[1][0]);assert.deepEqual(rows[1].at(-1),rows[2][0]);assert.ok(rows[1].every(s=>same(s.root,rows[1][0].root)));
});
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);

test('actual script-generated nine terrain tiles, walk-source clock and heading guard',()=>{const p=get(script,'proposal'),b=p.source_binding,w=b.compiled.worlds[b.world_id],a=buildTerrainWorld(T,w,{labOnly:true}),binding={[w.id]:a.binding};const r=verifyProposedWalkGeometry(T,p,binding,{labOnly:true});assert.equal(r.geometry.samples,122);assert.equal(r.geometry.shots[1].tracks[0].samples.at(-1).root[2],4.048);assert.equal(r.renderAuthorized,false);const q=structuredClone(p);const shot=q.proposed_compiled.shots[0].cast[0].actions[0];shot.end.xz_m[1]=-shot.end.xz_m[1];assert.throws(()=>verifyProposedWalkGeometry(T,q,binding,{labOnly:true}),/heading changed/);console.log(JSON.stringify({seed:w.seed,actualTerrainTriangles:a.stats.triangles,worldDistance:a.stats.farDistanceM,rootSamples:r.geometry.samples,renderAuthorized:r.renderAuthorized}));});
