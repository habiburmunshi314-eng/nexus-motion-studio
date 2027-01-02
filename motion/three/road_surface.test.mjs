import {test} from 'node:test';
import assert from 'node:assert/strict';
import {roadCoordinates} from './road_surface.mjs';
test('along distance and signed lateral coordinates are stable for any segment rotation',()=>{
 for(let i=0;i<8;i++){
  let t=i*Math.PI/4,dx=Math.cos(t),dz=Math.sin(t),a=[12,-8],b=[12+30*dx,-8+30*dz],p=[12+13*dx-2*dz,-8+13*dz+2*dx];
  let q=roadCoordinates(...p,a,b);assert.ok(Math.abs(q.along-13)<1e-11);assert.ok(Math.abs(q.lateral-2)<1e-11);
 }
 assert.throws(()=>roadCoordinates(0,0,[1,1],[1,1]),/Degenerate/);
});
test('segment distance is bounded at endpoints',()=>{assert.deepEqual(roadCoordinates(-2,1,[0,0],[5,0]),{along:0,lateral:1});assert.deepEqual(roadCoordinates(7,-.5,[0,0],[5,0]),{along:5,lateral:-.5})});
