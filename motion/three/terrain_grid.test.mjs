import test from 'node:test';import assert from 'node:assert/strict';
import {sampleTerrainGrid,makeTerrainGridSampler} from './terrain_grid.mjs';
// Sloped, shifted two-row grid with unequal triangle slopes.
const a=[[0,0,2],[2,1,2],[.5,2,0],[2.5,4,0]];
const mesh={userData:{nexusGrid:{rows:2,cols:2}},geometry:{attributes:{position:{count:4,getX:i=>a[i][0],getY:i=>a[i][1],getZ:i=>a[i][2]}}}};
test('exact triangle interpolation; not bilinear',()=>{assert.ok(Math.abs(sampleTerrainGrid(mesh,.65,1.4)-.85)<1e-9);assert.ok(Math.abs(sampleTerrainGrid(mesh,1.9,.4)-2.9)<1e-9)});

test('boundary and rejection',()=>{assert.equal(sampleTerrainGrid(mesh,0,2),0);assert.equal(sampleTerrainGrid(mesh,2.5,0),4);assert.equal(makeTerrainGridSampler([mesh])(-1,1),null);assert.equal(sampleTerrainGrid(mesh,1,3),null);assert.throws(()=>sampleTerrainGrid({},0,0));});
