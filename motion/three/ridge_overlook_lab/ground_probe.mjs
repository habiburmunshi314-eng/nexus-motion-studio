import fs from 'node:fs';import assert from 'node:assert/strict';import * as T from '../vendor/node_modules/three/build/three.module.js';
import {makeRidgeTerrain} from './ridge_terrain.mjs';import {buildRidgeForest} from './ridge_forest.mjs';import {buildRidgeGroundcover} from './ridge_groundcover.mjs';import {createHash} from 'node:crypto';
const plan=JSON.parse(fs.readFileSync(new URL('./ridge_fixture.json',import.meta.url),'utf8')),compiled=plan.compiled,r=makeRidgeTerrain(T,plan,{labOnly:true});
const forest=buildRidgeForest({THREE:T,compiled,world:r.world,geology:r,mode:'script-world-ridge-forest-geometry-lab'});
assert.ok(forest.stats.geometryPass);const digest=()=>createHash('sha256').update(JSON.stringify({near:forest.nearRows,lobes:forest.lobes,matrices:forest.group.children.map(m=>Array.from(m.instanceMatrix.array))})).digest('hex');
const before=digest();assert.equal(before,'bcc7a804ab9a11aed0f87913350827c2f1ba8e52120dbbfe7df3b2116ffea3a0');
const grass=buildRidgeGroundcover({THREE:T,compiled,world:r.world,terrain:r.terrain,forest,mode:'ridge-native-groundcover-lab'});
assert.equal(before,digest());console.log('GRASS',JSON.stringify({...grass.stats,immutableForestSha256:before,treeWholeEnvelope:forest.stats.localProjectedCircularEnvelope,treeHabitableEnvelope:forest.stats.localHabitableEnvelope}));assert.ok(grass.stats.geometryPass);
forest.dispose();
